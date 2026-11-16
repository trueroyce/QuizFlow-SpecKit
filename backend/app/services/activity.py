"""Activity lifecycle. Every path that changes the phase locks the same Activity row."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import Activity, Group
from app.services import auth, netinfo, rounds

GROUP_COUNT_MIN = 2
GROUP_COUNT_MAX = 20
CODE_ATTEMPTS = 5


MAX_ACTIVITY_NAME = 60


def clean_name(name: str | None) -> str | None:
    """Trimmed; blank means no name. Control characters and over-long names are refused."""
    text = (name or "").strip()
    if not text:
        return None
    if len(text) > MAX_ACTIVITY_NAME or any(not c.isprintable() for c in text):
        raise ApiError(400, "INVALID_REQUEST", f"活動名稱最多 {MAX_ACTIVITY_NAME} 個字，且不能含控制字元。")
    return text


def create_activity(
    db: Session, owner_id: uuid.UUID, group_count: int, cipher: auth.DisplayCipher, name: str | None = None
) -> Activity:
    if not GROUP_COUNT_MIN <= group_count <= GROUP_COUNT_MAX:
        raise ApiError(400, "INVALID_REQUEST", f"組數必須是 {GROUP_COUNT_MIN} 到 {GROUP_COUNT_MAX} 的整數。")
    name = clean_name(name)
    secrets_by_group = [auth.random_code(auth.GROUP_PASSWORD_LENGTH) for _ in range(group_count)]
    verifiers = [auth.hash_password(p) for p in secrets_by_group]
    for _ in range(CODE_ATTEMPTS):
        activity = Activity(
            id=uuid.uuid4(), owner_id=owner_id, activity_code=auth.random_code(auth.ACTIVITY_CODE_LENGTH), name=name
        )
        db.add(activity)
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            continue
        rounds.ensure_round(db, activity.id, 1)  # bonus BF-08: every activity starts in round 1
        for index, (password, verifier) in enumerate(zip(secrets_by_group, verifiers), start=1):
            db.add(
                Group(
                    id=uuid.uuid4(),
                    activity_id=activity.id,
                    display_name=f"第 {index} 組",
                    password_verifier=verifier,
                    password_display_ciphertext=cipher.encrypt(password),
                )
            )
        db.commit()
        return activity
    raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "暫時無法建立活動，請再試一次。", retryable=True)


def owned_activity(db: Session, activity_id: uuid.UUID, owner_id: uuid.UUID, *, lock: bool = False) -> Activity:
    """An activity owned by someone else looks the same as one that does not exist."""
    statement = select(Activity).where(Activity.id == activity_id, Activity.owner_id == owner_id)
    if lock:
        statement = statement.with_for_update()
    activity = db.execute(statement).scalar_one_or_none()
    if activity is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
    return activity


def groups_of(db: Session, activity_id: uuid.UUID) -> list[Group]:
    rows = db.execute(select(Group).where(Group.activity_id == activity_id)).scalars().all()
    return sorted(rows, key=lambda g: int(g.display_name.split()[1]))


def join_info(db: Session, activity: Activity, cipher: auth.DisplayCipher) -> dict[str, Any]:
    return {
        "activityCode": activity.activity_code,
        "groups": [
            {"id": str(g.id), "name": g.display_name, "password": cipher.decrypt(g.password_display_ciphertext)}
            for g in groups_of(db, activity.id)
        ],
    }


def join_link(activity: Activity, configured_base: str | None, scheme: str, host_header: str) -> dict[str, Any]:
    """Bonus BF-03. Only the activity code goes into the link, never a group or password.

    The full URL is offered only when a phone could open it: a configured LAN base, or the
    teacher's own non-loopback Host. On localhost alone the URL is None, so no QR is shown.
    """
    path = f"/?code={activity.activity_code}"
    base = configured_base
    if base is None and host_header and not netinfo.is_loopback_host(netinfo.split_host(host_header)):
        base = f"{scheme}://{host_header}"
    return {"path": path, "url": f"{base.rstrip('/')}{path}" if base else None, "lan": base is not None}


def join_options(db: Session, code: str) -> dict[str, Any]:
    activity = db.execute(select(Activity).where(Activity.activity_code == auth.normalize_code(code))).scalar_one_or_none()
    if activity is None:
        raise ApiError(401, "JOIN_INVALID", auth.JOIN_INVALID_MESSAGE)
    return {
        "state": activity.state,
        "groups": [{"id": str(g.id), "name": g.display_name} for g in groups_of(db, activity.id)],
    }


def set_archived(db: Session, activity: Activity, archived: bool, now: datetime) -> Activity:
    """`activity` must already be locked. Archiving only hides it from the list; results and files stay.

    A running activity cannot be archived: students are still using it. An archived activity
    that never started must be restored before it can start, so nothing runs while hidden.
    """
    if archived and activity.state == "ACTIVE":
        raise ApiError(409, "ACTIVITY_ACTIVE", "進行中的活動不能封存，請先結束活動。")
    if archived and activity.archived_at is None:
        activity.archived_at = now
    if not archived:
        activity.archived_at = None
    db.commit()
    return activity


def end_activity(db: Session, activity: Activity) -> Activity:
    """`activity` must already be locked, the same lock submissions take, so the order is unique."""
    if activity.state == "WAITING":
        raise ApiError(409, "NOT_STARTED", "活動尚未開始，不能結束。")
    if activity.state == "ACTIVE":
        activity.event_seq += 1
        activity.ended_event_seq = activity.event_seq
        activity.state = "ENDED"
        db.commit()
    return activity
