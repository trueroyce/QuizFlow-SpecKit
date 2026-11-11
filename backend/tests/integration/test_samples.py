"""One-click sample workbooks: POST /api/teacher/activities/{id}/example."""
from __future__ import annotations

import hashlib
import uuid

import pytest
from sqlalchemy import text

from app import samples
from tests.builders import login_teacher, new_activity, scenario
from tests.harness import fixture_workbook


def example(teacher, activity_id: str, kind: str):
    return teacher.post(f"/api/teacher/activities/{activity_id}/example", json={"kind": kind})


def test_samples_are_the_same_bytes_as_the_official_fixtures():
    for name in samples.SAMPLES.values():
        packaged = (samples.FOLDER / name).read_bytes()
        assert hashlib.sha256(packaged).digest() == hashlib.sha256(fixture_workbook(name).read_bytes()).digest()


@pytest.mark.parametrize(("kind", "questions", "cells"), [("single", 6, 6), ("grouped", 4, 6)])
def test_each_sample_imports_like_an_upload(clients, kind, questions, cells):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    response = example(teacher, activity["id"], kind)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "DRAFT"
    assert len(body["questions"]) == questions
    assert sum(len(q["parts"]) for q in body["questions"]) == cells

    uploaded = new_activity(teacher)
    name = samples.SAMPLES[kind]
    same = teacher.post(
        f"/api/teacher/activities/{uploaded['id']}/workbooks",
        files={"file": (name, fixture_workbook(name).read_bytes(), "application/octet-stream")},
    ).json()
    strip = lambda preview: [  # noqa: E731
        (q["displayNumber"], [(p["label"], p["anchor"]) for p in q["parts"]]) for q in preview["questions"]
    ]
    assert strip(body) == strip(same)
    assert teacher.get(f"/api/teacher/activities/{activity['id']}/mapping").json()["revision"] == body["revision"]


def test_unknown_kind_is_rejected(clients):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    assert example(teacher, activity["id"], "other").status_code == 422
    assert teacher.post(f"/api/teacher/activities/{activity['id']}/example", json={"kind": "single", "x": 1}).status_code == 422


def test_sample_is_rejected_once_the_activity_started(clients):
    s = scenario(clients)
    response = example(s["teacher"], s["id"], "single")
    assert response.status_code == 409, response.text


def test_sample_is_for_the_owner_only(clients, session):
    teacher = login_teacher(clients)
    activity = new_activity(teacher)
    assert clients("anonymous").post(f"/api/teacher/activities/{activity['id']}/example", json={"kind": "single"}).status_code == 401
    session.execute(text("UPDATE activities SET owner_id = :other WHERE id = :id"), {"other": uuid.uuid4(), "id": activity["id"]})
    session.commit()
    assert example(teacher, activity["id"], "single").status_code == 404
    assert session.execute(text("SELECT count(*) FROM workbooks")).scalar() == 0
