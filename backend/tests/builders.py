"""Small helpers that build test scenarios through the real API, plus state fixtures."""
from __future__ import annotations

import io
import uuid

import openpyxl

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import Activity, MappingVersion, Workbook
from tests.conftest import TEACHER_PASSWORD
from tests.harness import fixture_workbook


def login_teacher(clients, name: str = "teacher"):
    client = clients(name)
    response = client.post("/api/teacher/session", json={"password": TEACHER_PASSWORD})
    assert response.status_code == 200
    return client


def new_activity(teacher, group_count: int = 2) -> dict:
    created = teacher.post("/api/teacher/activities", json={"groupCount": group_count})
    assert created.status_code == 201
    body = created.json()
    info = teacher.get(f"/api/teacher/activities/{body['id']}/join-info").json()
    return {"id": body["id"], "code": info["activityCode"], "groups": info["groups"]}


def join(client, code: str, group_id: str, password: str):
    return client.post(
        "/api/member/session",
        json={"activityCode": code, "groupId": group_id, "groupPassword": password},
    )


def force_state(db: Session, activity_id: str, state: str) -> None:
    """Fixture shortcut for tests of feature 001, before start and end exist in the flow."""
    activity_uuid = uuid.UUID(activity_id)
    db.execute(select(Activity.id).where(Activity.id == activity_uuid).with_for_update())
    activity = db.get(Activity, activity_uuid)
    db.refresh(activity)
    if activity.frozen_mapping_version_id is None:
        workbook = Workbook(
            id=uuid.uuid4(), activity_id=activity_uuid, source_kind="XLSX",
            immutable_storage_key="fixture", original_filename="fixture.xlsx", original_hash="0" * 64, bytes=1,
        )
        db.add(workbook)
        db.flush()
        mapping = MappingVersion(
            id=uuid.uuid4(), activity_id=activity_uuid, workbook_id=workbook.id, revision=1, status="FROZEN",
        )
        db.add(mapping)
        db.flush()
        activity.frozen_mapping_version_id = mapping.id
    activity.state = state
    if state == "ENDED":
        activity.event_seq += 1
        activity.ended_event_seq = activity.event_seq
    db.commit()


def table_count(db: Session, table: str) -> int:
    return db.execute(text(f"SELECT count(*) FROM {table}")).scalar()


def workbook_bytes(questions: int) -> bytes:
    """Official template when it has enough questions, otherwise a simple generated sheet."""
    if questions == 6:
        return fixture_workbook("軟工期末專案_單題_範例.xlsx").read_bytes()
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["題號", "題目", "作答"])
    for number in range(1, questions + 1):
        sheet.append([number, f"第 {number} 題題目"])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def member_of(clients, s: dict, name: str, group_index: int):
    client = clients(name)
    group = s["groups"][group_index]
    response = join(client, s["code"], group["id"], group["password"])
    assert response.status_code == 201
    return client


def scenario(
    clients,
    *,
    questions: int = 6,
    groups: int = 2,
    start: bool = True,
    teacher_name: str = "teacher",
    a1: str = "a1",
    a2: str = "a2",
    b1: str = "b1",
    workbook: bytes | None = None,
) -> dict:
    """Teacher T, members A1 and A2 in group 1, B1 in group 2, through the real API."""
    teacher = login_teacher(clients, teacher_name)
    activity = new_activity(teacher, groups)
    base = f"/api/teacher/activities/{activity['id']}"
    uploaded = teacher.post(
        f"{base}/workbooks",
        files={"file": ("notes.xlsx", workbook or workbook_bytes(questions), "application/octet-stream")},
    )
    assert uploaded.status_code == 201, uploaded.text
    preview = uploaded.json()
    confirmed = teacher.post(f"{base}/mapping/confirm", json={"expectedRevision": preview["revision"]})
    assert confirmed.status_code == 200, confirmed.text
    s = {**activity, "teacher": teacher, "mappingVersionId": confirmed.json()["mappingVersionId"]}
    s["a1"] = member_of(clients, s, a1, 0)
    s["a2"] = member_of(clients, s, a2, 0)
    s["b1"] = member_of(clients, s, b1, 1)
    if start:
        started = teacher.post(f"{base}/start", json={"mappingVersionId": s["mappingVersionId"]})
        assert started.status_code == 200, started.text
        s["questions"] = s["a1"].get(f"/api/activities/{s['id']}/self").json()["questions"]
    return s


def answer_body(s: dict, question: dict, text_value: str, request_id: str | None = None) -> dict:
    return {
        "requestId": request_id or str(uuid.uuid4()),
        "mappingVersionId": s["mappingVersionId"],
        "answers": [{"partId": question["parts"][0]["id"], "text": text_value}],
    }


def submit(client, s: dict, question: dict, text_value: str, request_id: str | None = None):
    return client.post(
        f"/api/activities/{s['id']}/questions/{question['id']}/submissions",
        json=answer_body(s, question, text_value, request_id),
    )


def submit_parts(client, s: dict, question: dict, texts: list[str], request_id: str | None = None):
    """One submission for a group question: texts[i] answers question["parts"][i]. A shorter list leaves parts out."""
    body = {
        "requestId": request_id or str(uuid.uuid4()),
        "mappingVersionId": s["mappingVersionId"],
        "answers": [{"partId": part["id"], "text": text_value} for part, text_value in zip(question["parts"], texts)],
    }
    return client.post(f"/api/activities/{s['id']}/questions/{question['id']}/submissions", json=body)


def end(s: dict):
    return s["teacher"].post(f"/api/teacher/activities/{s['id']}/end", json={"confirmed": True})

