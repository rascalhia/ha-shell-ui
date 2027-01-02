"""Values from secrets.yaml."""

import json
from pathlib import Path

from homeassistant.exceptions import ServiceValidationError
import pytest

from custom_components.shell_ui.runner import Output
from custom_components.shell_ui.secrets import SecretsError, read

from .test_shell_ui import D, call, mgr  # noqa: F401

TEXT = """# comment
password: "hunter2 $(id) 'x'"
pin: 0123
yes_word: yes
empty:
key: |
  line one
  line two
a_list: [1, 2]
included: !include other.yaml
"""


@pytest.fixture
def secrets_file(hass, mgr):
    path = Path(hass.config.path("secrets.yaml"))
    path.write_text(TEXT)
    return path


def test_values_are_read_as_written(tmp_path):
    path = tmp_path / "secrets.yaml"
    assert read(path) == {}
    path.write_text(TEXT)
    assert read(path) == {
        "password": "hunter2 $(id) 'x'",
        "pin": "0123",
        "yes_word": "yes",
        "empty": "",
        "key": "line one\nline two\n",
    }
    path.write_text("ok: 1\npassword: 'topsecret\n")
    with pytest.raises(SecretsError) as err:
        read(path)
    assert "topsecret" not in str(err.value) and err.value.__cause__ is None


@pytest.mark.parametrize(
    ("interpreter", "content"),
    [
        ("bash", 'printf %s "$PASS" | wc -c; echo "got $PASS"; echo "$PASS" >&2'),
        (
            "python3",
            "import os,sys; p=os.environ['PASS']; print(len(p)); print('got', p); print(p, file=sys.stderr)",
        ),
    ],
)
async def test_script_receives_the_value_and_output_hides_it(
    hass, mgr, secrets_file, interpreter, content
):
    await mgr.async_save(
        {
            "name": "s",
            "interpreter": interpreter,
            "content": content,
            "secrets": [{"name": "PASS", "secret": "password"}],
        }
    )
    result = await call(hass, "s")
    assert result == {"stdout": "17\ngot ***", "stderr": "***", "returncode": 0}
    assert "hunter2" not in json.dumps(mgr.runs["s"][0].detail())
    # A changed value applies to the next run
    secrets_file.write_text("password: changed")
    assert (await call(hass, "s"))["stdout"] == "7\ngot ***"


async def test_command_receives_the_variable(hass, mgr, secrets_file):
    await mgr.async_save(
        {
            "name": "c",
            "interpreter": "command",
            "content": "printenv PIN",
            "secrets": [{"name": "PIN", "secret": "pin"}],
        }
    )
    assert mgr.runs == {}
    assert (await call(hass, "c"))["stdout"] == "***"


async def test_missing_secret_does_not_run(hass, mgr, secrets_file, tmp_path):
    await mgr.async_save(
        {
            "name": "m",
            "content": f"touch {tmp_path}/ran",
            "secrets": [{"name": "X", "secret": "nope"}],
        }
    )
    result = await call(hass, "m")
    assert result["returncode"] is None and result["stderr"] == "Not in secrets.yaml: nope"
    assert mgr.runs["m"][0].status == "error" and not (tmp_path / "ran").exists()


async def test_value_is_never_stored_or_sent(
    hass, mgr, secrets_file, hass_storage, hass_ws_client, hass_read_only_access_token
):
    await mgr.async_save(
        {
            "name": "s",
            "content": "echo $password",
            "secrets": [{"name": "password", "secret": "password"}],
        }
    )
    await call(hass, "s")
    exported = mgr.export(["s"])
    assert exported["scripts"][0]["secrets"] == [{"name": "password", "secret": "password"}]
    assert "hunter2" not in json.dumps(
        [exported, hass_storage[D]["data"], mgr.state()], default=str
    )
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "shell_ui/secrets"})
    assert (await ws.receive_json())["result"] == ["empty", "key", "password", "pin", "yes_word"]
    ro = await hass_ws_client(hass, hass_read_only_access_token)
    await ro.send_json({"id": 1, "type": "shell_ui/secrets"})
    assert (await ro.receive_json())["error"]["code"] == "unauthorized"


@pytest.mark.parametrize(
    "bad",
    [
        {"name": "x", "secret": ""},
        {"name": "a-b", "secret": "pin"},
        {"name": "", "secret": "pin"},
        {"name": "who", "secret": "pin"},
    ],
)
async def test_validation(hass, mgr, bad):
    with pytest.raises(ServiceValidationError):
        await mgr.async_save(
            {"name": "v", "content": "x", "fields": [{"name": "who"}], "secrets": [bad]}
        )


def test_mask_survives_the_size_limit():
    from custom_components.shell_ui.const import MAX_OUTPUT

    output = Output()
    output.masks = ["supersecret"]
    output.feed(b"supersecret" + b"." * (MAX_OUTPUT - 6))
    assert output.text().startswith("***.") and "secret" not in output.text()


async def test_older_scripts_and_files_still_load(hass, mgr):
    await mgr.async_save({"name": "old", "content": "echo 1"})
    data = mgr.export(["old"])["scripts"]
    del data[0]["secrets"], mgr.scripts["old"]["secrets"]
    await hass.config_entries.async_reload(hass.config_entries.async_entries(D)[0].entry_id)
    assert (await call(hass, "old"))["stdout"] == "1"
    assert await hass.data[D].async_import_file(data) == ["old"]
