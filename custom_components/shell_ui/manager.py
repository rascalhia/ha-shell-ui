"""Store the scripts, register the actions and control the runs."""

from __future__ import annotations

import asyncio
from collections import deque
from contextlib import suppress
import json
import logging
from pathlib import Path
import re
import shutil
from typing import TYPE_CHECKING, Any

import jinja2
import jinja2.meta

from homeassistant import config as conf_util
from homeassistant.components import persistent_notification
from homeassistant.core import (
    HomeAssistant,
    ServiceCall,
    ServiceResponse,
    SupportsResponse,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.service import async_set_service_schema
from homeassistant.helpers.storage import Store
from homeassistant.helpers.template import Template
from homeassistant.util import dt as dt_util, slugify

from . import runner, secrets
from .const import (
    DEFAULT_TIMEOUT,
    DOMAIN,
    EVENT_FINISHED,
    EXPORT_FORMAT,
    EXPORT_KEYS,
    EXPORT_VERSION,
    INTERPRETERS,
    MAX_CONTENT,
    MAX_NOTIFICATION,
    MAX_RUNS_PER_SCRIPT,
    MAX_TIMEOUT,
    MAX_UNIT,
    MAX_VERSIONS,
    SIGNAL_CHANGED,
    SIGNAL_NEW_SCRIPT,
    STORAGE_VERSION,
)

if TYPE_CHECKING:
    from .ssh import SshManager

_LOGGER = logging.getLogger(__name__)
_FIELD_RE = re.compile(r"^[a-z_][a-z0-9_]*$")
_NEW_KEYS = {
    "notify": False,
    "secrets": [],
    "keep_output": False,
    "sensor": False,
    "unit": "",
}
_ENV_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TEMPLATE_MARKS = ("{{", "{%", "{#")


class ShellUiError(ServiceValidationError):
    """Error with a code, translated by the panel and by Home Assistant."""

    def __init__(self, code: str, **placeholders: str) -> None:
        super().__init__(
            translation_domain=DOMAIN,
            translation_key=code,
            translation_placeholders=placeholders or None,
        )
        self.code = code
        self.placeholders = placeholders


def _env_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, default=str)
    return str(value)


def _clean_timeout(raw: Any) -> int:
    try:
        timeout = int(raw)
    except (TypeError, ValueError) as err:
        raise ShellUiError("invalid_timeout") from err
    if not 0 <= timeout <= MAX_TIMEOUT:
        raise ShellUiError("invalid_timeout")
    return timeout


def _clean_fields(raw: Any) -> list[dict[str, Any]]:
    fields: list[dict[str, Any]] = []
    for item in raw or []:
        name = str(item.get("name", "")).strip()
        if not _FIELD_RE.match(name):
            raise ShellUiError("invalid_field", field=name or "?")
        if any(f["name"] == name for f in fields):
            raise ShellUiError("duplicate_field", field=name)
        fields.append(
            {
                "name": name,
                "description": str(item.get("description") or "").strip(),
                "default": str(item.get("default") or ""),
                "required": bool(item.get("required")),
            }
        )
    return fields


def _clean_secrets(raw: Any, fields: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Which secret goes into which variable. Values are never stored."""
    taken = {f["name"] for f in fields}
    result: list[dict[str, str]] = []
    for item in raw or []:
        name = str(item.get("name") or "").strip()
        secret = str(item.get("secret") or "").strip()
        if not secret:
            raise ShellUiError("secret_required")
        if not _ENV_RE.match(name):
            raise ShellUiError("invalid_variable", name=name or "?")
        if name in taken:
            raise ShellUiError("duplicate_field", field=name)
        taken.add(name)
        result.append({"name": name, "secret": secret})
    return result


class ShellUiManager:
    """State of the integration."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        # private: only the Home Assistant user can read the file
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, DOMAIN, private=True
        )
        self._history: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}_history", private=True
        )
        self.scripts: dict[str, dict[str, Any]] = {}
        self.runs: dict[str, deque[runner.Run]] = {}
        self.interpreters: list[str] = []
        self.ssh: SshManager

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        # Scripts saved by older versions do not have every key
        self.scripts = {
            s["id"]: {**_NEW_KEYS, **s} for s in data.get("scripts", [])
        }

        def _available() -> list[str]:
            return [i for i in INTERPRETERS if i == "command" or shutil.which(i)]

        history = await self._history.async_load() or {}
        for data in history.get("runs", []):
            if script := self.scripts.get(data["script_id"]):
                run = runner.Run.restore(data)
                self.runs.setdefault(run.script_id, deque()).append(run)
                if data["status"] == runner.RUNNING:
                    script["last_run"] = run.summary()

        self.interpreters = await self.hass.async_add_executor_job(_available)
        for script in self.scripts.values():
            self._sync_service(script)

    async def async_unload(self) -> None:
        tasks = []
        for runs in self.runs.values():
            for run in runs:
                if run.task and not run.task.done():
                    run.stop_event.set()
                    tasks.append(run.task)
        if tasks:
            await asyncio.wait(tasks)
        for script_id in list(self.scripts):
            self._remove_service(script_id)
        await self._store.async_save(self._data())
        await self._history.async_save(self._history_data())

    @callback
    def _history_data(self) -> dict[str, Any]:
        """Runs, newest first in each script. Outputs only where asked for."""
        return {
            "runs": [
                run.dump(self.scripts[script_id]["keep_output"])
                for script_id, runs in self.runs.items()
                for run in runs
            ]
        }

    @callback
    def _data(self) -> dict[str, Any]:
        return {"scripts": list(self.scripts.values())}

    @callback
    def _changed(self) -> None:
        async_dispatcher_send(self.hass, SIGNAL_CHANGED)

    def get(self, script_id: str) -> dict[str, Any]:
        if script_id not in self.scripts:
            raise ShellUiError("not_found", script=script_id)
        return self.scripts[script_id]

    @callback
    def state(self) -> dict[str, Any]:
        """Summary sent to the panel, without content or output."""
        hidden = ("content", "versions")
        return {
            "interpreters": self.interpreters,
            "scripts": [
                {k: v for k, v in s.items() if k not in hidden}
                for s in self.scripts.values()
            ],
            "runs": [r.summary() for runs in self.runs.values() for r in runs],
        }

    # ---------------------------------------------------------------- editing

    async def async_save(
        self, data: dict[str, Any], script_id: str | None = None
    ) -> dict[str, Any]:
        """Create (script_id=None) or update a script."""
        script = self._build(data, self.get(script_id) if script_id else None)
        await self._commit([script])
        return script

    def _build(
        self, data: dict[str, Any], old: dict[str, Any] | None
    ) -> dict[str, Any]:
        """Validate the data and build the script, without storing it."""
        name = str(data.get("name") or "").strip()
        if not name:
            raise ShellUiError("name_required")
        content = str(data.get("content") or "").replace("\r\n", "\n")
        if not content.strip():
            raise ShellUiError("content_required")
        if len(content.encode()) > MAX_CONTENT or "\0" in content:
            raise ShellUiError("content_invalid")
        interpreter = data.get("interpreter", "bash")
        if interpreter not in INTERPRETERS:
            raise ShellUiError("invalid_interpreter")
        timeout = _clean_timeout(data.get("timeout", DEFAULT_TIMEOUT))

        if old is None:
            new_id = slugify(str(data.get("id") or name))
            if not new_id or new_id == "unknown":
                raise ShellUiError("invalid_id")
            if new_id in self.scripts:
                raise ShellUiError("id_exists", script=new_id)
        else:
            new_id = old["id"]

        fields = _clean_fields(data.get("fields"))
        now = dt_util.utcnow().isoformat()
        versions = list(old["versions"]) if old else []
        if old and (old["content"], old["interpreter"]) != (content, interpreter):
            versions.append(
                {
                    "content": old["content"],
                    "interpreter": old["interpreter"],
                    "saved_at": old["updated_at"],
                }
            )
        return {
            "id": new_id,
            "name": name,
            "description": str(data.get("description") or "").strip(),
            "icon": str(data.get("icon") or "").strip() or "mdi:console",
            "interpreter": interpreter,
            "content": content,
            "timeout": timeout,
            "fields": fields,
            "secrets": _clean_secrets(data.get("secrets"), fields),
            "parallel": bool(data.get("parallel")),
            "confirm": bool(data.get("confirm")),
            "notify": bool(data.get("notify")),
            "keep_output": bool(data.get("keep_output")),
            "sensor": bool(data.get("sensor")),
            "unit": str(data.get("unit") or "").strip()[:MAX_UNIT],
            "archived": old["archived"] if old else False,
            "created_at": old["created_at"] if old else now,
            "updated_at": now,
            "last_run": old["last_run"] if old else None,
            "versions": versions[-MAX_VERSIONS:],
        }

    async def _commit(self, scripts: list[dict[str, Any]]) -> None:
        """Store scripts that are already validated."""
        new = [s["id"] for s in scripts if s["id"] not in self.scripts]
        # Turning the option off also takes the saved outputs out of the file
        forget = any(
            self.scripts[s["id"]]["keep_output"] and not s["keep_output"]
            for s in scripts
            if s["id"] in self.scripts
        )
        self.scripts.update({s["id"]: s for s in scripts})
        await self._store.async_save(self._data())
        if forget:
            await self._history.async_save(self._history_data())
        for script in scripts:
            self._sync_service(script)
        for script_id in new:
            async_dispatcher_send(self.hass, SIGNAL_NEW_SCRIPT, script_id)
        self._changed()

    @callback
    def export(self, ids: list[str]) -> dict[str, Any]:
        """Scripts in a stable order, so that files compare well in Git."""
        return {
            "format": EXPORT_FORMAT,
            "version": EXPORT_VERSION,
            "scripts": [
                {key: self.get(script_id)[key] for key in EXPORT_KEYS}
                for script_id in sorted(ids)
            ],
        }

    async def async_import_file(self, scripts: list[Any]) -> list[str]:
        """Create or update scripts from an exported file, all or none."""
        built: dict[str, dict[str, Any]] = {}
        for data in scripts:
            if not isinstance(data, dict) or not isinstance(data.get("id"), str):
                raise ShellUiError("invalid_file")
            script_id = data["id"]
            if slugify(script_id) != script_id or script_id in built:
                raise ShellUiError("invalid_file")
            try:
                built[script_id] = self._build(data, self.scripts.get(script_id))
            except (AttributeError, TypeError) as err:
                raise ShellUiError("invalid_file") from err
        await self._commit(list(built.values()))
        return list(built)

    async def async_bulk(self, ids: list[str], changes: dict[str, Any]) -> None:
        """Change the same options on several scripts."""
        clean: dict[str, Any] = {
            key: bool(changes[key])
            for key in ("parallel", "confirm", "notify", "keep_output")
            if key in changes
        }
        if "timeout" in changes:
            clean["timeout"] = _clean_timeout(changes["timeout"])
        # Look everything up first, so that an error changes nothing
        scripts = [self.get(script_id) for script_id in ids]
        now = dt_util.utcnow().isoformat()
        for script in scripts:
            script.update(clean, updated_at=now)
        await self._store.async_save(self._data())
        if "keep_output" in clean:
            await self._history.async_save(self._history_data())
        self._changed()

    async def async_check(self, interpreter: str, content: str) -> str | None:
        """Return the syntax error of a script, or None."""
        if interpreter not in INTERPRETERS:
            raise ShellUiError("invalid_interpreter")
        content = content.replace("\r\n", "\n")
        if len(content.encode()) > MAX_CONTENT or "\0" in content:
            raise ShellUiError("content_invalid")
        if interpreter != "command":
            return await runner.check(interpreter, content)
        try:
            Template(content, self.hass).ensure_valid()
            if not any(mark in content for mark in _TEMPLATE_MARKS):
                runner.build_argv(interpreter, content)
        except (HomeAssistantError, ValueError) as err:
            return str(err)
        return None

    async def async_archive(self, script_id: str, archived: bool) -> None:
        """Archive or restore. Nothing is deleted."""
        script = self.get(script_id)
        script["archived"] = archived
        await self._store.async_save(self._data())
        self._sync_service(script)
        self._changed()

    async def async_delete(self, script_id: str) -> None:
        """Delete an archived script for good, with its versions and runs."""
        script = self.get(script_id)
        if not script["archived"]:
            raise ShellUiError("not_archived", script=script_id)
        if any(r.status == runner.RUNNING for r in self.runs.get(script_id, ())):
            raise ShellUiError("still_running", script=script_id)
        del self.scripts[script_id]
        self.runs.pop(script_id, None)
        await self._store.async_save(self._data())
        await self._history.async_save(self._history_data())
        registry = er.async_get(self.hass)
        if entity_id := registry.async_get_entity_id("button", DOMAIN, script_id):
            registry.async_remove(entity_id)
        self._changed()

    # ------------------------------------------------------------ import

    async def async_import_candidates(self) -> list[dict[str, Any]]:
        """Read shell_command entries from YAML without changing it."""
        config = await conf_util.async_hass_config_yaml(self.hass)
        commands = config.get("shell_command") or {}
        return [
            {
                "id": str(key),
                "command": str(command),
                "template": any(m in str(command) for m in _TEMPLATE_MARKS),
                "exists": str(key) in self.scripts,
            }
            for key, command in commands.items()
        ]

    async def async_import(self, ids: list[str]) -> list[str]:
        """Copy commands from YAML into the integration."""
        done = []
        for item in await self.async_import_candidates():
            if item["id"] not in ids or item["exists"]:
                continue
            script = await self.async_save(
                {
                    "id": item["id"],
                    "name": item["id"].replace("_", " ").capitalize(),
                    "description": "",
                    "interpreter": "command" if item["template"] else "sh",
                    "content": item["command"],
                    "fields": self._template_fields(item["command"])
                    if item["template"]
                    else [],
                    # same behavior as shell_command
                    "timeout": DEFAULT_TIMEOUT,
                    "parallel": True,
                }
            )
            done.append(script["id"])
        return done

    def _template_fields(self, command: str) -> list[dict[str, Any]]:
        """Find the variables the template expects to receive."""
        with suppress(jinja2.TemplateError, AttributeError):
            env = Template(command, self.hass)._env  # noqa: SLF001
            names = jinja2.meta.find_undeclared_variables(env.parse(command))
            return [
                {"name": name}
                for name in sorted(names - set(env.globals))
                if _FIELD_RE.match(name)
            ]
        return []

    # -------------------------------------------------------------- running

    @callback
    def _remove_service(self, script_id: str) -> None:
        # Archived scripts have no action, and removing it again logs a warning
        if self.hass.services.has_service(DOMAIN, script_id):
            self.hass.services.async_remove(DOMAIN, script_id)

    @callback
    def _sync_service(self, script: dict[str, Any]) -> None:
        script_id = script["id"]
        if script["archived"]:
            self._remove_service(script_id)
            return

        async def handler(call: ServiceCall) -> ServiceResponse:
            run = self.async_start(script_id, dict(call.data), "action")
            try:
                await asyncio.shield(run.task)
            except asyncio.CancelledError:
                # The automation was interrupted: stop the script with it
                run.stop_event.set()
                raise
            if run.status == runner.TIMEOUT:
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="timeout",
                    translation_placeholders={"script": script_id},
                )
            if not call.return_response:
                return None
            return {
                "stdout": run.stdout.text().strip(),
                "stderr": run.stderr.text().strip(),
                "returncode": run.returncode,
            }

        self.hass.services.async_register(
            DOMAIN, script_id, handler, supports_response=SupportsResponse.OPTIONAL
        )
        async_set_service_schema(
            self.hass,
            DOMAIN,
            script_id,
            {
                "name": script["name"],
                "description": script["description"],
                "fields": {
                    f["name"]: {
                        "name": f["name"],
                        "description": f["description"],
                        "required": f["required"],
                        "selector": {"text": {}},
                        **({"default": f["default"]} if f["default"] else {}),
                    }
                    for f in script["fields"]
                },
            },
        )

    @callback
    def async_start(
        self, script_id: str, data: dict[str, Any], source: str
    ) -> runner.Run:
        """Validate and start a run in the background."""
        script = self.get(script_id)
        if script["archived"]:
            raise ShellUiError("archived", script=script_id)
        runs = self.runs.setdefault(script_id, deque())
        if not script["parallel"] and any(r.status == runner.RUNNING for r in runs):
            raise ShellUiError("already_running", script=script_id)

        values = dict(data)
        for field in script["fields"]:
            name = field["name"]
            if values.get(name) in (None, ""):
                if field["default"]:
                    values[name] = field["default"]
                elif field["required"]:
                    raise ShellUiError("missing_field", field=name)
                else:
                    values[name] = ""

        content = script["content"]
        env: dict[str, str] = {}
        if script["interpreter"] == "command":
            # Same as shell_command: fixed program, only the arguments vary
            program, _, args = content.strip().partition(" ")
            rendered = Template(args, self.hass).async_render(
                variables=values, parse_result=False
            )
            content = f"{program} {rendered}"
        else:
            known = {f["name"] for f in script["fields"]}
            if unknown := set(values) - known:
                raise ShellUiError("unknown_field", field=", ".join(sorted(unknown)))
            env = {name: _env_value(value) for name, value in values.items()}

        try:
            argv = runner.build_argv(script["interpreter"], content)
        except ValueError as err:
            raise ShellUiError("bad_quotes", error=str(err)) from err

        run = runner.Run(script_id, source)
        runs.appendleft(run)
        while len(runs) > MAX_RUNS_PER_SCRIPT and runs[-1].status != runner.RUNNING:
            runs.pop()
        run.task = self.hass.async_create_background_task(
            self._async_execute(run, argv, env, script["timeout"], script["secrets"]),
            f"{DOMAIN} {script_id}",
        )
        # Saved as running, so that a restart in the middle leaves a trace
        self._history.async_delay_save(self._history_data, 1)
        self._changed()
        return run

    async def async_secrets(self) -> dict[str, str]:
        """Read secrets.yaml now, so that changes apply without a restart."""
        path = Path(self.hass.config.path("secrets.yaml"))
        return await self.hass.async_add_executor_job(secrets.read, path)

    async def _secret_env(
        self, run: runner.Run, wanted: list[dict[str, str]]
    ) -> dict[str, str]:
        values = await self.async_secrets()
        if missing := sorted({w["secret"] for w in wanted} - set(values)):
            raise secrets.SecretsError(f"Not in secrets.yaml: {', '.join(missing)}")
        env = {w["name"]: values[w["secret"]] for w in wanted}
        run.mask(env.values())
        return env

    async def _async_execute(
        self,
        run: runner.Run,
        argv: list[str],
        env: dict[str, str],
        timeout: int,
        wanted: list[dict[str, str]],
    ) -> None:
        try:
            if wanted:
                env = env | await self._secret_env(run, wanted)
            await runner.execute(run, argv, env, self.hass.config.config_dir, timeout)
        except secrets.SecretsError as err:
            run.stderr.feed(str(err).encode())
            run.finish(runner.ERROR)
        finally:
            if run.status == runner.RUNNING:
                run.finish(runner.ERROR)
            summary = run.summary()
            if script := self.scripts.get(run.script_id):
                script["last_run"] = summary
                self._store.async_delay_save(self._data, 10)
                self._history.async_delay_save(self._history_data, 10)
                if script["notify"]:
                    self._notify(script, run)
            if run.status in (runner.ERROR, runner.TIMEOUT):
                # The output stays out of the log because it may contain passwords
                _LOGGER.warning(
                    "Script %s: %s (code %s)",
                    run.script_id,
                    run.status,
                    run.returncode,
                )
            self.hass.bus.async_fire(EVENT_FINISHED, summary)
            self._changed()

    @callback
    def _notify(self, script: dict[str, Any], run: runner.Run) -> None:
        """Warn about a failure, and clear the warning once the script works."""
        notification_id = f"{DOMAIN}_{script['id']}"
        if run.status == runner.OK:
            persistent_notification.async_dismiss(self.hass, notification_id)
            return
        if run.status not in (runner.ERROR, runner.TIMEOUT):
            return
        portuguese = self.hass.config.language.startswith("pt")
        if run.status == runner.TIMEOUT:
            reason = "Tempo esgotado" if portuguese else "Timed out"
        else:
            reason = f"{'Código' if portuguese else 'Code'} {run.returncode}"
        output = (run.stderr.text().strip() or run.stdout.text().strip())[
            -MAX_NOTIFICATION:
        ]
        # A fence longer than any run of backticks in the output
        longest = max((len(x) for x in re.findall("`+", output)), default=0)
        fence = "`" * max(3, longest + 1)
        message = f"{reason}\n\n{fence}\n{output}\n{fence}" if output else reason
        failed = "falhou" if portuguese else "failed"
        persistent_notification.async_create(
            self.hass, message, f"{script['name']} {failed}", notification_id
        )

    def find_run(self, run_id: str) -> runner.Run:
        for runs in self.runs.values():
            for run in runs:
                if run.id == run_id:
                    return run
        raise ShellUiError("run_not_found")
