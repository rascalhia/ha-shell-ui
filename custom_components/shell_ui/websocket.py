"""API used by the panel. Every command requires an administrator."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any

try:
    import probatio as vol
except ImportError:  # Home Assistant versions before probatio
    import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN, SIGNAL_CHANGED
from .manager import ShellUiError, ShellUiManager


def _command(schema: dict) -> Callable:
    """Register a command that returns the function's result."""

    def decorator(func: Callable) -> Callable:
        @websocket_api.websocket_command(schema)
        @websocket_api.require_admin
        @websocket_api.async_response
        @wraps(func)
        async def wrapper(
            hass: HomeAssistant,
            connection: websocket_api.ActiveConnection,
            msg: dict[str, Any],
        ) -> None:
            manager = hass.data.get(DOMAIN)
            if manager is None:
                connection.send_error(msg["id"], "not_loaded", "not_loaded")
                return
            try:
                result = await func(manager, msg)
            except ShellUiError as err:
                detail = ", ".join(err.placeholders.values())
                connection.send_error(msg["id"], err.code, detail)
            except HomeAssistantError as err:
                connection.send_error(msg["id"], "failed", str(err))
            else:
                connection.send_result(msg["id"], result)

        return wrapper

    return decorator


@callback
@websocket_api.websocket_command({vol.Required("type"): "shell_ui/subscribe"})
@websocket_api.require_admin
def ws_subscribe(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Send the state now and on every change."""

    @callback
    def send() -> None:
        if manager := hass.data.get(DOMAIN):
            connection.send_message(
                websocket_api.event_message(msg["id"], manager.state())
            )

    connection.subscriptions[msg["id"]] = async_dispatcher_connect(
        hass, SIGNAL_CHANGED, send
    )
    connection.send_result(msg["id"])
    send()


@_command({vol.Required("type"): "shell_ui/get", vol.Required("script_id"): str})
async def ws_get(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return manager.get(msg["script_id"])


@_command(
    {
        vol.Required("type"): "shell_ui/save",
        vol.Optional("script_id"): str,
        vol.Required("data"): dict,
    }
)
async def ws_save(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return await manager.async_save(msg["data"], msg.get("script_id"))


@_command(
    {
        vol.Required("type"): "shell_ui/bulk",
        vol.Required("ids"): [str],
        vol.Required("changes"): dict,
    }
)
async def ws_bulk(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    await manager.async_bulk(msg["ids"], msg["changes"])


@_command({vol.Required("type"): "shell_ui/export", vol.Required("ids"): [str]})
async def ws_export(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return manager.export(msg["ids"])


@_command(
    {vol.Required("type"): "shell_ui/import_file", vol.Required("scripts"): list}
)
async def ws_import_file(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return await manager.async_import_file(msg["scripts"])


@_command(
    {
        vol.Required("type"): "shell_ui/check",
        vol.Required("interpreter"): str,
        vol.Required("content"): str,
    }
)
async def ws_check(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return await manager.async_check(msg["interpreter"], msg["content"])


@_command(
    {
        vol.Required("type"): "shell_ui/archive",
        vol.Required("script_id"): str,
        vol.Required("archived"): bool,
    }
)
async def ws_archive(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    await manager.async_archive(msg["script_id"], msg["archived"])


@_command({vol.Required("type"): "shell_ui/delete", vol.Required("script_id"): str})
async def ws_delete(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    await manager.async_delete(msg["script_id"])


@_command(
    {
        vol.Required("type"): "shell_ui/run",
        vol.Required("script_id"): str,
        vol.Optional("data", default=dict): dict,
    }
)
async def ws_run(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return manager.async_start(msg["script_id"], msg["data"], "panel").detail()


@_command({vol.Required("type"): "shell_ui/output", vol.Required("run_id"): str})
async def ws_output(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return manager.find_run(msg["run_id"]).detail()


@_command({vol.Required("type"): "shell_ui/stop", vol.Required("run_id"): str})
async def ws_stop(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    manager.find_run(msg["run_id"]).stop_event.set()


@_command({vol.Required("type"): "shell_ui/import_list"})
async def ws_import_list(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return await manager.async_import_candidates()


@_command({vol.Required("type"): "shell_ui/import", vol.Required("ids"): [str]})
async def ws_import(manager: ShellUiManager, msg: dict[str, Any]) -> Any:
    return await manager.async_import(msg["ids"])


@callback
def async_register(hass: HomeAssistant) -> None:
    for command in (
        ws_subscribe,
        ws_get,
        ws_save,
        ws_bulk,
        ws_export,
        ws_import_file,
        ws_check,
        ws_archive,
        ws_delete,
        ws_run,
        ws_output,
        ws_stop,
        ws_import_list,
        ws_import,
    ):
        websocket_api.async_register_command(hass, command)
