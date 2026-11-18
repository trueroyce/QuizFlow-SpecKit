"""Feature 005 (bonus BF-03 join link / QR, BF-04 projector view)."""
from __future__ import annotations

import dataclasses
import json

import pytest

from app.main import create_app
from app.services import netinfo
from tests.builders import end, join, login_teacher, new_activity, scenario, submit
from tests.conftest import ORIGIN

FORBIDDEN_KEYS = {"password", "passwords", "answers", "text", "rank", "winner", "acceptedEventSeq", "groupId", "submissions"}


def _keys(value) -> set[str]:
    found: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            found.add(key)
            found |= _keys(item)
    elif isinstance(value, list):
        for item in value:
            found |= _keys(item)
    return found


# ---- BF-03 join link ----


def test_join_link_without_lan_has_only_relative_path(clients):
    teacher = login_teacher(clients)
    s = new_activity(teacher)
    body = teacher.get(f"/api/teacher/activities/{s['id']}/join-link").json()
    assert body == {"path": f"/?code={s['code']}", "url": None, "lan": False}
    assert teacher.get(f"/api/teacher/activities/{s['id']}/join-info").json()["join"] == body


def test_join_link_uses_configured_lan_base(settings, clients_factory):
    lan = dataclasses.replace(settings, join_base_url="http://192.168.1.5:8000")
    get = clients_factory(create_app(lan))
    teacher = login_teacher(get)
    s = new_activity(teacher)
    body = teacher.get(f"/api/teacher/activities/{s['id']}/join-link").json()
    assert body["url"] == f"http://192.168.1.5:8000/?code={s['code']}"
    assert body["lan"] is True
    for group in s["groups"]:
        assert group["password"] not in json.dumps(body)
        assert group["id"] not in json.dumps(body)


def test_join_link_uses_teacher_host_when_not_loopback(clients):
    teacher = login_teacher(clients)
    s = new_activity(teacher)
    body = teacher.get(f"/api/teacher/activities/{s['id']}/join-link", headers={"host": "192.168.0.20:8000"}).json()
    assert body["url"] == f"http://192.168.0.20:8000/?code={s['code']}"
    assert body["lan"] is True


@pytest.mark.parametrize("host", ["127.0.0.1:8000", "localhost:8000", "[::1]:8000"])
def test_loopback_host_gives_no_url(clients, host):
    teacher = login_teacher(clients)
    s = new_activity(teacher)
    body = teacher.get(f"/api/teacher/activities/{s['id']}/join-link", headers={"host": host}).json()
    assert body["url"] is None


def test_join_link_is_owner_only(clients):
    teacher = login_teacher(clients)
    s = new_activity(teacher)
    missing = teacher.get("/api/teacher/activities/00000000-0000-0000-0000-000000000000/join-link")
    assert missing.status_code == 404
    student = clients("student")
    assert student.get(f"/api/teacher/activities/{s['id']}/join-link").status_code == 401


def test_code_from_link_still_needs_the_group_password(clients):
    teacher = login_teacher(clients)
    s = new_activity(teacher)
    code = teacher.get(f"/api/teacher/activities/{s['id']}/join-link").json()["path"].split("code=")[1]
    student = clients("student")
    group = s["groups"][0]
    wrong = "A" * len(group["password"]) if group["password"] != "A" * len(group["password"]) else "B" * len(group["password"])
    assert join(student, code, group["id"], wrong).status_code == 401
    assert join(student, code, group["id"], group["password"]).status_code == 201


def test_lan_origin_is_accepted_when_configured(settings, clients_factory):
    lan = dataclasses.replace(settings, allowed_origins=(ORIGIN, "http://192.168.1.5:8000"), join_base_url="http://192.168.1.5:8000")
    get = clients_factory(create_app(lan))
    teacher = login_teacher(get)
    created = teacher.post("/api/teacher/activities", json={"groupCount": 2}, headers={"Origin": "http://192.168.1.5:8000"})
    assert created.status_code == 201
    stranger = teacher.post("/api/teacher/activities", json={"groupCount": 2}, headers={"Origin": "http://192.168.9.9:8000"})
    assert stranger.status_code == 403


def test_lan_addresses_are_private_and_not_loopback():
    for address in netinfo.lan_addresses():
        assert netinfo.is_lan_address(address)
    assert not netinfo.is_lan_address("127.0.0.1")
    assert not netinfo.is_lan_address("169.254.3.4")
    assert not netinfo.is_lan_address("8.8.8.8")
    assert netinfo.is_lan_address("192.168.1.5")
    assert netinfo.is_lan_address("10.0.0.7")
    assert netinfo.is_loopback_host("localhost") and netinfo.is_loopback_host("127.0.0.1") and netinfo.is_loopback_host("::1")
    assert not netinfo.is_loopback_host("192.168.1.5")


# ---- BF-04 projector view ----


def _projection(teacher, activity_id):
    response = teacher.get(f"/api/teacher/activities/{activity_id}/projection")
    assert response.status_code == 200, response.text
    return response.json()


def test_projection_follows_the_phase_and_never_leaks(clients):
    s = scenario(clients, start=False)
    teacher = s["teacher"]
    waiting = _projection(teacher, s["id"])
    assert waiting["state"] == "WAITING"
    assert waiting["activityCode"] == s["code"]
    assert waiting["questions"] == []
    assert [g["joined"] for g in waiting["groups"]] == [True, True]
    assert waiting["awaitingPublication"] is False

    teacher.post(f"/api/teacher/activities/{s['id']}/start", json={"mappingVersionId": s["mappingVersionId"]})
    s["questions"] = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    assert submit(s["a1"], s, s["questions"][0], "秘密答案甲").status_code == 201
    assert submit(s["b1"], s, s["questions"][0], "秘密答案乙").status_code == 201
    active = _projection(teacher, s["id"])
    assert active["state"] == "ACTIVE"
    assert active["questions"][0]["submittedGroups"] == 2
    assert active["questions"][1]["submittedGroups"] == 0
    assert active["groupCount"] == 2

    assert end(s).status_code == 200
    ended = _projection(teacher, s["id"])
    assert ended["state"] == "ENDED"

    for view in (waiting, active, ended):
        assert not (_keys(view) & FORBIDDEN_KEYS), _keys(view) & FORBIDDEN_KEYS
        dumped = json.dumps(view, ensure_ascii=False)
        assert "秘密答案" not in dumped
        for group in s["groups"]:
            assert group["password"] not in dumped


def test_projection_is_owner_only(clients):
    s = scenario(clients, start=False)
    assert s["a1"].get(f"/api/teacher/activities/{s['id']}/projection").status_code == 401
    missing = s["teacher"].get("/api/teacher/activities/00000000-0000-0000-0000-000000000000/projection")
    assert missing.status_code == 404


# ---- 2026-11-17 handbook QF-B04 gaps (T171) ----


def test_projector_after_reload_follows_the_current_round_and_never_shows_the_prepared_one(clients):
    from tests.builders import workbook_bytes

    s = scenario(clients)
    teacher, base = s["teacher"], f"/api/teacher/activities/{s['id']}"
    end(s)
    assert teacher.post(f"{base}/rounds").status_code == 201
    uploaded = teacher.post(f"{base}/workbooks", files={"file": ("r2.xlsx", workbook_bytes(3), "application/octet-stream")}).json()
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": uploaded["revision"]}).json()

    reloaded = _projection(teacher, s["id"])  # a fresh GET is what a reload or a direct URL does
    assert reloaded["state"] == "ENDED" and len(reloaded["questions"]) == 6  # still round 1, not the 3 prepared questions
    assert not (_keys(reloaded) & FORBIDDEN_KEYS)

    assert teacher.post(f"{base}/start", json={"mappingVersionId": confirmed["mappingVersionId"]}).status_code == 200
    switched = _projection(teacher, s["id"])
    assert switched["state"] == "ACTIVE" and len(switched["questions"]) == 3
    assert all(q["submittedGroups"] == 0 for q in switched["questions"])
