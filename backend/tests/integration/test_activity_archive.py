"""Archiving (migration 0006): hides an activity from the teacher's list and deletes nothing."""
from __future__ import annotations

from tests.builders import end, login_teacher, new_activity, scenario, submit, table_count


def listed(teacher) -> dict[str, bool]:
    return {a["id"]: a["archived"] for a in teacher.get("/api/teacher/activities").json()["activities"]}


def archive(client, activity_id, action="archive"):
    return client.post(f"/api/teacher/activities/{activity_id}/{action}")


def test_ended_activity_can_be_archived_and_restored_and_keeps_everything(clients, session):
    s = scenario(clients)
    assert submit(s["a1"], s, s["questions"][0], "答案").status_code == 201
    assert end(s).status_code == 200
    before = s["teacher"].get(f"/api/activities/{s['id']}/results").json()

    done = archive(s["teacher"], s["id"])
    assert done.status_code == 200 and done.json() == {"archived": True}
    assert archive(s["teacher"], s["id"]).json() == {"archived": True}
    assert listed(s["teacher"]) == {s["id"]: True}
    assert table_count(session, "submissions") == 1 and table_count(session, "workbooks") == 1
    assert s["teacher"].get(f"/api/activities/{s['id']}/results").json() == before
    assert s["a1"].get(f"/api/activities/{s['id']}/results").status_code == 200
    exported = s["teacher"].post(f"/api/teacher/activities/{s['id']}/exports", json={"kind": "xlsx", "operationId": "op-1"})
    assert exported.status_code == 201

    restored = archive(s["teacher"], s["id"], "unarchive")
    assert restored.status_code == 200 and restored.json() == {"archived": False}
    assert listed(s["teacher"]) == {s["id"]: False}


def test_running_activity_cannot_be_archived(clients):
    s = scenario(clients)
    refused = archive(s["teacher"], s["id"])
    assert refused.status_code == 409
    assert refused.json()["error"]["code"] == "ACTIVITY_ACTIVE"
    assert listed(s["teacher"]) == {s["id"]: False}
    assert submit(s["a1"], s, s["questions"][0], "還能作答").status_code == 201


def test_archived_waiting_activity_must_be_restored_before_it_starts(clients):
    s = scenario(clients, start=False)
    base = f"/api/teacher/activities/{s['id']}"
    assert archive(s["teacher"], s["id"]).status_code == 200
    blocked = s["teacher"].post(f"{base}/start", json={"mappingVersionId": s["mappingVersionId"]})
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "ACTIVITY_ARCHIVED"
    assert archive(s["teacher"], s["id"], "unarchive").status_code == 200
    assert s["teacher"].post(f"{base}/start", json={"mappingVersionId": s["mappingVersionId"]}).status_code == 200


def test_only_the_owner_can_archive(clients):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    stranger = clients("stranger")
    assert stranger.post(f"/api/teacher/activities/{activity['id']}/archive").status_code == 401
    assert stranger.post(f"/api/teacher/activities/{activity['id']}/unarchive").status_code == 401
    assert listed(teacher) == {activity["id"]: False}
