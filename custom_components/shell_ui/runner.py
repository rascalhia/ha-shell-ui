"""Execução dos scripts em processos separados."""

from __future__ import annotations

import asyncio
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

from .const import KILL_GRACE, MAX_OUTPUT

RUNNING = "running"
OK = "ok"
ERROR = "error"
TIMEOUT = "timeout"
STOPPED = "stopped"


class Output:
    """Guarda o final da saída, com limite de tamanho."""

    def __init__(self) -> None:
        self._data = bytearray()
        self.truncated = False

    def feed(self, chunk: bytes) -> None:
        self._data += chunk
        if len(self._data) > MAX_OUTPUT:
            del self._data[: len(self._data) - MAX_OUTPUT]
            self.truncated = True

    def text(self) -> str:
        return self._data.decode("utf-8", errors="replace")


@dataclass
class Run:
    """Uma execução de um script."""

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
    """Monta a linha de comando. `content` já vem renderizado se for template."""
    if interpreter == "command":
        return shlex.split(content)
    return [interpreter, "-c", content]


async def _read(stream: asyncio.StreamReader, output: Output) -> None:
    while chunk := await stream.read(65536):
        output.feed(chunk)


async def _exited(process: asyncio.subprocess.Process) -> None:
    """Espera só o processo principal terminar.

    process.wait() também espera a saída fechar, e um filho em segundo plano
    pode segurá-la aberta. Por isso o código de retorno é consultado.
    """
    waiter = asyncio.create_task(process.wait())
    try:
        while process.returncode is None:
            await asyncio.wait({waiter}, timeout=0.2)
    finally:
        waiter.cancel()


async def _terminate(process: asyncio.subprocess.Process) -> None:
    """Encerra o processo e os filhos dele, primeiro de forma educada."""
    # start_new_session faz o pid ser também o id do grupo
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
    """Executa e preenche `run`. Só levanta exceção se for cancelada."""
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
        # Um filho em segundo plano pode segurar a saída aberta: não espera por ele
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
