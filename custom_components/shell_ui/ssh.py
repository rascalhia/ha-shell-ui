"""Known hosts, keys and connection tests for scripts that use SSH.

Everything lives in <config>/.ssh, which survives Home Assistant updates. The
default ~/.ssh is inside the container and is lost when it is replaced.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
from contextlib import suppress
from datetime import date
import hashlib
import hmac
import os
from pathlib import Path
import re
import shlex
import shutil
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.util.file import write_utf8_file

from .manager import ShellUiError

_HOST_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
_USER_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._-]*\$?$")
_BRACKET_RE = re.compile(r"^\[(.+)\]:(\d+)$")
_SCAN_TIMEOUT = 15
_TEST_TIMEOUT = 20
_NEW_KEY = "id_ed25519"

# Checked in order against what ssh prints
_REASONS = (
    ("REMOTE HOST IDENTIFICATION HAS CHANGED", "changed"),
    ("Host key verification failed", "unknown_host"),
    ("host key is known", "unknown_host"),
    ("UNPROTECTED PRIVATE KEY", "open_key"),
    ("Permission denied", "denied"),
    ("Too many authentication failures", "denied"),
    ("Could not resolve", "resolve"),
    ("Connection refused", "refused"),
    # OpenSSH 9.8+ blocks an address for a while after a refused key
    ("Connection closed", "closed"),
    ("Connection reset", "closed"),
    ("timed out", "unreachable"),
    ("No route to host", "unreachable"),
    ("Network is unreachable", "unreachable"),
)


def fingerprint(key: str) -> str:
    """SHA256 fingerprint, as ssh-keygen -l shows it."""
    digest = hashlib.sha256(base64.b64decode(key)).digest()
    return "SHA256:" + base64.b64encode(digest).decode().rstrip("=")


def _valid_key(kind: str, key: str) -> bool:
    """Whether the key is well formed and really of the given type."""
    try:
        blob = base64.b64decode(key, validate=True)
    except (binascii.Error, ValueError):
        return False
    name = kind.encode()
    return blob.startswith(len(name).to_bytes(4, "big") + name)


def host_name(host: str, port: int) -> str:
    """How known_hosts writes a host."""
    host = host.lower()
    return host if port == 22 else f"[{host}]:{port}"


def _entries(text: str) -> list[tuple[int, list[str], str, str]]:
    """Return (line number, names, key type, key) of the plain entries."""
    found = []
    for number, line in enumerate(text.splitlines()):
        parts = line.split()
        # "@" starts special entries (@revoked, @cert-authority): left alone
        if len(parts) >= 3 and parts[0][0] not in "#@" and _valid_key(*parts[1:3]):
            found.append((number, parts[0].split(","), parts[1], parts[2]))
    return found


def _matches(pattern: str, name: str) -> bool:
    if not pattern.startswith("|1|"):
        return pattern.lower() == name
    with suppress(binascii.Error, ValueError):
        _, _, salt, digest = pattern.split("|")
        wanted = hmac.new(base64.b64decode(salt), name.encode(), hashlib.sha1)
        return hmac.compare_digest(wanted.digest(), base64.b64decode(digest))
    return False


def _read(path: Path) -> str:
    try:
        return path.read_text("utf-8")
    except (FileNotFoundError, NotADirectoryError):
        return ""


def _aliases(text: str) -> list[dict[str, Any]]:
    """Host entries of an ssh config, without the patterns."""
    aliases: list[dict[str, Any]] = []
    current: list[dict[str, Any]] = []
    for line in text.splitlines():
        parts = re.split(r"\s*=\s*|\s+", line.strip(), maxsplit=1)
        if len(parts) < 2 or parts[0].startswith("#"):
            continue
        key, value = parts[0].lower(), parts[1].strip().strip('"')
        if key == "host":
            current = [
                {"name": name, "hostname": "", "user": "", "port": ""}
                for name in value.split()
                if _HOST_RE.match(name)
            ]
            aliases += current
        elif key == "match":
            current = []
        elif key in ("hostname", "user", "port"):
            for alias in current:
                alias[key] = alias[key] or value  # ssh uses the first value
    return aliases


async def _run(argv: list[str], timeout: int) -> tuple[int, str, str]:
    try:
        process = await asyncio.create_subprocess_exec(
            *argv,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,  # no terminal, so ssh cannot ask anything
        )
    except OSError as err:
        raise ShellUiError("ssh_missing") from err
    try:
        async with asyncio.timeout(timeout):
            out, err = await process.communicate()
    except TimeoutError:
        return 255, "", "Connection timed out"
    finally:
        if process.returncode is None:
            with suppress(ProcessLookupError):
                process.kill()
    return process.returncode, out.decode(errors="replace"), err.decode(errors="replace")


class SshManager:
    """Read and extend <config>/.ssh. Nothing is ever deleted from it."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.dir = Path(hass.config.path(".ssh"))
        self.home = Path("~/.ssh").expanduser()
        self._lock = asyncio.Lock()

    @property
    def known_hosts(self) -> Path:
        return self.dir / "known_hosts"

    # --------------------------------------------------------------- reading

    async def async_info(self) -> dict[str, Any]:
        return await self.hass.async_add_executor_job(self._info)

    def _info(self) -> dict[str, Any]:
        hosts: dict[str, dict[str, Any]] = {}
        hidden = 0
        own = _entries(_read(self.known_hosts))
        lost = self._only_in_home()
        for permanent, entries in ((True, own), (False, lost)):
            for _, names, kind, key in entries:
                for name in names:
                    if name.startswith("|"):
                        hidden += 1
                        continue
                    match = _BRACKET_RE.match(name)
                    host = hosts.setdefault(
                        name.lower(),
                        {
                            "host": match[1] if match else name,
                            "port": int(match[2]) if match else 22,
                            "permanent": permanent,
                            "keys": [],
                        },
                    )
                    host["permanent"] = host["permanent"] and permanent
                    host["keys"].append(
                        {"type": kind, "fingerprint": fingerprint(key)}
                    )
        return {
            "available": bool(shutil.which("ssh") and shutil.which("ssh-keyscan")),
            "dir": str(self.dir),
            "hosts": [hosts[name] for name in sorted(hosts)],
            "hidden": hidden,
            "temporary": len(lost),
            "aliases": _aliases(_read(self.dir / "config")),
            "keys": self._keys(),
        }

    def _only_in_home(self) -> list[tuple[int, list[str], str, str]]:
        """Entries of ~/.ssh/known_hosts that <config>/.ssh does not have."""
        if self.home.resolve() == self.dir.resolve():
            return []
        own = {(n, k, v) for _, ns, k, v in _entries(_read(self.known_hosts)) for n in ns}
        return [
            entry
            for entry in _entries(_read(self.home / "known_hosts"))
            if any((name, entry[2], entry[3]) not in own for name in entry[1])
        ]

    def _keys(self) -> list[dict[str, Any]]:
        keys = []
        try:
            files = sorted(self.dir.iterdir())
        except (FileNotFoundError, NotADirectoryError):
            return []
        for path in files:
            if not path.is_file() or path.suffix == ".pub":
                continue
            with path.open("rb") as file:
                head = file.read(64)
            if not (head.startswith(b"-----BEGIN") and b"PRIVATE KEY" in head):
                continue
            keys.append(
                {
                    "name": path.name,
                    "public": _read(path.with_name(f"{path.name}.pub")).strip(),
                    # ssh refuses a key that other users can read
                    "open": bool(path.stat().st_mode & 0o077),
                }
            )
        return keys

    # --------------------------------------------------------------- writing

    def _prepare(self) -> None:
        self.dir.mkdir(mode=0o700, exist_ok=True)

    def _write_known_hosts(self, lines: list[str]) -> None:
        self._prepare()
        path = os.path.realpath(self.known_hosts)
        write_utf8_file(path, "\n".join(lines) + "\n", private=True)

    async def async_keep(self) -> int:
        """Copy the entries of ~/.ssh that would be lost in an update."""
        async with self._lock:
            return await self.hass.async_add_executor_job(self._keep)

    def _keep(self) -> int:
        entries = self._only_in_home()
        if entries:
            lines = _read(self.known_hosts).splitlines()
            lines += [f"{','.join(n)} {kind} {key}" for _, n, kind, key in entries]
            self._write_known_hosts(lines)
        return len(entries)

    async def async_create_key(self) -> None:
        """Create a key without a passphrase. Never replaces an existing one."""
        path = self.dir / _NEW_KEY

        def prepare() -> bool:
            self._prepare()
            return path.exists() or path.with_name(f"{_NEW_KEY}.pub").exists()

        async with self._lock:
            if await self.hass.async_add_executor_job(prepare):
                raise ShellUiError("ssh_key_exists", name=_NEW_KEY)
            code, _, err = await _run(
                ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "home-assistant"]
                + ["-f", str(path)],
                _SCAN_TIMEOUT,
            )
        if code:
            raise ShellUiError("ssh_failed", error=err.strip()[:300])

    # ----------------------------------------------------------------- hosts

    @staticmethod
    def _check(host: str, port: int) -> None:
        if not _HOST_RE.match(host) or not 0 < port < 65536:
            raise ShellUiError("ssh_invalid_host")

    async def async_scan(self, host: str, port: int) -> dict[str, Any]:
        """Ask a host for its keys and compare them with the trusted ones."""
        self._check(host, port)
        _, out, _ = await _run(
            ["ssh-keyscan", "-T", "5", "-p", str(port), host], _SCAN_TIMEOUT
        )
        keys = {}
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 3 and _valid_key(parts[1], parts[2]):
                keys[parts[1]] = parts[2]
        if not keys:
            raise ShellUiError("ssh_unreachable", host=f"{host}:{port}")
        known = await self.hass.async_add_executor_job(self._known, host, port)
        if any(kind in keys and keys[kind] != key for _, kind, key in known):
            status = "changed"
        elif set(keys.items()) <= {(kind, key) for _, kind, key in known}:
            status = "known"
        else:
            status = "new"
        return {
            "status": status,
            "keys": [
                {"type": kind, "key": keys[kind], "fingerprint": fingerprint(keys[kind])}
                for kind in sorted(keys)
            ],
        }

    def _known(self, host: str, port: int) -> list[tuple[int, str, str]]:
        name = host_name(host, port)
        return [
            (number, kind, key)
            for number, names, kind, key in _entries(_read(self.known_hosts))
            if any(_matches(pattern, name) for pattern in names)
        ]

    async def async_trust(
        self, host: str, port: int, keys: list[dict[str, str]], replace: bool
    ) -> None:
        """Trust the keys the person has confirmed."""
        self._check(host, port)
        new = {}
        for item in keys:
            kind, key = str(item.get("type")), str(item.get("key"))
            if not _valid_key(kind, key):
                raise ShellUiError("ssh_invalid_host")
            new[kind] = key
        async with self._lock:
            await self.hass.async_add_executor_job(
                self._trust, host, port, new, replace
            )

    def _trust(self, host: str, port: int, new: dict[str, str], replace: bool) -> None:
        name = host_name(host, port)
        lines = _read(self.known_hosts).splitlines()
        known = self._known(host, port)
        stale = {n for n, kind, key in known if new.get(kind, key) != key}
        if stale and not replace:
            raise ShellUiError("ssh_changed", host=name)
        have = {(kind, key) for _, kind, key in known}
        for number, names, kind, key in _entries("\n".join(lines)):
            if number not in stale:
                continue
            # The old entry stays as a comment, and other names on it stay valid
            others = [n for n in names if not _matches(n, name)]
            lines[number] = f"# replaced {date.today()}: {lines[number]}"
            if others:
                lines.append(f"{','.join(others)} {kind} {key}")
        lines += [f"{name} {k} {v}" for k, v in new.items() if (k, v) not in have]
        self._write_known_hosts(lines)

    # ------------------------------------------------------------------ test

    async def async_test(
        self, host: str, port: int, user: str, key: str, alias: bool
    ) -> dict[str, Any]:
        """Connect and run `true`. Return the outcome and the command to use."""
        self._check(host, port)
        info = await self.async_info()
        known_hosts = f"UserKnownHostsFile={self.known_hosts}"
        if alias:
            if host not in [a["name"] for a in info["aliases"]]:
                raise ShellUiError("ssh_invalid_host")
            options = ["-F", str(self.dir / "config"), "-o", known_hosts, host]
        else:
            if not _USER_RE.match(user):
                raise ShellUiError("ssh_invalid_user")
            if key not in [k["name"] for k in info["keys"]]:
                raise ShellUiError("ssh_no_key")
            options = ["-i", str(self.dir / key), "-o", known_hosts]
            options += ["-p", str(port)] if port != 22 else []
            options.append(f"{user}@{host}")
        checks = ["BatchMode=yes", "ConnectTimeout=8", "StrictHostKeyChecking=yes"]
        if not alias:
            checks.append("IdentitiesOnly=yes")
        extra = [x for check in checks for x in ("-o", check)]
        code, _, err = await _run(["ssh", *extra, *options, "true"], _TEST_TIMEOUT)
        # 255 is ssh itself failing. Anything else means that it connected
        reason = None
        if code == 255:
            reason = next((r for text, r in _REASONS if text in err), "other")
        return {
            "ok": code != 255,
            "reason": reason,
            "detail": err.strip()[-1500:],
            "command": shlex.join(["ssh", *options]),
        }
