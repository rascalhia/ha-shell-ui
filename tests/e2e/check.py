"""End-to-end check against a real, disposable Home Assistant.

It only uses public interfaces (HTTP, WebSocket, the browser and the log), so it
works with any version, including the ones that test helpers do not support yet.

Usage: python check.py CONFIG_DIR prepare   before Home Assistant starts
       python check.py CONFIG_DIR first     on a new Home Assistant
       python check.py CONFIG_DIR restarted after restarting it
       python check.py CONFIG_DIR log       with the log in the standard input
"""

import asyncio
import json
from pathlib import Path
import re
import shutil
import sys

import aiohttp
from playwright.async_api import async_playwright

URL = "http://localhost:8123"
CLIENT = {"client_id": f"{URL}/"}
ROOT = Path(__file__).parents[2]


def expect(name: str, value, wanted) -> None:
    print(("ok  " if value == wanted else "FAIL"), name)
    if value != wanted:
        raise SystemExit(f"{name}: expected {wanted!r}, got {value!r}")


class HomeAssistant:
    def __init__(self, session: aiohttp.ClientSession, config: Path) -> None:
        self.session = session
        self.tokens = config / "e2e_tokens.json"
        self.auth: dict = {}
        self.ids = 0

    async def http(self, method: str, path: str, **kwargs):
        headers = {}
        if self.auth:
            headers["Authorization"] = f"Bearer {self.auth['access_token']}"
        async with self.session.request(
            method, URL + path, headers=headers, **kwargs
        ) as response:
            if response.status >= 400:
                raise SystemExit(f"{path}: {response.status} {await response.text()}")
            return await response.json()

    async def wait(self) -> None:
        for _ in range(180):
            try:
                async with self.session.get(f"{URL}/api/onboarding") as response:
                    if response.status in (200, 404):
                        return
            except aiohttp.ClientError:
                pass
            await asyncio.sleep(1)
        raise SystemExit("Home Assistant did not start")

    async def login(self, first: bool) -> None:
        if first:
            user = {"name": "Test", "username": "test", "password": "test-password"}
            code = await self.http(
                "POST", "/api/onboarding/users", json={**CLIENT, **user, "language": "en"}
            )
            grant = {"grant_type": "authorization_code", "code": code["auth_code"]}
        else:
            saved = json.loads(self.tokens.read_text())
            grant = {
                "grant_type": "refresh_token",
                "refresh_token": saved["refresh_token"],
            }
        new = await self.http("POST", "/auth/token", data={**CLIENT, **grant})
        self.auth = grant | new
        self.tokens.write_text(json.dumps(self.auth))
        if first:
            for step in ("core_config", "analytics"):
                await self.http("POST", f"/api/onboarding/{step}", json={})
            await self.http(
                "POST",
                "/api/onboarding/integration",
                json={**CLIENT, "redirect_uri": f"{URL}/"},
            )

    async def connect(self) -> None:
        self.ws = await self.session.ws_connect(f"{URL}/api/websocket")
        await self.ws.receive_json()
        await self.ws.send_json(
            {"type": "auth", "access_token": self.auth["access_token"]}
        )
        expect("websocket login", (await self.ws.receive_json())["type"], "auth_ok")

    async def call(self, kind: str, **data):
        self.ids += 1
        await self.ws.send_json({"id": self.ids, "type": f"shell_ui/{kind}", **data})
        while True:
            message = await self.ws.receive_json(timeout=30)
            if message.get("id") == self.ids and message["type"] == "result":
                if not message["success"]:
                    raise SystemExit(f"{kind}: {message['error']}")
                return message["result"]

    async def action(self, script: str, **data):
        path = f"/api/services/shell_ui/{script}?return_response"
        return (await self.http("POST", path, json=data))["service_response"]

    async def state(self, entity: str) -> dict:
        return await self.http("GET", f"/api/states/{entity}")

    async def finish(self, run: dict) -> dict:
        for _ in range(60):
            run = await self.call("output", run_id=run["id"])
            if run["status"] != "running":
                return run
            await asyncio.sleep(0.5)
        raise SystemExit("the run did not finish")


async def first(ha: HomeAssistant) -> None:
    flow = await ha.http(
        "POST", "/api/config/config_entries/flow", json={"handler": "shell_ui"}
    )
    path = f"/api/config/config_entries/flow/{flow['flow_id']}"
    done = await ha.http("POST", path, json={})
    expect("set up from the UI", done["type"], "create_entry")
    expect("imports YAML", await ha.call("import", ids=["hello", "volume"]), ["hello", "volume"])
    result = await ha.action("hello")
    expect("pipes", (result["stdout"], result["returncode"]), ("HELLO", 0))
    result = await ha.action("volume", volume="5; id")
    expect("template command", result["stdout"], "volume 5; id")

    for interpreter, content in (
        ("bash", 'for i in 1 2; do echo "$i $who"; done; echo "$token"; [[ 1 == 1 ]]'),
        ("sh", 'for i in 1 2; do echo "$i $who"; done; echo "$token"'),
        ("python3", "import os\nfor i in 1, 2: print(i, os.environ['who'])\nprint(os.environ['token'])"),
    ):
        expect(
            f"{interpreter} syntax check",
            await ha.call("check", interpreter=interpreter, content=content),
            None,
        )
        data = {
            "name": f"Test {interpreter}",
            "interpreter": interpreter,
            "content": content,
            "fields": [{"name": "who", "default": "me"}],
            "secrets": [{"name": "token", "secret": "token"}],
            "keep_output": True,
        }
        script = await ha.call("save", data=data)
        result = await ha.action(script["id"], who="$(id)")
        expect(f"{interpreter} script", result["stdout"], "1 $(id)\n2 $(id)\n***")

    entity = "button.shell_ui_test_bash"
    await ha.http("POST", "/api/services/button/press", json={"entity_id": entity})
    for _ in range(20):
        state = await ha.state(entity)
        if not state["attributes"]["running"]:
            break
        await asyncio.sleep(0.5)
    expect("button", state["attributes"]["last_status"], "ok")

    data = {"name": "Number", "content": "echo text; echo 42.5", "sensor": True, "unit": "%"}
    await ha.call("save", data=data)
    await ha.action("number")
    state = await ha.state("sensor.shell_ui_number")
    found = (state["state"], state["attributes"]["state_class"])
    expect("sensor", found, ("42.5", "measurement"))

    data = {"name": "Slow", "content": "sleep 60 & echo started; wait", "timeout": 0}
    await ha.call("save", data=data)
    run = await ha.call("run", script_id="slow")
    await asyncio.sleep(1)
    await ha.call("stop", run_id=run["id"])
    expect("stop", (await ha.finish(run))["status"], "stopped")
    await ha.call("bulk", ids=["slow"], changes={"timeout": 1, "notify": True})
    run = await ha.finish(await ha.call("run", script_id="slow"))
    expect("timeout", run["status"], "timeout")

    await ha.call("archive", script_id="slow", archived=True)
    expect("archived button", (await ha.state("button.shell_ui_slow"))["state"], "unavailable")
    await ha.call("delete", script_id="slow")
    states = [s["entity_id"] for s in await ha.http("GET", "/api/states")]
    expect("deleted button", "button.shell_ui_slow" in states, False)

    info = await ha.call("ssh")
    expect("ssh client", info["available"], True)
    if not info["keys"]:
        await ha.call("ssh_create_key")
    [key] = (await ha.call("ssh"))["keys"]
    expect("ssh key", key["public"].startswith("ssh-ed25519 "), True)
    # Left running, to be cut by the restart
    await ha.call("save", data={"name": "Cut", "content": "sleep 300", "timeout": 0})
    await ha.call("run", script_id="cut")
    await asyncio.sleep(3)


async def restarted(ha: HomeAssistant) -> None:
    script = await ha.call("get", script_id="cut")
    expect("run cut by the restart", script["last_run"]["status"], "stopped")
    script = await ha.call("get", script_id="test_bash")
    run = await ha.call("output", run_id=script["last_run"]["id"])
    expect("output after the restart", run["stdout"], "1 me\n2 me\n***\n")
    # The output was not kept, so the value comes from Home Assistant itself
    state = await ha.state("sensor.shell_ui_number")
    expect("sensor after the restart", state["state"], "42.5")
    expect("action after the restart", (await ha.action("hello"))["stdout"], "HELLO")


async def panel(ha: HomeAssistant, stage: str) -> None:
    """Open the panel in a browser and run a script in it."""
    tokens = {**ha.auth, "hassUrl": URL, "clientId": f"{URL}/", "expires": 9e15}
    storage = json.dumps(json.dumps(tokens))
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        context = await browser.new_context(viewport={"width": 360, "height": 780})
        await context.add_init_script(f"localStorage.hassTokens={storage}")
        page = await context.new_page()
        errors = []
        page.on(
            "pageerror",
            lambda e: errors.append(str(e)) if "shell-ui" in (e.stack or "") else None,
        )
        await page.goto(f"{URL}/shell-ui")
        root = page.locator("shell-ui-panel")
        try:
            await root.get_by_text("Hello", exact=True).click(timeout=60000)
            await root.get_by_role("tab", name="Runs").click()
            await root.get_by_role("button", name="Run", exact=True).click()
            await root.locator("pre", has_text="HELLO").wait_for(timeout=20000)
            await root.get_by_role("tab", name="Script").click()
            await root.get_by_role("button", name="Duplicate", exact=True).click()
            name = root.get_by_label("Name", exact=True)
            expect("name of the copy", await name.input_value(), "Hello (copy)")
            await name.fill(f"Copy {stage}")
            await root.get_by_role("button", name="Save", exact=True).click()
            await root.get_by_text(f"shell_ui.copy_{stage}", exact=True).first.wait_for()
        except Exception:
            await page.screenshot(path="panel.png")
            raise
        expect("panel runs and duplicates a script", errors, [])
        keys = ("interpreter", "content", "timeout", "parallel", "fields", "secrets")
        original = await ha.call("get", script_id="hello")
        copy = await ha.call("get", script_id=f"copy_{stage}")
        expect("copy", [copy[k] for k in keys], [original[k] for k in keys])
        expect("copy without history", (copy["versions"], copy["last_run"]), ([], None))
        missing = await page.evaluate(
            "['ha-icon', 'ha-menu-button'].filter((x) => !customElements.get(x))"
        )
        expect("Home Assistant elements used by the panel", missing, [])
        await browser.close()


def check_log(log: str) -> None:
    """Fail on errors and on deprecation warnings about this integration."""
    entries = re.split(r"\n(?=\d{4}-\d\d-\d\d )", re.sub(r"\x1b\[[\d;]*m", "", log))
    allowed = (
        "has not been tested by Home Assistant",
        "Script slow: timeout",  # caused by this test
    )
    bad = [
        entry
        for entry in entries
        if re.search(r" (WARNING|ERROR|CRITICAL) ", entry)
        and re.search(r"shell_ui|shell-ui", entry)
        and not any(text in entry for text in allowed)
    ]
    expect("nothing about shell_ui in the log", bad, [])


async def main() -> None:
    config, stage = Path(sys.argv[1]), sys.argv[2]
    if stage == "prepare":
        shutil.copytree(Path(__file__).parent / "config", config, dirs_exist_ok=True)
        shutil.copytree(
            ROOT / "custom_components", config / "custom_components", dirs_exist_ok=True
        )
        return
    if stage == "log":
        check_log(sys.stdin.read())
        return
    async with aiohttp.ClientSession() as session:
        ha = HomeAssistant(session, config)
        await ha.wait()
        await ha.login(stage == "first")
        await ha.connect()
        for _ in range(180):
            info = await ha.http("GET", "/api/config")
            if info["state"] == "RUNNING":
                break
            await asyncio.sleep(1)
        print(f"--- Home Assistant {info['version']}, {stage}")
        await (first if stage == "first" else restarted)(ha)
        await panel(ha, stage)


asyncio.run(main())
