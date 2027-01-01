"""Optional sensor with the result of a script, for charts and triggers."""

from __future__ import annotations

from math import isfinite
from typing import Any

from homeassistant.components.sensor import RestoreSensor, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from . import runner
from .const import DOMAIN, MAX_SENSOR_OUTPUT, MAX_STATE, SIGNAL_CHANGED
from .manager import ShellUiManager


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, add) -> None:
    manager: ShellUiManager = hass.data[DOMAIN]
    added: set[str] = set()

    @callback
    def sync() -> None:
        """Create and remove sensors as the option changes in the scripts."""
        wanted = {i for i, script in manager.scripts.items() if script["sensor"]}
        registry = er.async_get(hass)
        for script_id in added - wanted:
            if entity_id := registry.async_get_entity_id("sensor", DOMAIN, script_id):
                registry.async_remove(entity_id)
        new = sorted(wanted - added)
        added.clear()
        added.update(wanted)
        if new:
            add(ScriptSensor(manager, script_id) for script_id in new)

    sync()
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_CHANGED, sync))


class ScriptSensor(RestoreSensor):
    """The last line printed by the last run that worked."""

    _attr_should_poll = False
    # Long texts are available to templates, but not worth recording
    _unrecorded_attributes = frozenset({"output"})

    def __init__(self, manager: ShellUiManager, script_id: str) -> None:
        self._manager = manager
        self._script_id = script_id
        self._last = manager.scripts[script_id]
        self._attr_unique_id = script_id
        self.entity_id = f"sensor.{DOMAIN}_{script_id}"
        self._run_id: str | None = None
        self._value: str | None = None
        self._output: str | None = None

    @property
    def _script(self) -> dict[str, Any]:
        # Home Assistant still reads the sensor while removing it, when the
        # script may already be gone
        self._last = self._manager.scripts.get(self._script_id, self._last)
        return self._last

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
    def native_unit_of_measurement(self) -> str | None:
        return self._script["unit"] or None

    @property
    def state_class(self) -> SensorStateClass | None:
        return SensorStateClass.MEASUREMENT if self._script["unit"] else None

    @property
    def native_value(self) -> str | int | float | None:
        if self._value is None or not self._script["unit"]:
            return self._value
        # With a unit, Home Assistant only accepts numbers
        try:
            number = float(self._value)
        except ValueError:
            return None
        if not isfinite(number):
            return None
        return int(number) if number.is_integer() else number

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        last = self._script["last_run"] or {}
        return {
            "output": self._output,
            "last_status": last.get("status"),
            "last_run": last.get("started_at"),
        }

    @callback
    def _update(self) -> None:
        """Take the result of the newest run that worked, if it is still known."""
        for run in self._manager.runs.get(self._script_id, ()):
            if run.status != runner.OK:
                continue
            if run.id != self._run_id and not run.output_lost:
                self._run_id = run.id
                text = run.stdout.text().strip()
                self._value = text.splitlines()[-1].strip()[:MAX_STATE] if text else ""
                self._output = text[-MAX_SENSOR_OUTPUT:]
            return

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last := await self.async_get_last_sensor_data()) is not None:
            if last.native_value is not None:
                self._value = str(last.native_value)
        self._update()

        @callback
        def changed() -> None:
            # A deleted script is gone before its entity finishes being removed
            if self._script_id in self._manager.scripts:
                self._update()
                self.async_write_ha_state()

        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_CHANGED, changed)
        )
