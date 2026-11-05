"""Small helpers that build test scenarios through the real API, plus state fixtures."""
from __future__ import annotations

import uuid

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import Activity, MappingVersion, Workbook
from tests.conftest import TEACHER_PASSWORD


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
