"""One button per script, for use in dashboards."""

from __future__ import annotations

from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMAIN, SIGNAL_CHANGED, SIGNAL_NEW_SCRIPT
from .manager import ShellUiManager


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add) -> None:
    manager: ShellUiManager = hass.data[DOMAIN]
    add(ScriptButton(manager, script_id) for script_id in manager.scripts)

    @callback
    def new_script(script_id: str) -> None:
        add([ScriptButton(manager, script_id)])

    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_NEW_SCRIPT, new_script))


class ScriptButton(ButtonEntity):
    """Run the script in the background when pressed."""

    _attr_should_poll = False

    def __init__(self, manager: ShellUiManager, script_id: str) -> None:
        self._manager = manager
        self._script_id = script_id
        self._attr_unique_id = script_id
        self.entity_id = f"button.{DOMAIN}_{script_id}"

    @property
    def _script(self) -> dict[str, Any]:
        return self._manager.scripts[self._script_id]

    @property
    def name(self) -> str:
        return self._script["name"]

    @property
    def icon(self) -> str:
        return self._script["icon"]

    @property
    def available(self) -> bool:
        return not self._script["archived"]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        last = self._script["last_run"] or {}
        running = any(
            r.status == "running" for r in self._manager.runs.get(self._script_id, ())
        )
        return {
            "running": running,
            "last_status": last.get("status"),
            "last_returncode": last.get("returncode"),
            "last_run": last.get("started_at"),
            "last_duration": last.get("duration"),
        }

    async def async_added_to_hass(self) -> None:
        @callback
        def changed() -> None:
            # A deleted script is gone before its entity finishes being removed
            if self._script_id in self._manager.scripts:
                self.async_write_ha_state()

        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_CHANGED, changed)
        )

    async def async_press(self) -> None:
        self._manager.async_start(self._script_id, {}, "button")
