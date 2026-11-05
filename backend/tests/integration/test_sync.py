"""T039 and T045: QF-M04 synchronisation, QF-M05 teacher control, QF-M06 student privacy, permissions."""
from __future__ import annotations

import json
import uuid

import pytest
from sqlalchemy import select, text

from app.models import Activity, MappingVersion
from tests.builders import end, join, login_teacher, new_activity, scenario, submit, table_count

qf = pytest.mark.qf


def self_view(client, s):
    response = client.get(f"/api/activities/{s['id']}/self")
    assert response.status_code == 200
    return response.json()


def teacher_view(s):
    response = s["teacher"].get(f"/api/teacher/activities/{s['id']}/snapshot")
    assert response.status_code == 200
    return response.json()


# QF-M04-01 ---------------------------------------------------------------

@qf("QF-M04-01")
def test_teacher_and_students_see_the_same_phase_through_all_three(clients):
    s = scenario(clients, start=False)
    assert teacher_view(s)["state"] == self_view(s["a1"], s)["state"] == self_view(s["b1"], s)["state"] == "WAITING"
    response = s["teacher"].post(f"/api/teacher/activities/{s['id']}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert response.status_code == 200
    assert teacher_view(s)["state"] == self_view(s["a1"], s)["state"] == "ACTIVE"
    assert end(s).status_code == 200
    assert teacher_view(s)["state"] == self_view(s["a1"], s)["state"] == self_view(s["b1"], s)["state"] == "ENDED"


@qf("QF-M04-01")
def test_phase_only_moves_forward(clients, session):
    s = scenario(clients, start=False)
    denied = s["teacher"].post(f"/api/teacher/activities/{s['id']}/end", json={"confirmed": True})
    assert denied.status_code == 409 and denied.json()["error"]["code"] == "NOT_STARTED"
    s["teacher"].post(f"/api/teacher/activities/{s['id']}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert end(s).status_code == 200
    restart = s["teacher"].post(f"/api/teacher/activities/{s['id']}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert restart.status_code == 409
    session.expire_all()
    assert session.execute(select(Activity.state)).scalar() == "ENDED"


def test_repeating_end_adds_no_event(clients, session):
    s = scenario(clients)
    assert end(s).status_code == 200
    session.expire_all()
    first = session.execute(select(Activity.event_seq)).scalar()
    assert end(s).status_code == 200
    session.expire_all()
    assert session.execute(select(Activity.event_seq)).scalar() == first


# QF-M04-02 ---------------------------------------------------------------

@qf("QF-M04-02")
def test_teammate_sees_the_submission_and_other_group_sees_nothing(clients):
    s = scenario(clients)
    question = s["questions"][0]
    before = self_view(s["b1"], s)
    submit(s["a1"], s, question, "A 組答案")
    teammate = self_view(s["a2"], s)
    assert teammate["ownSubmissions"][0]["questionId"] == question["id"]
    assert teammate["ownSubmissions"][0]["answers"][0]["text"] == "A 組答案"
    after = self_view(s["b1"], s)
    assert after == before
    assert "A 組答案" not in json.dumps(after, ensure_ascii=False)


# QF-M04-05 ---------------------------------------------------------------

@qf("QF-M04-05")
def test_stale_active_page_cannot_submit_after_end(clients, session):
    s = scenario(clients)
    end(s)
    response = submit(s["a1"], s, s["questions"][0], "舊頁面送出")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "ACTIVITY_ENDED"
    assert table_count(session, "submissions") == 0


# QF-M05-01, 02, 03, 04, 05 ------------------------------------------------

@qf("QF-M05-01")
def test_teacher_flow_sets_up_groups_join_info_mapping_and_confirmation(clients):
    s = scenario(clients, start=False)
    info = s["teacher"].get(f"/api/teacher/activities/{s['id']}/join-info").json()
    assert info["activityCode"] == s["code"] and len(info["groups"]) == 2
    mapping = s["teacher"].get(f"/api/teacher/activities/{s['id']}/mapping").json()
    assert mapping["status"] == "CONFIRMED"
    view = teacher_view(s)
    assert view["state"] == "WAITING"
    assert view["mappingVersionId"] == mapping["mappingVersionId"]


@qf("QF-M05-02")
def test_start_is_refused_without_valid_questions_and_complete_mapping(clients, session):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    response = teacher.post(f"/api/teacher/activities/{activity['id']}/start", json={"mappingVersionId": str(uuid.uuid4())})
    assert response.status_code == 422
    session.expire_all()
    assert session.execute(select(Activity.state)).scalar() == "WAITING"


@qf("QF-M05-02")
def test_start_moves_to_active_and_freezes_the_mapping(clients, session):
    s = scenario(clients, start=False)
    response = s["teacher"].post(f"/api/teacher/activities/{s['id']}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert response.status_code == 200 and response.json()["state"] == "ACTIVE"
    session.expire_all()
    assert session.execute(select(MappingVersion.status)).scalar() == "FROZEN"


@qf("QF-M05-03")
def test_teacher_sees_every_answer_count_and_rank(clients):
    s = scenario(clients)
    q1, q2 = s["questions"][:2]
    submit(s["a1"], s, q1, "A 答案")
    submit(s["b1"], s, q1, "B 答案")
    view = teacher_view(s)
    by_id = {q["id"]: q for q in view["questions"]}
    assert by_id[q1["id"]]["submitCount"] == 2
    assert by_id[q2["id"]]["submitCount"] == 0
    assert [x["answers"][0]["text"] for x in by_id[q1["id"]]["submissions"]] == ["A 答案", "B 答案"]
    assert [x["groupName"] for x in by_id[q1["id"]]["submissions"]] == ["第 1 組", "第 2 組"]
    assert [x["rank"] for x in by_id[q1["id"]]["submissions"]] == [1, 2]
    assert view["groups"][0]["memberCount"] == 2


def test_end_requires_explicit_confirmation(clients, session):
    s = scenario(clients)
    response = s["teacher"].post(f"/api/teacher/activities/{s['id']}/end", json={"confirmed": False})
    assert response.status_code == 400
    session.expire_all()
    assert session.execute(select(Activity.state)).scalar() == "ACTIVE"


def teacher_calls(s):
    base = f"/api/teacher/activities/{s['id']}"
    return [
        ("GET", f"{base}/join-info", None),
        ("GET", f"{base}/mapping", None),
        ("PATCH", f"{base}/mapping", {"expectedRevision": 1}),
        ("POST", f"{base}/mapping/confirm", {"expectedRevision": 1}),
        ("POST", f"{base}/start", {"mappingVersionId": s["mappingVersionId"]}),
        ("GET", f"{base}/snapshot", None),
        ("POST", f"{base}/end", {"confirmed": True}),
        ("POST", f"{base}/exports", {"kind": "xlsx", "operationId": "op"}),
    ]


@qf("QF-M01-04")
@qf("QF-M05-05")
@qf("SK-AUTH01")
def test_every_teacher_endpoint_rejects_anonymous_member_and_other_teacher(clients, session):
    s = scenario(clients)
    state = lambda: (session.expire_all(), session.execute(select(Activity.state, Activity.event_seq)).one())[1]
    before = state()
    for method, path, body in teacher_calls(s):
        for client in (clients("anonymous"), s["a1"]):
            response = client.request(method, path, json=body) if body else client.request(method, path)
            assert response.status_code == 401, path
    session.execute(text("UPDATE activities SET owner_id = :other"), {"other": uuid.uuid4()})
    session.commit()
    for method, path, body in teacher_calls(s):
        response = s["teacher"].request(method, path, json=body) if body else s["teacher"].request(method, path)
        assert response.status_code == 404, path
    assert state() == before


@qf("QF-M05-05")
def test_owner_keeps_working_after_rejected_calls(clients):
    s = scenario(clients)
    clients("anonymous").post(f"/api/teacher/activities/{s['id']}/end", json={"confirmed": True})
    assert teacher_view(s)["state"] == "ACTIVE"
    assert end(s).status_code == 200


def test_state_changes_need_origin_and_csrf(clients, session):
    s = scenario(clients)
    client = s["teacher"]
    response = client.post(
        f"/api/teacher/activities/{s['id']}/end", json={"confirmed": True}, headers={"Origin": "https://evil.example"}
    )
    assert response.status_code == 403
    session.expire_all()
    assert session.execute(select(Activity.state)).scalar() == "ACTIVE"


# QF-M06-01, 02, 04 --------------------------------------------------------

@qf("QF-M06-01")
def test_two_members_of_one_group_share_the_first_submission_limit(clients):
    s = scenario(clients)
    question = s["questions"][0]
    assert self_view(s["a1"], s)["ownGroup"] == self_view(s["a2"], s)["ownGroup"]
    assert submit(s["a2"], s, question, "A2 先答").status_code == 201
    assert submit(s["a1"], s, question, "A1 後答").status_code == 409
    assert submit(s["a1"], s, s["questions"][1], "A1 答另一題").status_code == 201


@qf("QF-M06-02")
def test_active_snapshot_lists_all_question_numbers_and_own_status(clients):
    s = scenario(clients)
    view = self_view(s["a1"], s)
    assert [q["displayNumber"] for q in view["questions"]] == ["1", "2", "3", "4", "5", "6"]
    assert all("questionText" not in q and "sheetName" not in q for q in view["questions"])
    assert view["ownSubmissions"] == []
    submit(s["a2"], s, s["questions"][0], "答案")
    assert [x["status"] for x in self_view(s["a1"], s)["ownSubmissions"]] == ["accepted"]


@qf("QF-M06-04")
def test_waiting_snapshot_returns_no_questions_or_mapping(clients):
    s = scenario(clients, start=False)
    response = s["a1"].get(f"/api/activities/{s['id']}/self")
    view = response.json()
    assert set(view) == {"state", "ownGroup"}
    assert view["state"] == "WAITING"
    assert "電腦" not in response.text


@qf("QF-M06-04")
@qf("SK-PRIV01")
def test_active_snapshot_leaks_nothing_about_other_groups(clients):
    s = scenario(clients)
    a_before = self_view(s["a1"], s)
    response = s["a1"].get(f"/api/activities/{s['id']}/self")
    etag_before = response.headers.get("etag")
    for question in s["questions"][:3]:
        assert submit(s["b1"], s, question, "B 組機密答案").status_code == 201
    response = s["a1"].get(f"/api/activities/{s['id']}/self")
    assert response.json() == a_before
    assert response.headers.get("etag") == etag_before
    assert "B 組機密答案" not in response.text
    for word in ("rank", "event_seq", "eventSeq", "acceptedEventSeq", "submitCount", "memberCount", "updatedAt"):
        assert word not in response.text
    assert response.headers["Cache-Control"] == "no-store"


@qf("QF-M06-04")
def test_own_rank_is_hidden_during_the_activity(clients):
    s = scenario(clients)
    question = s["questions"][0]
    submit(s["a1"], s, question, "答案")
    response = s["a1"].get(f"/api/activities/{s['id']}/self")
    assert "rank" not in response.text and "winner" not in response.text


@qf("QF-S09")
def test_isolated_sessions_still_go_through_real_permission_checks(clients):
    s = scenario(clients)
    assert s["a1"].cookies["qf_member"] != s["b1"].cookies["qf_member"]
    assert "qf_teacher" not in s["a1"].cookies and "qf_member" not in s["teacher"].cookies
    assert s["a1"].get(f"/api/teacher/activities/{s['id']}/snapshot").status_code == 401
    assert s["teacher"].get(f"/api/activities/{s['id']}/self").status_code == 401


def test_student_join_is_rejected_after_end_with_clear_code(clients):
    s = scenario(clients)
    end(s)
    group = s["groups"][0]
    response = join(clients("late"), s["code"], group["id"], group["password"])
    assert response.status_code == 409
