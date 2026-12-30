"""Run scripts in separate processes."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import datetime
import os
import shlex
import signal
import time
from typing import Any

from homeassistant.util import dt as dt_util
from homeassistant.util.ulid import ulid_now

from .const import CHECK_TIMEOUT, KILL_GRACE, MAX_OUTPUT, MIN_MASKED

RUNNING = "running"
OK = "ok"
ERROR = "error"
TIMEOUT = "timeout"
STOPPED = "stopped"


class Output:
    """Keep the tail of the output, up to a size limit."""

    def __init__(self) -> None:
        self._data = bytearray()
        self.truncated = False
        self.masks: list[str] = []

    def feed(self, chunk: bytes) -> None:
        self._data += chunk
        if len(self._data) > MAX_OUTPUT:
            del self._data[: len(self._data) - MAX_OUTPUT]
            self.truncated = True

    def text(self) -> str:
        text = self._data.decode("utf-8", errors="replace")
        for secret in self.masks:
            text = text.replace(secret, "***")
            if self.truncated:
                # The cut may have left only the end of a secret
                for start in range(1, len(secret) - MIN_MASKED + 1):
                    if text.startswith(secret[start:]):
                        text = "***" + text[len(secret) - start :]
                        break
        return text


@dataclass
class Run:
    """A single run of a script."""

    script_id: str
    source: str
    id: str = field(default_factory=ulid_now)
    status: str = RUNNING
    returncode: int | None = None
    started_at: datetime = field(default_factory=dt_util.utcnow)
    duration: float | None = None
    stdout: Output = field(default_factory=Output)
    stderr: Output = field(default_factory=Output)
    stop_event: asyncio.Event = field(default_factory=asyncio.Event)
    task: asyncio.Task | None = None
    _start: float = field(default_factory=time.monotonic)

    def mask(self, values: Iterable[str]) -> None:
        """Hide these values from everything that shows the output."""
        found = {v.strip() for v in values if len(v.strip()) >= MIN_MASKED}
        masks = sorted(found, key=len, reverse=True)
        self.stdout.masks = self.stderr.masks = masks

    def finish(self, status: str) -> None:
        self.status = status
        self.duration = round(time.monotonic() - self._start, 2)

    def summary(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "script_id": self.script_id,
            "source": self.source,
            "status": self.status,
            "returncode": self.returncode,
            "started_at": self.started_at.isoformat(),
            "duration": self.duration,
        }

    def detail(self) -> dict[str, Any]:
        return {
            **self.summary(),
            "stdout": self.stdout.text(),
            "stderr": self.stderr.text(),
            "truncated": self.stdout.truncated or self.stderr.truncated,
        }


def build_argv(interpreter: str, content: str) -> list[str]:
    """Build the command line. Templates in `content` are already rendered."""
    if interpreter == "command":
        return shlex.split(content)
    return [interpreter, "-c", content]


async def check(interpreter: str, content: str) -> str | None:
    """Check the syntax without running anything. Return the error, if any."""
    if interpreter == "python3":
        argv = ["python3", "-c", "import sys; compile(sys.stdin.read(), 'script', 'exec')"]
    else:
        argv = [interpreter, "-n"]
    try:
        process = await asyncio.create_subprocess_exec(
            *argv,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.PIPE,
        )
    except OSError:
        return None  # the interpreter is missing, so there is nothing to check with
    try:
        async with asyncio.timeout(CHECK_TIMEOUT):
            _, stderr = await process.communicate(content.encode())
    except TimeoutError:
        with suppress(ProcessLookupError):
            process.kill()
        return None
    if process.returncode == 0:
        return None
    lines = stderr.decode("utf-8", errors="replace").strip().splitlines()
    # The first lines of a Python traceback only show the checker itself
    start = next((i for i, x in enumerate(lines) if '"script"' in x), 0)
    return "\n".join(lines[start:])[:2000] or f"{interpreter} -n: {process.returncode}"


async def _read(stream: asyncio.StreamReader, output: Output) -> None:
    while chunk := await stream.read(65536):
        output.feed(chunk)


async def _exited(process: asyncio.subprocess.Process) -> None:
    """Wait only for the main process to exit.

    process.wait() also waits for the output to close, and a background child
    can hold it open. That is why the return code is polled.
    """
    waiter = asyncio.create_task(process.wait())
    try:
        while process.returncode is None:
            await asyncio.wait({waiter}, timeout=0.2)
    finally:
        waiter.cancel()


async def _terminate(process: asyncio.subprocess.Process) -> None:
    """Stop the process and its children, gracefully at first."""
    # start_new_session makes the pid the process group id too
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGTERM)
    with suppress(TimeoutError):
        async with asyncio.timeout(KILL_GRACE):
            await _exited(process)
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(process.pid, signal.SIGKILL)
    await _exited(process)


async def execute(
    run: Run, argv: list[str], env: dict[str, str], cwd: str, timeout: int
) -> None:
    """Execute and fill in `run`. Only raises if cancelled."""
    try:
        process = await asyncio.create_subprocess_exec(
            *argv,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env={**os.environ, **env},
            cwd=cwd,
            start_new_session=True,
        )
    except (OSError, ValueError) as err:
        run.stderr.feed(str(err).encode())
        run.returncode = 127 if isinstance(err, FileNotFoundError) else 126
        run.finish(ERROR)
        return

    readers = [
        asyncio.create_task(_read(process.stdout, run.stdout)),
        asyncio.create_task(_read(process.stderr, run.stderr)),
    ]
    waiter = asyncio.create_task(_exited(process))
    stopper = asyncio.create_task(run.stop_event.wait())
    status = None
    try:
        await asyncio.wait(
            {waiter, stopper},
            timeout=timeout or None,
            return_when=asyncio.FIRST_COMPLETED,
        )
        if not waiter.done():
            status = STOPPED if stopper.done() else TIMEOUT
            await _terminate(process)
        # A background child may hold the output open: do not wait for it
        await asyncio.wait(readers, timeout=1)
    except asyncio.CancelledError:
        with suppress(ProcessLookupError, PermissionError):
            os.killpg(process.pid, signal.SIGKILL)
        run.finish(STOPPED)
        raise
    finally:
        for task in (*readers, waiter, stopper):
            task.cancel()
        with suppress(Exception):
            process._transport.close()  # noqa: SLF001

    run.returncode = process.returncode
    run.finish(status or (OK if process.returncode == 0 else ERROR))
