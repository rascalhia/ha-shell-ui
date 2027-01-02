import asyncio
from contextlib import suppress
from pathlib import Path
from unittest.mock import patch

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.setup import async_setup_component
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

D = "shell_ui"
YAML = {
    "shell_command": {
        "hello": "echo hello | tr a-z A-Z",
        "volume": "echo vol {{ volume }} {{ states('sun.sun') }}",
    }
}


@pytest.fixture
async def mgr(hass, tmp_path, hass_storage):
    hass.config.config_dir = str(tmp_path)
    assert await async_setup_component(hass, "http", {})
    with (
        patch("homeassistant.components.frontend.async_setup", return_value=True),
        patch("homeassistant.components.panel_custom.async_setup", return_value=True),
    ):
        entry = MockConfigEntry(domain=D)
        entry.add_to_hass(hass)
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    yield hass.data[D]
    if entry.state.name == "LOADED":
        await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


async def call(hass, name, data=None):
    return await hass.services.async_call(D, name, data or {}, blocking=True, return_response=True)


async def test_multiline_and_fields(hass, mgr):
    await mgr.async_save(
        {
            "name": "Olá World",
            "content": 'for i in 1 2; do\n echo "$i $who"\ndone; pwd',
            "fields": [{"name": "who", "required": True}],
        }
    )
    r = await call(hass, "ola_world", {"who": "$(id); `id` ção"})
    assert r["stdout"] == f"1 $(id); `id` ção\n2 $(id); `id` ção\n{hass.config.config_dir}"
    with pytest.raises(ServiceValidationError):
        await call(hass, "ola_world")
    with pytest.raises(ServiceValidationError):
        await call(hass, "ola_world", {"who": "x", "PATH": "/x"})


async def test_nonzero(hass, mgr):
    events = []
    hass.bus.async_listen("shell_ui_finished", events.append)
    await mgr.async_save({"name": "f", "content": "echo x >&2; exit 3"})
    assert await call(hass, "f") == {"stdout": "", "stderr": "x", "returncode": 3}
    await hass.async_block_till_done()
    assert events[0].data["status"] == "error"
    s = hass.states.get("button.shell_ui_f")
    assert s.attributes["last_returncode"] == 3


async def test_timeout_kills_children(hass, mgr, tmp_path):
    await mgr.async_save(
        {"name": "t", "content": f"sleep 60 & echo $! > {tmp_path}/pid; wait", "timeout": 1}
    )
    with pytest.raises(HomeAssistantError):
        await call(hass, "t")
    pid = int((tmp_path / "pid").read_text())
    await asyncio.sleep(0.2)
    with suppress(FileNotFoundError):
        assert Path(f"/proc/{pid}/stat").read_text().split()[2] == "Z"


async def test_stop_and_single(hass, mgr):
    await mgr.async_save({"name": "s", "content": "sleep 30", "timeout": 0})
    run = mgr.async_start("s", {}, "panel")
    with pytest.raises(ServiceValidationError):
        mgr.async_start("s", {}, "panel")
    await asyncio.sleep(0.2)
    run.stop_event.set()
    await run.task
    assert run.status == "stopped"


async def test_background_child_does_not_block(hass, mgr):
    await mgr.async_save({"name": "b", "content": "sleep 5 & echo ready", "timeout": 4})
    r = await call(hass, "b")
    assert r["returncode"] == 0 and r["stdout"] == "ready"


async def test_cancelled_caller_stops_script(hass, mgr):
    await mgr.async_save({"name": "c", "content": "sleep 30"})
    task = asyncio.create_task(call(hass, "c"))
    await asyncio.sleep(0.3)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    run = mgr.runs["c"][0]
    await run.task
    assert run.status == "stopped"


async def test_big_output(hass, mgr):
    await mgr.async_save(
        {"name": "g", "content": "head -c 2000000 /dev/zero | tr '\\0' a; echo END"}
    )
    await call(hass, "g")
    d = mgr.runs["g"][0].detail()
    assert d["truncated"] and len(d["stdout"]) == 256 * 1024 and d["stdout"].endswith("END\n")


async def test_import(hass, mgr):
    with patch("homeassistant.config.async_hass_config_yaml", return_value=YAML):
        assert await mgr.async_import(["hello", "volume"]) == ["hello", "volume"]
        assert all(c["exists"] for c in await mgr.async_import_candidates())
    assert (await call(hass, "hello"))["stdout"] == "HELLO"
    assert [f["name"] for f in mgr.scripts["volume"]["fields"]] == ["volume"]
    assert (await call(hass, "volume", {"volume": "5; id"}))["stdout"] == "vol 5; id unknown"


async def test_archive_versions_persist(hass, mgr, hass_storage):
    await mgr.async_save({"name": "a", "content": "echo 1"})
    await mgr.async_save({"name": "A2", "content": "echo 2"}, "a")
    assert mgr.scripts["a"]["versions"][0]["content"] == "echo 1"
    await mgr.async_archive("a", True)
    assert not hass.services.has_service(D, "a")
    await hass.async_block_till_done()
    assert hass.states.get("button.shell_ui_a").state == "unavailable"
    with pytest.raises(ServiceValidationError):
        await mgr.async_save({"name": "a", "content": "x"})
    entry = hass.config_entries.async_entries(D)[0]
    assert hass_storage[D]["data"]["scripts"][0]["content"] == "echo 2"
    await hass.config_entries.async_reload(entry.entry_id)
    m2 = hass.data[D]
    assert m2.scripts["a"]["archived"] and m2 is not mgr
    await m2.async_archive("a", False)
    assert (await call(hass, "a"))["stdout"] == "2"


async def test_button(hass, mgr):
    await mgr.async_save({"name": "p", "content": "echo hi"})
    await hass.async_block_till_done()
    await hass.services.async_call(
        "button", "press", {"entity_id": "button.shell_ui_p"}, blocking=True
    )
    await mgr.runs["p"][0].task
    assert mgr.runs["p"][0].stdout.text() == "hi\n"


async def test_websocket_admin_only(
    hass, mgr, hass_ws_client, hass_admin_user, hass_read_only_access_token
):
    ws = await hass_ws_client(hass)
    await ws.send_json(
        {"id": 1, "type": "shell_ui/save", "data": {"name": "w", "content": "echo w"}}
    )
    assert (await ws.receive_json())["success"]
    await ws.send_json(
        {"id": 2, "type": "shell_ui/save", "data": {"name": "w", "content": "echo w"}}
    )
    assert (await ws.receive_json())["error"]["code"] == "id_exists"
    ro = await hass_ws_client(hass, hass_read_only_access_token)
    for i, m in enumerate(
        [
            {"type": "shell_ui/run", "script_id": "w"},
            {"type": "shell_ui/subscribe"},
            {"type": "shell_ui/get", "script_id": "w"},
        ],
        1,
    ):
        await ro.send_json({"id": i, **m})
        assert (await ro.receive_json())["error"]["code"] == "unauthorized"


async def test_action_descriptions(hass, mgr):
    from homeassistant.helpers.service import async_get_all_descriptions

    await mgr.async_save(
        {
            "name": "Disk usage",
            "description": "Show the disk",
            "content": "df",
            "fields": [{"name": "folder", "default": "/"}],
        }
    )
    d = (await async_get_all_descriptions(hass))[D]["disk_usage"]
    assert (d["name"], d["description"]) == ("Disk usage", "Show the disk")
    assert d["fields"]["folder"]["default"] == "/"


async def test_delete_only_archived(hass, mgr, hass_storage):
    await mgr.async_save({"name": "d", "content": "echo 1; sleep 30"})
    await mgr.async_save({"name": "keep", "content": "echo 2"})
    await hass.async_block_till_done()
    with pytest.raises(ServiceValidationError):
        await mgr.async_delete("d")
    run = mgr.async_start("d", {}, "panel")
    await mgr.async_archive("d", True)
    with pytest.raises(ServiceValidationError):
        await mgr.async_delete("d")
    run.stop_event.set()
    await run.task
    await mgr.async_delete("d")
    await hass.async_block_till_done()
    assert hass.states.get("button.shell_ui_d") is None
    assert hass.states.get("button.shell_ui_keep") is not None
    assert "d" not in mgr.runs and not hass.services.has_service(D, "d")
    assert [s["id"] for s in hass_storage[D]["data"]["scripts"]] == ["keep"]
    # The identifier is free again
    await mgr.async_save({"name": "d", "content": "echo new"})
    await hass.async_block_till_done()
    assert hass.states.get("button.shell_ui_d").state == "unknown"
    assert (await call(hass, "d"))["stdout"] == "new"


async def test_delete_admin_only(hass, mgr, hass_ws_client, hass_read_only_access_token):
    await mgr.async_save({"name": "w", "content": "echo w"})
    await mgr.async_archive("w", True)
    ro = await hass_ws_client(hass, hass_read_only_access_token)
    await ro.send_json({"id": 1, "type": "shell_ui/delete", "script_id": "w"})
    assert (await ro.receive_json())["error"]["code"] == "unauthorized"
    assert "w" in mgr.scripts


@pytest.mark.parametrize(
    ("interpreter", "good", "bad"),
    [
        ("bash", "for i in 1 2; do\n echo $i\ndone", "if true; then\n echo 1"),
        ("sh", "echo ok", "echo $(("),
        ("python3", "print(1)", "def x(:\n  pass"),
        ("command", "echo {{ states('sun.sun') }}", "echo {{ x "),
        ("command", "echo 'a b'", "echo 'a b"),
    ],
)
async def test_check(hass, mgr, tmp_path, interpreter, good, bad):
    assert await mgr.async_check(interpreter, good) is None
    assert await mgr.async_check(interpreter, bad)
    # Checking never runs the script
    assert (
        interpreter == "command" or await mgr.async_check("bash", f"touch {tmp_path}/ran") is None
    )
    assert not (tmp_path / "ran").exists()


async def test_notify_on_failure(hass, mgr):
    from homeassistant.components import persistent_notification as pn

    def message(script_id):
        return (
            pn._async_get_or_create_notifications(hass)
            .get(f"shell_ui_{script_id}", {})
            .get("message")
        )

    await mgr.async_save({"name": "n", "content": "echo '```oops' >&2; exit 3", "notify": True})
    await mgr.async_save({"name": "quiet", "content": "exit 1"})
    await mgr.async_save({"name": "slow", "content": "sleep 9", "timeout": 1, "notify": True})
    await call(hass, "n")
    await call(hass, "quiet")
    with pytest.raises(HomeAssistantError):
        await call(hass, "slow")
    assert message("n") == "Code 3\n\n````\n```oops\n````"
    assert message("quiet") is None
    assert message("slow") == "Timed out"
    # The warning goes away once the script works again
    await mgr.async_save({"name": "n", "content": "true", "notify": True}, "n")
    await call(hass, "n")
    assert message("n") is None


async def test_loads_scripts_from_older_versions(hass, mgr):
    await mgr.async_save({"name": "old", "content": "echo 1"})
    del mgr.scripts["old"]["notify"]
    await hass.config_entries.async_reload(hass.config_entries.async_entries(D)[0].entry_id)
    assert hass.data[D].scripts["old"]["notify"] is False
    assert (await call(hass, "old"))["stdout"] == "1"


async def test_bulk(hass, mgr):
    for name in "xyz":
        await mgr.async_save({"name": name, "content": "echo 1", "confirm": True})
    await mgr.async_bulk(["x", "y"], {"timeout": 1800, "notify": True, "content": "ignored"})
    assert [mgr.scripts[i]["timeout"] for i in "xyz"] == [1800, 1800, 60]
    assert mgr.scripts["x"]["notify"] and mgr.scripts["x"]["confirm"]
    assert mgr.scripts["x"]["content"] == "echo 1"
    # An error changes nothing
    for ids, changes in (
        (["x", "nope"], {"timeout": 5}),
        (["x"], {"timeout": -1, "confirm": False}),
    ):
        with pytest.raises(ServiceValidationError):
            await mgr.async_bulk(ids, changes)
    assert mgr.scripts["x"]["timeout"] == 1800 and mgr.scripts["x"]["confirm"]


async def test_export_import_file(hass, mgr):
    await mgr.async_save(
        {
            "name": "b",
            "content": "echo 1",
            "timeout": 5,
            "fields": [{"name": "who", "default": "me"}],
        }
    )
    await mgr.async_save({"name": "a", "content": "echo a"})
    data = mgr.export(["b", "a"])
    assert [s["id"] for s in data["scripts"]] == ["a", "b"]
    assert "last_run" not in data["scripts"][0] and "versions" not in data["scripts"][0]

    await mgr.async_archive("a", True)
    await mgr.async_delete("a")
    await mgr.async_save({"name": "b", "content": "echo changed"}, "b")
    await hass.async_block_till_done()
    assert await mgr.async_import_file(data["scripts"]) == ["a", "b"]
    await hass.async_block_till_done()
    assert mgr.export(["a", "b"]) == data
    assert mgr.scripts["b"]["versions"][-1]["content"] == "echo changed"
    assert (await call(hass, "a"))["stdout"] == "a"
    assert hass.states.get("button.shell_ui_a").state == "unknown"


@pytest.mark.parametrize(
    "bad",
    [
        "text",
        {"name": "x"},
        {"id": "../x", "name": "x", "content": "x"},
        {"id": "new", "name": "x", "content": "x"},
        {"id": "y", "name": "y", "content": ""},
        {"id": "y", "name": "y", "content": "x", "fields": ["z"]},
    ],
)
async def test_import_file_is_all_or_none(hass, mgr, bad):
    good = {"id": "new", "name": "New", "content": "echo 1"}
    with pytest.raises(ServiceValidationError):
        await mgr.async_import_file([good, bad])
    assert not mgr.scripts
