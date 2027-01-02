"""Runs that survive a restart."""

import asyncio
import json

import pytest

from .test_shell_ui import D, call, mgr  # noqa: F401

H = "shell_ui_history"


async def restart(hass):
    entry = hass.config_entries.async_entries(D)[0]
    await hass.config_entries.async_reload(entry.entry_id)
    return hass.data[D]


async def test_runs_survive_and_output_is_opt_in(hass, mgr, hass_storage):
    await mgr.async_save({"name": "plain", "content": "echo private; exit 3"})
    await mgr.async_save({"name": "kept", "content": "echo first; echo é >&2", "keep_output": True})
    for name in ("plain", "kept", "kept"):
        await call(hass, name)
    before = [r.summary() for r in mgr.runs["kept"]]
    new = await restart(hass)
    assert new is not mgr
    assert [r.summary() for r in new.runs["kept"]] == before
    detail = new.runs["kept"][0].detail()
    assert (detail["stdout"], detail["stderr"], detail["output_lost"]) == ("first\n", "é\n", False)
    plain = new.runs["plain"][0].detail()
    assert (plain["returncode"], plain["stdout"], plain["output_lost"]) == (3, "", True)
    assert "private" not in json.dumps(hass_storage[H])
    # A second restart changes nothing, and new runs go first
    assert (await restart(hass)).runs["kept"][0].detail() == detail
    await call(hass, "kept")
    assert (
        len(hass.data[D].runs["kept"]) == 3 and hass.data[D].runs["kept"][1].id == before[0]["id"]
    )


async def test_long_output_is_cut(hass, mgr):
    await mgr.async_save(
        {
            "name": "g",
            "content": "head -c 50000 /dev/zero | tr '\\0' a; echo END",
            "keep_output": True,
        }
    )
    await call(hass, "g")
    assert not mgr.runs["g"][0].detail()["truncated"]
    detail = (await restart(hass)).runs["g"][0].detail()
    assert (
        detail["truncated"]
        and len(detail["stdout"]) == 16 * 1024
        and detail["stdout"].endswith("END\n")
    )


async def test_secrets_are_hidden_in_the_file(hass, mgr, hass_storage):
    with open(hass.config.path("secrets.yaml"), "w") as file:
        file.write("token: hunter2x")
    await mgr.async_save(
        {
            "name": "s",
            "content": "echo $t",
            "keep_output": True,
            "secrets": [{"name": "t", "secret": "token"}],
        }
    )
    await call(hass, "s")
    assert (await restart(hass)).runs["s"][0].stdout.text() == "***\n"
    assert "hunter2x" not in json.dumps(hass_storage)


@pytest.mark.parametrize("bulk", [True, False])
async def test_turning_it_off_erases_saved_outputs(hass, mgr, hass_storage, bulk):
    data = {"name": "k", "content": "echo private", "keep_output": True}
    await mgr.async_save(data)
    await call(hass, "k")
    mgr = await restart(hass)
    assert hass_storage[H]["data"]["runs"][0]["stdout"]["text"] == "private\n"
    if bulk:
        await mgr.async_bulk(["k"], {"keep_output": False})
    else:
        await mgr.async_save({**data, "keep_output": False}, "k")
    assert len(hass_storage[H]["data"]["runs"]) == 1
    assert "private" not in json.dumps(hass_storage[H])


async def test_interrupted_run_shows_as_stopped(hass, mgr, hass_storage):
    await mgr.async_save({"name": "i", "content": "sleep 30"})
    run = mgr.async_start("i", {}, "panel")
    await asyncio.sleep(0.2)
    crashed = json.loads(json.dumps(mgr._history_data()))
    assert crashed["runs"][0]["status"] == "running"
    run.stop_event.set()
    await run.task
    entry = hass.config_entries.async_entries(D)[0]
    await hass.config_entries.async_unload(entry.entry_id)
    hass_storage[H]["data"] = crashed  # as a power cut would leave it
    await hass.config_entries.async_setup(entry.entry_id)
    new = hass.data[D]
    assert new.runs["i"][0].status == new.scripts["i"]["last_run"]["status"] == "stopped"
    # It does not block new runs
    new.async_start("i", {}, "panel").stop_event.set()


async def test_deleting_a_script_erases_its_history(hass, mgr, hass_storage):
    await mgr.async_save({"name": "d", "content": "echo private", "keep_output": True})
    await call(hass, "d")
    mgr = await restart(hass)
    await mgr.async_archive("d", True)
    await mgr.async_delete("d")
    assert hass_storage[H]["data"] == {"runs": []}


async def test_restart_with_archived_scripts_logs_nothing(hass, mgr, caplog):
    await mgr.async_save({"name": "z", "content": "echo 1"})
    await mgr.async_archive("z", True)
    caplog.clear()
    await restart(hass)
    assert "Unable to remove unknown service" not in caplog.text
