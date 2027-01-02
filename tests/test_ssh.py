"""Tests against a real SSH server on localhost."""

import getpass
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time
from unittest.mock import patch

from homeassistant.exceptions import ServiceValidationError
import pytest

from custom_components.shell_ui.ssh import SshManager, _aliases, fingerprint

SSHD = shutil.which("sshd") or shutil.which("sshd", path="/usr/sbin")
HOST = "127.0.0.1"


@pytest.fixture
def ssh(hass, tmp_path):
    hass.config.config_dir = str(tmp_path / "config")
    (tmp_path / "config").mkdir()
    manager = SshManager(hass)
    manager.home = tmp_path / "home"
    manager.home.mkdir()
    return manager


def keygen(path):
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", path], check=True)
    return Path(f"{path}.pub").read_text().split()[:2]


@pytest.fixture
def server(tmp_path, socket_enabled):
    """An SSH server that accepts the keys in `authorized`."""
    if not SSHD:
        assert not os.environ.get("CI"), "sshd is required in CI"
        pytest.skip("sshd is not installed")
    if os.getuid() == 0:
        Path("/run/sshd").mkdir(exist_ok=True)
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        port = sock.getsockname()[1]
    folder = tmp_path / "server"
    folder.mkdir()
    keygen(folder / "key")
    (folder / "authorized").touch()
    (folder / "conf").write_text(
        f"Port {port}\nListenAddress {HOST}\nHostKey {folder}/key\nPidFile none\n"
        f"AuthorizedKeysFile {folder}/authorized\nStrictModes no\nUsePAM no\n"
        "PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin yes\n"
    )
    # Without this, OpenSSH 9.8+ blocks the retry after a refused key
    with (folder / "conf").open("a") as file:
        file.write("PerSourcePenalties no\n")
    if subprocess.run([SSHD, "-t", "-f", folder / "conf"], capture_output=True).returncode:
        text = (folder / "conf").read_text()
        (folder / "conf").write_text(text.replace("PerSourcePenalties no\n", ""))
    process = subprocess.Popen([SSHD, "-D", "-e", "-f", folder / "conf"])
    for _ in range(50):
        with socket.socket() as sock:
            if sock.connect_ex((HOST, port)) == 0:
                break
        time.sleep(0.1)
    yield port, folder
    process.terminate()
    process.wait()


async def test_first_connection(hass, ssh, server):
    """From nothing to a working connection, with every failure on the way."""
    port, folder = server
    user = getpass.getuser()
    info = await ssh.async_info()
    assert info["keys"] == info["hosts"] == []

    await ssh.async_create_key()
    with pytest.raises(ServiceValidationError):
        await ssh.async_create_key()
    [key] = (await ssh.async_info())["keys"]
    assert key["public"].startswith("ssh-ed25519 ") and not key["open"]

    async def check():
        return await ssh.async_test(HOST, port, user, key["name"], False)

    assert (await check())["reason"] == "unknown_host"

    scan = await ssh.async_scan(HOST, port)
    real = subprocess.run(
        ["ssh-keygen", "-lf", folder / "key.pub"], capture_output=True, text=True
    ).stdout
    assert scan["status"] == "new" and scan["keys"][0]["fingerprint"] in real
    await ssh.async_trust(HOST, port, scan["keys"], False)
    assert (await ssh.async_scan(HOST, port))["status"] == "known"
    assert ssh.known_hosts.stat().st_mode & 0o777 == 0o600

    assert (await check())["reason"] == "denied"
    (folder / "authorized").write_text(key["public"] + "\n")
    result = await check()
    assert result["ok"], result["detail"]

    # The command shown is the one that works
    done = subprocess.run([*result["command"].split(), "echo hi"], capture_output=True, text=True)
    assert done.stdout == "hi\n"

    (ssh.dir / "config").write_text(
        f"Host box\n  HostName {HOST}\n  Port {port}\n  User {user}\n  IdentityFile {ssh.dir}/id_ed25519\n"
    )
    assert (await ssh.async_test("box", 22, "", "", True))["ok"]

    (ssh.dir / "id_ed25519").chmod(0o644)
    assert (await ssh.async_info())["keys"][0]["open"]
    assert (await check())["reason"] == "open_key"


async def test_changed_key_is_never_replaced_silently(hass, ssh, server, tmp_path):
    port, _ = server
    kind, old = keygen(tmp_path / "old")
    ssh.dir.mkdir()
    ssh.known_hosts.write_text(
        f"# mine\n[{HOST}]:{port},[other]:{port} {kind} {old}\nkeep {kind} {old}"
    )
    scan = await ssh.async_scan(HOST, port)
    assert scan["status"] == "changed"
    before = ssh.known_hosts.read_text()
    with pytest.raises(ServiceValidationError):
        await ssh.async_trust(HOST, port, scan["keys"], False)
    assert ssh.known_hosts.read_text() == before

    await ssh.async_trust(HOST, port, scan["keys"], True)
    after = ssh.known_hosts.read_text().splitlines()
    assert after[0] == "# mine" and after[1].startswith("# replaced ") and old in after[1]
    assert f"keep {kind} {old}" in after and f"[other]:{port} {kind} {old}" in after
    assert (await ssh.async_scan(HOST, port))["status"] == "known"


async def test_keep_entries_from_home(hass, ssh, tmp_path):
    kind, key = keygen(tmp_path / "a")
    (ssh.home / "known_hosts").write_text(f"web,10.0.0.2 {kind} {key}\n[nas]:2222 {kind} {key}\n")
    # A hashed entry, as Debian writes them
    subprocess.run(
        ["ssh-keygen", "-q", "-H", "-f", ssh.home / "known_hosts"], check=True, capture_output=True
    )
    with (ssh.home / "known_hosts").open("a") as file:
        file.write(f"plain {kind} {key}\n")
    info = await ssh.async_info()
    assert info["hidden"] == 3 and [h["permanent"] for h in info["hosts"]] == [False]
    assert await ssh.async_keep() == info["temporary"]
    info = await ssh.async_info()
    assert info["temporary"] == 0 and info["hosts"][0]["permanent"]
    assert info["hosts"][0]["keys"][0]["fingerprint"] == fingerprint(key)
    assert ssh._known("nas", 2222) and ssh._known("10.0.0.2", 22) and not ssh._known("nas", 22)
    assert await ssh.async_keep() == 0


@pytest.mark.parametrize(
    ("host", "port", "user"),
    [
        ("-oProxyCommand=id", 22, "root"),
        ("a b", 22, "root"),
        ("a", 0, "root"),
        ("a", 22, "-l"),
        ("a;id", 22, "root"),
        ("", 22, "root"),
    ],
)
async def test_rejects_options_disguised_as_hosts(hass, ssh, host, port, user):
    ssh.dir.mkdir()
    keygen(ssh.dir / "k")
    with pytest.raises(ServiceValidationError):
        await ssh.async_test(host, port, user, "k", False)
    if user == "root":
        with pytest.raises(ServiceValidationError):
            await ssh.async_scan(host, port)


async def test_trust_rejects_malformed_keys(hass, ssh, tmp_path):
    kind, key = keygen(tmp_path / "a")
    for bad in (
        {"type": "ssh-rsa", "key": key},
        {"type": f"{kind}\nx", "key": key},
        {"type": kind, "key": key + "\nevil"},
        {},
    ):
        with pytest.raises(ServiceValidationError):
            await ssh.async_trust("web", 22, [bad], False)
    assert not ssh.known_hosts.exists()


def test_config_aliases():
    assert _aliases(
        "Host nas *.lan\n  HostName 10.0.0.2\n  user=admin\nHost *\n  User x\nMatch all\n  Port 5\n"
    ) == [{"name": "nas", "hostname": "10.0.0.2", "user": "admin", "port": ""}]


@pytest.mark.parametrize(
    ("output", "reason"),
    [
        ("Connection closed by 10.0.0.2 port 22", "closed"),
        ("kex_exchange_identification: read: Connection reset by peer", "closed"),
        ("ssh: connect to host x port 22: Connection refused", "refused"),
        ("ssh: Could not resolve hostname x: Name does not resolve", "resolve"),
        ("root@x: Permission denied (publickey).\nConnection closed by 10.0.0.2", "denied"),
        ("something new", "other"),
    ],
)
async def test_reasons(hass, ssh, output, reason):
    ssh.dir.mkdir()
    keygen(ssh.dir / "k")
    with patch("custom_components.shell_ui.ssh._run", return_value=(255, "", output)):
        assert (await ssh.async_test("x", 22, "root", "k", False))["reason"] == reason
