"""T011: QF-M01-01..08 and shared limits for activities, groups and joining."""
from __future__ import annotations

import logging
import threading
import uuid
from datetime import timedelta

import pytest
from sqlalchemy import select, text

from app.models import Activity, Group, MemberSession
from tests.builders import force_state, join, login_teacher, new_activity
from tests.conftest import TEACHER_PASSWORD
from tests.harness import Gate

qf = pytest.mark.qf


# QF-M01-01 ---------------------------------------------------------------

@qf("QF-M01-01")
def test_teacher_creates_exactly_n_groups_with_separate_passwords(clients):
    teacher = login_teacher(clients)
    response = teacher.post("/api/teacher/activities", json={"groupCount": 2})
    assert response.status_code == 201
    created = response.json()
    assert len(created["groups"]) == 2

    info = teacher.get(f"/api/teacher/activities/{created['id']}/join-info").json()
    assert info["activityCode"] == created["activityCode"]
    assert len(info["groups"]) == 2
    passwords = [g["password"] for g in info["groups"]]
    assert len(set(passwords)) == 2
    assert [g["name"] for g in info["groups"]] == ["第 1 組", "第 2 組"]


@qf("QF-M01-01")
@pytest.mark.parametrize("count", [2, 20])
def test_group_count_boundaries_accepted(clients, count):
    teacher = login_teacher(clients)
    assert teacher.post("/api/teacher/activities", json={"groupCount": count}).status_code == 201


@qf("QF-M01-01")
@pytest.mark.parametrize("count", [1, 21, 0, -1, 1.5, "2", None, True])
def test_group_count_boundaries_rejected(clients, session, count):
    teacher = login_teacher(clients)
    response = teacher.post("/api/teacher/activities", json={"groupCount": count})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_REQUEST"
    assert session.execute(select(Activity)).first() is None


@qf("QF-M01-01")
def test_codes_and_passwords_use_the_agreed_format(clients):
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 20)
    allowed = set("23456789ABCDEFGHJKMNPQRSTUVWXYZ")
    assert len(activity["code"]) == 6 and set(activity["code"]) <= allowed
    for group in activity["groups"]:
        assert len(group["password"]) == 12 and set(group["password"]) <= allowed


@qf("QF-M01-01")
def test_password_is_not_stored_in_plain_text(clients, session):
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    rows = session.execute(select(Group)).scalars().all()
    for row, group in zip(sorted(rows, key=lambda r: r.display_name), activity["groups"]):
        assert row.password_verifier.startswith("$argon2id$")
        assert group["password"] not in row.password_verifier
        assert group["password"].encode() not in row.password_display_ciphertext


# QF-M01-02 ---------------------------------------------------------------

@qf("QF-M01-02")
def test_only_the_correct_password_joins_the_group(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    wrong = activity["groups"][1]["password"]
    assert join(clients("a1"), activity["code"], group["id"], wrong).status_code == 401
    assert "qf_member" not in clients("a1").cookies
    response = join(clients("a1"), activity["code"], group["id"], group["password"])
    assert response.status_code == 201
    assert response.json()["groupId"] == group["id"]
    assert "qf_member" in clients("a1").cookies


@qf("QF-M01-02")
def test_password_from_another_activity_is_rejected(clients):
    teacher = login_teacher(clients)
    first, second = new_activity(teacher, 2), new_activity(teacher, 2)
    response = join(clients("a1"), first["code"], first["groups"][0]["id"], second["groups"][0]["password"])
    assert response.status_code == 401


@qf("QF-M01-02")
def test_group_from_another_activity_is_rejected(clients):
    teacher = login_teacher(clients)
    first, second = new_activity(teacher, 2), new_activity(teacher, 2)
    response = join(clients("a1"), first["code"], second["groups"][0]["id"], second["groups"][0]["password"])
    assert response.status_code == 401


@qf("QF-M01-02")
def test_input_is_normalized_to_upper_case_without_outer_spaces(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    response = join(clients("a1"), f" {activity['code'].lower()} ", group["id"], f"  {group['password'].lower()}\n")
    assert response.status_code == 201


@qf("QF-M01-02")
def test_join_options_list_groups_only(clients):
    activity = new_activity(login_teacher(clients), 2)
    response = clients("a1").get("/api/join-options", params={"activityCode": activity["code"]})
    assert response.status_code == 200
    body = response.json()
    assert body["state"] == "WAITING"
    assert [g["name"] for g in body["groups"]] == ["第 1 組", "第 2 組"]
    assert set(body["groups"][0]) == {"id", "name"}
    assert "password" not in response.text


# QF-M01-03 ---------------------------------------------------------------

@qf("QF-M01-03")
def test_two_sessions_in_one_group_stay_separate_identities(clients, session):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    assert join(clients("a1"), activity["code"], group["id"], group["password"]).status_code == 201
    assert join(clients("a2"), activity["code"], group["id"], group["password"]).status_code == 201
    assert clients("a1").cookies["qf_member"] != clients("a2").cookies["qf_member"]
    assert len(session.execute(select(MemberSession)).all()) == 2
    for name in ("a1", "a2"):
        assert clients(name).get("/api/member/session").json()["groupId"] == group["id"]


@qf("QF-M01-03")
def test_body_cannot_add_unknown_fields_to_join(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    response = clients("a1").post(
        "/api/member/session",
        json={"activityCode": activity["code"], "groupId": group["id"], "groupPassword": group["password"], "role": "teacher"},
    )
    assert response.status_code == 422


@qf("QF-M01-03")
def test_group_cannot_be_changed_with_an_existing_session(clients):
    activity = new_activity(login_teacher(clients), 2)
    mine, other = activity["groups"]
    join(clients("a1"), activity["code"], mine["id"], mine["password"])
    response = clients("a1").post(
        "/api/member/session",
        json={"activityCode": activity["code"], "groupId": other["id"], "groupPassword": mine["password"]},
    )
    assert response.status_code == 401
    assert clients("a1").get("/api/member/session").json()["groupId"] == mine["id"]


@qf("QF-M01-03")
def test_member_cannot_read_another_activity(clients):
    teacher = login_teacher(clients)
    first, second = new_activity(teacher, 2), new_activity(teacher, 2)
    group = first["groups"][0]
    join(clients("a1"), first["code"], group["id"], group["password"])
    assert clients("a1").get(f"/api/activities/{second['id']}/self").status_code == 404


# QF-M01-04 ---------------------------------------------------------------

@qf("QF-M01-04")
def test_group_password_cannot_open_a_teacher_session(clients):
    activity = new_activity(login_teacher(clients), 2)
    response = clients("a1").post("/api/teacher/session", json={"password": activity["groups"][0]["password"]})
    assert response.status_code == 401
    assert "qf_teacher" not in clients("a1").cookies


@qf("QF-M01-04")
def test_member_and_anonymous_cannot_use_teacher_endpoints(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    join(clients("a1"), activity["code"], group["id"], group["password"])
    for client in (clients("a1"), clients("anonymous")):
        assert client.get(f"/api/teacher/activities/{activity['id']}/join-info").status_code == 401
        assert client.post("/api/teacher/activities", json={"groupCount": 2}).status_code == 401
        assert client.get("/api/teacher/activities").status_code == 401


@qf("QF-M01-04")
def test_teacher_cannot_read_an_activity_owned_by_someone_else(clients, session):
    teacher = login_teacher(clients)
    activity = new_activity(teacher, 2)
    session.execute(text("UPDATE activities SET owner_id = :other"), {"other": uuid.uuid4()})
    session.commit()
    assert teacher.get(f"/api/teacher/activities/{activity['id']}/join-info").status_code == 404
    assert teacher.get("/api/teacher/activities").json()["activities"] == []


@qf("QF-M01-04")
def test_wrong_teacher_password_gets_no_session(clients):
    client = clients("t")
    assert client.post("/api/teacher/session", json={"password": "wrong"}).status_code == 401
    assert "qf_teacher" not in client.cookies
    assert client.post("/api/teacher/session", json={"password": TEACHER_PASSWORD}).status_code == 200
    assert client.delete("/api/teacher/session").status_code == 204
    assert client.get("/api/teacher/activities").status_code == 401


# QF-M01-05 ---------------------------------------------------------------

@qf("QF-M01-05")
def test_cookies_are_http_only_and_strict(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    response = join(clients("a1"), activity["code"], group["id"], group["password"])
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie


@qf("QF-M01-05")
def test_passwords_never_reach_logs_or_member_responses(clients, caplog):
    caplog.set_level(logging.DEBUG)
    activity = new_activity(login_teacher(clients), 2)
    mine, other = activity["groups"]
    response = join(clients("a1"), activity["code"], mine["id"], mine["password"])
    self_view = clients("a1").get(f"/api/activities/{activity['id']}/self")
    for secret in (mine["password"], other["password"], TEACHER_PASSWORD):
        assert secret not in response.text
        assert secret not in self_view.text
        assert secret not in caplog.text


def fail_join(client, code, group_id):
    return join(client, code, group_id, "WRONGPASSWRD")


@qf("QF-M01-05")
def test_ninth_and_tenth_failures_are_invalid_then_blocked(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    client = clients("a1")
    for _ in range(10):
        response = fail_join(client, activity["code"], group["id"])
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "JOIN_INVALID"
    blocked = fail_join(client, activity["code"], group["id"])
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"
    assert int(blocked.headers["Retry-After"]) == 60
    assert join(client, activity["code"], group["id"], group["password"]).status_code == 429


@qf("QF-M01-05")
def test_block_lasts_sixty_seconds_and_rejections_do_not_extend_it(app, clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    client = clients("a1")
    start = app.state.clock()
    app.state.clock = lambda: start
    for _ in range(10):
        fail_join(client, activity["code"], group["id"])
    app.state.clock = lambda: start + timedelta(seconds=59)
    assert fail_join(client, activity["code"], group["id"]).status_code == 429
    app.state.clock = lambda: start + timedelta(seconds=60)
    assert join(client, activity["code"], group["id"], group["password"]).status_code == 201


@qf("QF-M01-05")
def test_block_is_per_group_and_success_does_not_count(clients):
    activity = new_activity(login_teacher(clients), 2)
    first, second = activity["groups"]
    client = clients("a1")
    for _ in range(9):
        fail_join(client, activity["code"], first["id"])
    assert join(client, activity["code"], first["id"], first["password"]).status_code == 201
    assert fail_join(client, activity["code"], first["id"]).status_code == 401
    assert fail_join(client, activity["code"], first["id"]).status_code == 429
    assert join(clients("a2"), activity["code"], second["id"], second["password"]).status_code == 201


@qf("QF-M01-05")
def test_unknown_activity_and_group_use_the_same_error_and_counting(clients):
    client = clients("a1")
    activity = new_activity(login_teacher(clients), 2)
    unknown = join(client, "ZZZZZZ", str(uuid.uuid4()), "WRONGPASSWRD")
    wrong = fail_join(client, activity["code"], activity["groups"][0]["id"])
    assert unknown.status_code == wrong.status_code == 401
    assert unknown.json()["error"]["message"] == wrong.json()["error"]["message"]
    key = str(uuid.uuid4())
    for _ in range(10):
        join(client, "ZZZZZZ", key, "WRONGPASSWRD")
    assert join(client, "ZZZZZZ", key, "WRONGPASSWRD").status_code == 429


@qf("QF-M01-05")
def test_teacher_login_and_join_options_are_rate_limited(clients):
    client = clients("t")
    for _ in range(10):
        assert client.post("/api/teacher/session", json={"password": "wrong"}).status_code == 401
    assert client.post("/api/teacher/session", json={"password": "wrong"}).status_code == 429
    for _ in range(60):
        client.get("/api/join-options", params={"activityCode": "ZZZZZZ"})
    assert client.get("/api/join-options", params={"activityCode": "ZZZZZZ"}).status_code == 429


# QF-M01-06 ---------------------------------------------------------------

@qf("QF-M01-06")
def test_refresh_keeps_the_same_group(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    client = clients("a1")
    join(client, activity["code"], group["id"], group["password"])
    first = client.get("/api/member/session").json()
    second = client.get("/api/member/session").json()
    assert first == second
    assert first["activityId"] == activity["id"] and first["groupName"] == "第 1 組"


@qf("QF-M01-06")
def test_session_expires_after_idle_limit_then_can_verify_again(app, clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    client = clients("a1")
    start = app.state.clock()
    app.state.clock = lambda: start
    join(client, activity["code"], group["id"], group["password"])

    app.state.clock = lambda: start + timedelta(hours=7, minutes=59)
    assert client.get("/api/member/session").status_code == 200

    later = start + timedelta(hours=7, minutes=59) + timedelta(hours=8, seconds=1)
    app.state.clock = lambda: later
    expired = client.get("/api/member/session")
    assert expired.status_code == 401
    assert expired.json()["error"]["code"] == "SESSION_EXPIRED"
    assert join(client, activity["code"], group["id"], group["password"]).status_code == 201
    assert client.get("/api/member/session").json()["groupId"] == group["id"]


@qf("QF-M01-06")
def test_session_expires_after_absolute_limit_even_when_active(app, clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    client = clients("a1")
    start = app.state.clock()
    app.state.clock = lambda: start
    join(client, activity["code"], group["id"], group["password"])
    for hours in (7, 14, 21):
        app.state.clock = lambda h=hours: start + timedelta(hours=h)
        assert client.get("/api/member/session").status_code == 200
    app.state.clock = lambda: start + timedelta(hours=24, seconds=1)
    assert client.get("/api/member/session").status_code == 401


@qf("QF-M01-06")
def test_logout_revokes_only_this_session(clients):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    join(clients("a1"), activity["code"], group["id"], group["password"])
    join(clients("a2"), activity["code"], group["id"], group["password"])
    assert clients("a1").delete("/api/member/session").status_code == 204
    assert clients("a1").get("/api/member/session").status_code == 401
    assert clients("a2").get("/api/member/session").status_code == 200


# QF-M01-07 ---------------------------------------------------------------

@qf("QF-M01-07")
def test_new_member_can_join_while_active(clients, session):
    activity = new_activity(login_teacher(clients), 2)
    force_state(session, activity["id"], "ACTIVE")
    group = activity["groups"][0]
    assert join(clients("a1"), activity["code"], group["id"], group["password"]).status_code == 201


@qf("QF-M01-07")
@qf("QF-S04")
def test_new_identity_is_rejected_after_end_but_existing_member_stays(clients, session):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]
    join(clients("a1"), activity["code"], group["id"], group["password"])
    force_state(session, activity["id"], "ENDED")
    denied = join(clients("late"), activity["code"], group["id"], group["password"])
    assert denied.status_code == 409
    assert denied.json()["error"]["code"] == "ACTIVITY_ENDED"
    assert "qf_member" not in clients("late").cookies
    assert clients("a1").get("/api/member/session").status_code == 200


@qf("QF-M01-07")
@qf("QF-S04")
def test_end_committing_during_password_check_blocks_the_join(app, clients, session, engine):
    activity = new_activity(login_teacher(clients), 2)
    force_state(session, activity["id"], "ACTIVE")
    session.commit()
    group = activity["groups"][0]
    gate = Gate()
    app.state.hooks["after_password_verified"] = gate.pause
    results = {}

    def joiner():
        results["join"] = join(clients("a1"), activity["code"], group["id"], group["password"])

    thread = threading.Thread(target=joiner)
    thread.start()
    gate.wait_until_paused()
    force_state(session, activity["id"], "ENDED")
    session.commit()
    gate.release()
    thread.join(30)

    assert results["join"].status_code == 409
    assert results["join"].json()["error"]["code"] == "ACTIVITY_ENDED"
    assert "qf_member" not in clients("a1").cookies
    session.expire_all()
    assert session.execute(select(MemberSession)).first() is None


@qf("QF-M01-07")
@qf("QF-S04")
def test_join_committing_before_end_keeps_the_member(app, clients, session):
    activity = new_activity(login_teacher(clients), 2)
    force_state(session, activity["id"], "ACTIVE")
    session.commit()
    group = activity["groups"][0]
    assert join(clients("a1"), activity["code"], group["id"], group["password"]).status_code == 201
    force_state(session, activity["id"], "ENDED")
    session.commit()
    assert clients("a1").get("/api/member/session").status_code == 200


# QF-M01-08 ---------------------------------------------------------------

@qf("QF-M01-08")
def test_invalid_code_and_wrong_password_have_the_same_clear_message(clients):
    activity = new_activity(login_teacher(clients), 2)
    unknown = join(clients("a1"), "ZZZZZZ", activity["groups"][0]["id"], "WRONGPASSWRD").json()["error"]
    wrong = join(clients("a2"), activity["code"], activity["groups"][0]["id"], "WRONGPASSWRD").json()["error"]
    assert unknown["message"] == wrong["message"] == "活動或組別資訊不正確。"
    assert unknown["retryable"] is False


@qf("QF-M01-08")
def test_unknown_activity_in_join_options_is_clear(clients):
    response = clients("a1").get("/api/join-options", params={"activityCode": "ZZZZZZ"})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "JOIN_INVALID"


@qf("QF-M01-08")
def test_service_failure_is_reported_and_creates_no_identity(app, clients, session):
    activity = new_activity(login_teacher(clients), 2)
    group = activity["groups"][0]

    def broken():
        raise RuntimeError("password=secret connection lost")

    app.state.hooks["after_password_verified"] = broken
    response = join(clients("a1"), activity["code"], group["id"], group["password"])
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "TEMPORARILY_UNAVAILABLE"
    assert "secret" not in response.text
    assert "qf_member" not in clients("a1").cookies
    session.expire_all()
    assert session.execute(select(MemberSession)).first() is None
