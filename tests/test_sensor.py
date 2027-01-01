"""Optional sensor with the result of a script."""

import pytest
from homeassistant.helpers import entity_registry as er

from .test_history import restart
from .test_shell_ui import call, mgr  # noqa: F401

S = "sensor.shell_ui_s"


async def save(mgr, content, script_id="s", **options):  # noqa: F811
    data = {"name": "S", "content": content, "sensor": True, **options}
    await mgr.async_save(data, script_id if script_id in mgr.scripts else None)
    await mgr.hass.async_block_till_done()


async def test_text(hass, mgr):  # noqa: F811
    await save(mgr, "echo first; echo ' last '; echo")
    assert hass.states.get(S).state == "unknown"
    await call(hass, "s")
    state = hass.states.get(S)
    assert (state.state, state.attributes["output"]) == ("last", "first\n last")
    assert "state_class" not in state.attributes
    # A failure keeps the value and shows in the attribute
    await save(mgr, "echo broken; exit 1")
    await call(hass, "s")
    assert hass.states.get(S).state == "last"
    assert hass.states.get(S).attributes["last_status"] == "error"
    await save(mgr, "printf 'a%.0s' $(seq 400)")
    await call(hass, "s")
    assert hass.states.get(S).state == "a" * 255


@pytest.mark.parametrize(("output", "state"), [
    ("42", "42"), ("3.50", "3.5"), ("-1e2", "-100"), ("n/a", "unknown"), ("nan", "unknown"), ("inf", "unknown"), ("", "unknown"),
])
async def test_number(hass, mgr, output, state):  # noqa: F811
    await save(mgr, f"echo '{output}'", unit="%")
    await call(hass, "s")
    found = hass.states.get(S)
    assert found.state == state
    assert found.attributes["unit_of_measurement"] == "%" and found.attributes["state_class"] == "measurement"


async def test_option_creates_and_removes_the_sensor(hass, mgr):  # noqa: F811
    registry = er.async_get(hass)
    await save(mgr, "echo 1", sensor=False)
    await call(hass, "s")
    assert hass.states.get(S) is None and registry.async_get(S) is None
    await save(mgr, "echo 1")
    assert hass.states.get(S).state == "1"  # from the run that already happened
    await save(mgr, "echo 1", sensor=False)
    assert hass.states.get(S) is None and registry.async_get(S) is None
    await save(mgr, "echo 1")
    assert hass.states.get(S).state == "1"
    await mgr.async_archive("s", True)
    await hass.async_block_till_done()
    assert hass.states.get(S).state == "unavailable"
    await mgr.async_delete("s")
    await hass.async_block_till_done()
    assert hass.states.get(S) is None and registry.async_get(S) is None


async def test_import_over_an_existing_script(hass, mgr):  # noqa: F811
    await save(mgr, "echo 1", unit="GB")
    data = mgr.export(["s"])["scripts"]
    assert (data[0]["sensor"], data[0]["unit"]) == (True, "GB")
    await save(mgr, "echo 1", sensor=False)
    await mgr.async_import_file(data)
    await hass.async_block_till_done()
    assert hass.states.get(S).attributes["unit_of_measurement"] == "GB"


async def test_value_with_kept_output_survives_a_restart(hass, mgr):  # noqa: F811
    await save(mgr, "echo 7", unit="%", keep_output=True)
    await call(hass, "s")
    await restart(hass)
    await hass.async_block_till_done()
    assert hass.states.get(S).state == "7"


async def test_secret_is_hidden(hass, mgr):  # noqa: F811
    with open(hass.config.path("secrets.yaml"), "w") as file:
        file.write("token: hunter2x")
    await save(mgr, "echo $t", secrets=[{"name": "t", "secret": "token"}])
    await call(hass, "s")
    assert hass.states.get(S).state == "***" and "hunter2x" not in str(hass.states.get(S))
