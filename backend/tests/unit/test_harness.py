"""T007: the test harness itself must work, or race tests would prove nothing."""
from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path

import httpx
import pytest
from fastapi import APIRouter, Response
from sqlalchemy import text

from tests.harness import FIXTURES, Gate, ResponseLost, drop_next_response, fixture_workbook, race, wait_until


def test_race_starts_all_callers_together_and_returns_results_in_order():
    arrived = []
    lock = threading.Lock()

    def worker(name):
        def run():
            with lock:
                arrived.append(name)
            return name
        return run

    assert race(worker("a"), worker("b"), worker("c")) == ["a", "b", "c"]
    assert sorted(arrived) == ["a", "b", "c"]


def test_race_returns_exceptions_instead_of_hiding_them():
    def boom():
        raise ValueError("expected")

    result = race(boom, lambda: 1)
    assert isinstance(result[0], ValueError)
    assert result[1] == 1


def test_gate_holds_a_thread_at_a_chosen_point_without_sleeping():
    gate = Gate()
    steps = []

    def worker():
        steps.append("before")
        gate.pause()
        steps.append("after")

    thread = threading.Thread(target=worker)
    thread.start()
    gate.wait_until_paused()
    assert steps == ["before"]
    gate.release()
    thread.join(10)
    assert steps == ["before", "after"]


def test_two_transactions_really_serialize_on_the_activity_row_lock(engine):
    with engine.begin() as setup:
        setup.execute(text("CREATE TABLE lock_probe (id int primary key, n int)"))
        setup.execute(text("INSERT INTO lock_probe VALUES (1, 0)"))

    first = engine.connect()
    transaction = first.begin()
    first.execute(text("SELECT n FROM lock_probe WHERE id = 1 FOR UPDATE"))
    done = threading.Event()

    def second():
        with engine.begin() as connection:
            connection.execute(text("SELECT n FROM lock_probe WHERE id = 1 FOR UPDATE"))
            connection.execute(text("UPDATE lock_probe SET n = 2 WHERE id = 1"))
        done.set()

    thread = threading.Thread(target=second)
    thread.start()

    def blocked_on_lock() -> bool:
        with engine.connect() as observer:
            return bool(observer.execute(text("SELECT count(*) FROM pg_locks WHERE NOT granted")).scalar())

    wait_until(blocked_on_lock)
    assert not done.is_set()
    first.execute(text("UPDATE lock_probe SET n = 1 WHERE id = 1"))
    transaction.commit()
    first.close()
    thread.join(10)
    assert done.is_set()
    with engine.connect() as connection:
        assert connection.execute(text("SELECT n FROM lock_probe WHERE id = 1")).scalar() == 2


def test_each_test_gets_its_own_database(db_url, engine):
    with engine.connect() as connection:
        name = connection.execute(text("SELECT current_database()")).scalar()
    assert name in db_url and name.startswith("t_")


def _probe_app(app):
    probe = APIRouter()
    calls = []

    @probe.post("/api/_set")
    def set_cookie(response: Response):
        calls.append("called")
        response.set_cookie("who", str(len(calls)))
        return {"count": len(calls)}

    @probe.get("/api/_who")
    def who(who: str | None = None):
        return {"seen": who}

    app.include_router(probe)
    return calls


def test_clients_have_isolated_cookies(app, clients):
    _probe_app(app)
    a1, a2 = clients("a1"), clients("a2")
    a1.post("/api/_set", content="{}")
    assert "who" in a1.cookies
    assert "who" not in a2.cookies


def test_lost_response_keeps_the_server_side_effect(app, clients):
    calls = _probe_app(app)
    client = clients("a1")
    drop_next_response(client)
    with pytest.raises(ResponseLost):
        client.post("/api/_set", content="{}")
    assert calls == ["called"]
    assert isinstance(ResponseLost("x"), httpx.TransportError)
    assert client.post("/api/_set", content="{}").json() == {"count": 2}


def test_fixture_workbook_verifies_hash_against_manifest():
    manifest = json.loads((FIXTURES / "manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["files"]) == 10
    for entry in manifest["files"]:
        path = fixture_workbook(entry["file"])
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]


def test_fixture_workbook_rejects_unknown_files():
    with pytest.raises(KeyError):
        fixture_workbook("not-in-manifest.xlsx")


def test_race_tests_never_guess_with_sleep():
    root = Path(__file__).resolve().parents[1]
    offenders = [
        str(path.relative_to(root))
        for path in root.rglob("*.py")
        if ".venv" not in path.parts and path.name != "test_harness.py" and "sleep(" in path.read_text(encoding="utf-8")
    ]
    assert offenders == []
