"""Test helpers for races and lost responses. Timing is controlled, never guessed."""
from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path
from typing import Any, Callable

import httpx

FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "workbooks"
DEFAULT_TIMEOUT = 30.0


def race(*callers: Callable[[], Any], timeout: float = DEFAULT_TIMEOUT) -> list[Any]:
    """Start all callers at the same barrier. Results keep caller order; exceptions are returned."""
    barrier = threading.Barrier(len(callers))
    results: list[Any] = [None] * len(callers)

    def run(index: int, caller: Callable[[], Any]) -> None:
        try:
            barrier.wait(timeout)
            results[index] = caller()
        except BaseException as error:  # the test decides what an exception means
            results[index] = error

    threads = [threading.Thread(target=run, args=(i, c), daemon=True) for i, c in enumerate(callers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout)
        if thread.is_alive():
            raise TimeoutError("race caller did not finish")
    return results


class Gate:
    """Holds one thread at a chosen point so a test can force a specific ordering."""

    def __init__(self, timeout: float = DEFAULT_TIMEOUT) -> None:
        self._arrived = threading.Event()
        self._released = threading.Event()
        self._timeout = timeout

    def pause(self) -> None:
        self._arrived.set()
        if not self._released.wait(self._timeout):
            raise TimeoutError("gate was never released")

    def wait_until_paused(self) -> None:
        if not self._arrived.wait(self._timeout):
            raise TimeoutError("thread never reached the gate")

    def release(self) -> None:
        self._released.set()


def wait_until(condition: Callable[[], bool], timeout: float = DEFAULT_TIMEOUT, interval: float = 0.01) -> None:
    """Poll a condition the test can observe, such as a waiting lock in pg_locks."""
    pause = threading.Event()
    waited = 0.0
    while waited < timeout:
        if condition():
            return
        pause.wait(interval)
        waited += interval
    raise TimeoutError("condition was never met")


class ResponseLost(httpx.TransportError):
    """The server finished the request, but the client never received the response."""


class _LossyTransport(httpx.BaseTransport):
    def __init__(self, client: httpx.Client, inner: httpx.BaseTransport) -> None:
        self._client = client
        self._inner = inner

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        self._client._transport = self._inner
        response = self._inner.handle_request(request)
        response.read()
        raise ResponseLost("response dropped after the server processed the request")


def drop_next_response(client: httpx.Client) -> None:
    client._transport = _LossyTransport(client, client._transport)


def fixture_workbook(name: str) -> Path:
    """Return a fixture path after checking its hash against manifest.json."""
    manifest = json.loads((FIXTURES / "manifest.json").read_text(encoding="utf-8"))
    entry = {item["file"]: item for item in manifest["files"]}[name]
    path = FIXTURES / name
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != entry["sha256"]:
        raise AssertionError(f"{name} does not match manifest.json")
    return path
