"""Optional activity name (migration 0005): set on create, shown in the teacher's list only."""
from __future__ import annotations

import pytest

from tests.builders import join, login_teacher


def create(teacher, **extra):
    return teacher.post("/api/teacher/activities", json={"groupCount": 2, **extra})


def test_name_is_trimmed_stored_and_listed(clients):
    teacher = login_teacher(clients)
    created = create(teacher, name="  第 3 週 需求分析  ")
    assert created.status_code == 201
    assert created.json()["name"] == "第 3 週 需求分析"
    unnamed = create(teacher).json()
    blank = create(teacher, name="   ").json()
    assert unnamed["name"] is None and blank["name"] is None
    listed = {a["id"]: a["name"] for a in teacher.get("/api/teacher/activities").json()["activities"]}
    assert listed == {created.json()["id"]: "第 3 週 需求分析", unnamed["id"]: None, blank["id"]: None}


@pytest.mark.parametrize("name", ["x" * 61, "換行\n名稱", "中間\t有 tab"])
def test_bad_names_are_refused_without_creating_anything(clients, name):
    teacher = login_teacher(clients)
    response = create(teacher, name=name)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_REQUEST"
    assert teacher.get("/api/teacher/activities").json()["activities"] == []


def test_students_do_not_see_the_name(clients):
    teacher = login_teacher(clients)
    created = create(teacher, name="只給老師看").json()
    info = teacher.get(f"/api/teacher/activities/{created['id']}/join-info").json()
    options = clients("student").get("/api/join-options", params={"activityCode": info["activityCode"]})
    assert "只給老師看" not in options.text
    group = info["groups"][0]
    student = clients("student")
    assert join(student, info["activityCode"], group["id"], group["password"]).status_code == 201
    assert "只給老師看" not in student.get(f"/api/activities/{created['id']}/self").text
    assert "只給老師看" not in student.get("/api/member/session").text
