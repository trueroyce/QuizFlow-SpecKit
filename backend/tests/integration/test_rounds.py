"""Feature 008 (bonus BF-08 rounds, plus BF-09 cross-round isolation)."""
from __future__ import annotations

import csv
import io
import uuid

import pytest
from alembic import command
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

from tests.builders import answer_body, end, join, login_teacher, scenario, submit, submit_parts, workbook_bytes
from tests.conftest import alembic_config
from tests.harness import fixture_workbook

GROUP = "軟工期末專案_題組_範例.xlsx"


def base(s: dict) -> str:
    return f"/api/teacher/activities/{s['id']}"


def prepare(s: dict):
    return s["teacher"].post(f"{base(s)}/rounds")


def import_and_confirm(s: dict, data: bytes) -> dict:
    uploaded = s["teacher"].post(f"{base(s)}/workbooks", files={"file": ("round2.xlsx", data, "application/octet-stream")})
    assert uploaded.status_code == 201, uploaded.text
    confirmed = s["teacher"].post(f"{base(s)}/mapping/confirm", json={"expectedRevision": uploaded.json()["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    return confirmed.json()


def start_next(s: dict, mapping_version_id: str):
    return s["teacher"].post(f"{base(s)}/start", json={"mappingVersionId": mapping_version_id})


def second_round(s: dict, data: bytes | None = None) -> dict:
    """Round 1 ended by the caller; prepares, imports and starts round 2. Returns the round-2 state."""
    assert prepare(s).status_code == 201
    view = import_and_confirm(s, data or workbook_bytes(3))
    started = start_next(s, view["mappingVersionId"])
    assert started.status_code == 200, started.text
    r2 = {**s, "mappingVersionId": view["mappingVersionId"]}
    r2["questions"] = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    return r2


# ---- data model and migration ----


def test_migration_puts_existing_activities_in_round_one(pg_port, migrated_template):
    from tests.conftest import _admin, _url

    name = f"t_{uuid.uuid4().hex}"
    _admin(pg_port, f"CREATE DATABASE {name}")
    url = _url(pg_port, name)
    config = alembic_config(url)
    command.upgrade(config, "0008")
    engine = create_engine(url)
    try:
        with engine.begin() as db:
            db.execute(text("INSERT INTO activities (id, owner_id, activity_code) VALUES (gen_random_uuid(), gen_random_uuid(), 'OLD234')"))
        command.upgrade(config, "head")
        with engine.connect() as db:
            row = db.execute(
                text("SELECT a.current_round, r.number, r.mode FROM activities a JOIN rounds r ON r.activity_id = a.id WHERE a.activity_code = 'OLD234'")
            ).one()
        assert tuple(row) == (1, 1, "SPEED")
    finally:
        engine.dispose()


def test_submission_round_must_match_its_mapping_round(clients, session):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "甲").status_code == 201
    with pytest.raises(IntegrityError):
        session.execute(text("UPDATE submissions SET round_number = 2"))
        session.flush()
    session.rollback()


def test_new_activity_has_round_one(clients, session):
    s = scenario(clients, start=False)
    assert session.execute(text("SELECT count(*) FROM rounds WHERE activity_id = :id"), {"id": s["id"]}).scalar() == 1
    assert s["teacher"].get(f"{base(s)}/snapshot").json()["round"] == {
        "current": 1, "preparing": None, "rounds": [{"number": 1, "state": "WAITING", "mode": "SPEED", "sourceKind": "XLSX"}],
    }


# ---- prepare and start the next round ----


def test_cannot_prepare_before_the_round_ends(clients):
    s = scenario(clients, start=False)
    assert prepare(s).status_code == 409
    s["teacher"].post(f"{base(s)}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert prepare(s).status_code == 409


def test_only_one_round_can_be_prepared(clients):
    s = scenario(clients)
    end(s)
    assert prepare(s).status_code == 201
    assert prepare(s).status_code == 409


def test_students_keep_round_one_results_while_the_next_round_is_prepared(clients):
    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "第一輪答案")
    end(s)
    before_self = s["a1"].get(f"/api/activities/{s['id']}/self").json()
    before_results = s["a1"].get(f"/api/activities/{s['id']}/results").json()
    before_mapping = s["teacher"].get(f"{base(s)}/snapshot").json()["mappingVersionId"]

    assert prepare(s).status_code == 201
    view = import_and_confirm(s, workbook_bytes(3))
    assert view["mappingVersionId"] != s["mappingVersionId"]

    assert s["a1"].get(f"/api/activities/{s['id']}/self").json() == before_self
    assert s["a1"].get(f"/api/activities/{s['id']}/results").json() == before_results
    snapshot = s["teacher"].get(f"{base(s)}/snapshot").json()
    assert snapshot["state"] == "ENDED" and snapshot["mappingVersionId"] == before_mapping
    assert snapshot["round"]["preparing"] == 2
    # A new student cannot join an ended round, even while the next one is being prepared.
    late = clients("late")
    group = s["groups"][1]
    assert join(late, s["code"], group["id"], group["password"]).status_code in (401, 409)

    assert start_next(s, view["mappingVersionId"]).status_code == 200
    after = s["a1"].get(f"/api/activities/{s['id']}/self").json()
    assert after["state"] == "ACTIVE" and after["mappingVersionId"] == view["mappingVersionId"]
    assert after["round"] == 2 and len(after["questions"]) == 3
    assert after["ownSubmissions"] == []
    assert join(late, s["code"], group["id"], group["password"]).status_code == 201


def test_old_page_answers_never_count_in_the_new_round(clients, session):
    s = scenario(clients)
    old_question = s["questions"][1]
    replay = answer_body(s, s["questions"][0], "第一輪")
    assert s["a1"].post(f"/api/activities/{s['id']}/questions/{s['questions'][0]['id']}/submissions", json=replay).status_code == 201
    end(s)
    r2 = second_round(s)
    count_before = session.execute(text("SELECT count(*) FROM submissions")).scalar()
    seq_before = session.execute(text("SELECT event_seq FROM activities WHERE id = :id"), {"id": s["id"]}).scalar()

    stale = submit(s["b1"], s, old_question, "舊頁送出")  # round-1 page: old mapping version and question
    assert stale.status_code == 409
    resent = s["a1"].post(f"/api/activities/{s['id']}/questions/{s['questions'][0]['id']}/submissions", json=replay)
    assert resent.status_code == 200  # same request id: the original round-1 receipt, nothing new

    session.expire_all()
    assert session.execute(text("SELECT count(*) FROM submissions")).scalar() == count_before
    assert session.execute(text("SELECT event_seq FROM activities WHERE id = :id"), {"id": s["id"]}).scalar() == seq_before
    assert submit(s["b1"], r2, r2["questions"][0], "第二輪答案").status_code == 201
    rows = session.execute(text("SELECT round_number FROM submissions ORDER BY accepted_event_seq")).scalars().all()
    assert rows == [1, 2]


def test_round_one_mapping_is_untouched_by_round_two_drafts(clients):
    s = scenario(clients)
    end(s)
    round_one = s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 1})
    assert prepare(s).status_code == 201
    uploaded = s["teacher"].post(f"{base(s)}/workbooks", files={"file": ("r2.xlsx", workbook_bytes(2), "application/octet-stream")})
    assert uploaded.status_code == 201
    draft = s["teacher"].get(f"{base(s)}/mapping").json()
    assert draft["mappingVersionId"] != s["mappingVersionId"] and draft["status"] == "DRAFT"
    assert s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 1}).json() == round_one.json()


def test_next_round_inherits_the_mode(clients, session):
    s = scenario(clients)
    end(s)
    session.execute(text("UPDATE rounds SET mode = 'CORRECTNESS', published_at = now() WHERE activity_id = :id"), {"id": s["id"]})
    session.commit()
    assert prepare(s).status_code == 201
    modes = session.execute(text("SELECT number, mode FROM rounds WHERE activity_id = :id ORDER BY number"), {"id": s["id"]}).all()
    assert [tuple(m) for m in modes] == [(1, "CORRECTNESS"), (2, "CORRECTNESS")]


# ---- independent results and exports ----


def _export(s: dict, round_number: int, op: str) -> bytes:
    created = s["teacher"].post(f"{base(s)}/exports", json={"kind": "xlsx", "operationId": op, "round": round_number})
    assert created.status_code == 201, created.text
    data = s["teacher"].get(created.json()["downloadPath"]).content
    import openpyxl  # xlsx zips carry timestamps, so compare cell values, not bytes

    book = openpyxl.load_workbook(io.BytesIO(data))
    return repr([[c.value for c in row] for sheet in book.worksheets for row in sheet.iter_rows()]).encode()


def test_each_round_has_its_own_ranking_csv_and_export(clients):
    s = scenario(clients, workbook=fixture_workbook(GROUP).read_bytes())
    submit_parts(s["a1"], s, s["questions"][0], ["CPU", "作業系統"])
    end(s)
    first_export = _export(s, 1, "r1-before")

    r2 = second_round(s, workbook_bytes(3))
    submit(r2["b1"], r2, r2["questions"][0], "第二輪乙")
    submit(r2["a1"], r2, r2["questions"][0], "第二輪甲")
    end(r2)

    one = s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 1}).json()
    two = s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 2}).json()
    assert one["questions"][0]["winner"]["groupName"] == "第 1 組"
    assert [r["groupName"] for r in two["questions"][0]["submissions"]] == ["第 2 組", "第 1 組"]
    assert len(one["questions"]) == 4 and len(two["questions"]) == 3
    assert "total" not in str(two.keys()).lower()

    second_export = _export(s, 2, "r2")
    again = _export(s, 1, "r1-after")
    assert again == first_export
    assert second_export != first_export

    def csv_rows(round_number: int) -> list[list[str]]:
        body = s["teacher"].get(f"{base(s)}/results.csv", params={"round": round_number}).content.decode("utf-8-sig")
        return list(csv.reader(io.StringIO(body)))[1:]

    assert {row[6] for row in csv_rows(1)} == {"CPU", "作業系統"}
    assert {row[6] for row in csv_rows(2)} == {"第二輪乙", "第二輪甲"}
    # The current-round default still works without the parameter.
    assert s["teacher"].get(f"/api/activities/{s['id']}/results").json() == two


def test_rounds_that_do_not_exist_or_are_running_cannot_be_exported(clients):
    s = scenario(clients)
    end(s)
    r2 = second_round(s)
    for round_number, status in ((2, 409), (3, 404), (0, 404)):
        response = s["teacher"].post(f"{base(s)}/exports", json={"kind": "xlsx", "operationId": f"x{round_number}", "round": round_number})
        assert response.status_code == status, (round_number, response.text)
    assert s["teacher"].get(f"{base(s)}/results.csv", params={"round": 2}).status_code == 409
    assert r2["questions"]


# ---- 2026-11-17 handbook QF-B08 gaps (T169) ----


def test_same_question_numbers_in_two_rounds_never_mix(clients):
    """Round 1 and round 2 both have question 1; ranks and winners stay in their own round."""
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "第一輪甲").status_code == 201
    assert submit(s["b1"], s, s["questions"][0], "第一輪乙").status_code == 201
    end(s)
    r2 = second_round(s, workbook_bytes(3))
    assert r2["questions"][0]["displayNumber"] == s["questions"][0]["displayNumber"] == "1"
    assert submit(r2["b1"], r2, r2["questions"][0], "第二輪乙").status_code == 201
    assert submit(r2["a1"], r2, r2["questions"][0], "第二輪甲").status_code == 201
    end(r2)
    one = s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 1}).json()["questions"][0]
    two = s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 2}).json()["questions"][0]
    assert [(x["groupName"], x["rank"]) for x in one["submissions"]] == [("第 1 組", 1), ("第 2 組", 2)]
    assert [(x["groupName"], x["rank"]) for x in two["submissions"]] == [("第 2 組", 1), ("第 1 組", 2)]
    assert one["winner"]["groupName"] == "第 1 組" and two["winner"]["groupName"] == "第 2 組"


def test_reconnect_and_service_restart_keep_the_group_and_the_current_round(clients, clients_factory, settings):
    """A new connection (and a new app process over the same database) sees the same group and round."""
    from app.main import create_app

    s = scenario(clients)
    submit(s["a1"], s, s["questions"][0], "第一輪")
    end(s)
    round_one = s["teacher"].get(f"/api/activities/{s['id']}/results", params={"round": 1}).json()
    r2 = second_round(s)
    before = s["a1"].get(f"/api/activities/{s['id']}/self").json()

    restarted = clients_factory(create_app(settings))
    student, teacher = restarted("a1-again"), restarted("teacher-again")
    student.cookies.update(s["a1"].cookies)
    teacher.cookies.update(s["teacher"].cookies)
    after = student.get(f"/api/activities/{s['id']}/self").json()
    assert after["round"] == 2 and after["state"] == "ACTIVE"
    assert after["ownGroup"] == before["ownGroup"] and after["mappingVersionId"] == r2["mappingVersionId"]
    assert teacher.get(f"/api/activities/{s['id']}/results", params={"round": 1}).json() == round_one


def test_two_simultaneous_start_next_requests_switch_the_round_only_once(clients, session):
    from concurrent.futures import ThreadPoolExecutor

    s = scenario(clients)
    end(s)
    assert prepare(s).status_code == 201
    view = import_and_confirm(s, workbook_bytes(3))
    other = clients("teacher-second-tab")
    other.cookies.update(s["teacher"].cookies)
    body = {"mappingVersionId": view["mappingVersionId"]}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(c.post, f"{base(s)}/start", json=body) for c in (s["teacher"], other)]
        codes = sorted(f.result().status_code for f in futures)
    # Start is retry-safe: the second request sees ACTIVE and returns the same state (200), never a second switch.
    assert codes == [200, 200], codes
    session.expire_all()
    current = session.execute(
        text("SELECT current_round, state, frozen_mapping_version_id FROM activities WHERE id = :id"), {"id": s["id"]}
    ).one()
    assert (current[0], current[1], str(current[2])) == (2, "ACTIVE", view["mappingVersionId"])
    assert session.execute(text("SELECT count(*) FROM rounds WHERE activity_id = :id"), {"id": s["id"]}).scalar() == 2
    assert submit(s["b1"], {**s, "mappingVersionId": view["mappingVersionId"]}, s["b1"].get(f"/api/activities/{s['id']}/self").json()["questions"][0], "x").status_code == 201
