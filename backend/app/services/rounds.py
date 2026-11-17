"""Bonus BF-08: rounds of one activity.

The activity row is the current round's live state (WAITING / ACTIVE / ENDED) and the only lock
that submissions, ending and joining take, so those transactions are unchanged. Rounds before
the current one are ended and read-only. At most one round after it can be prepared (WAITING),
and only that round's mapping can be edited. Students only ever see the current round.
"""
from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import Activity, MappingVersion, Round, Workbook

MODES = ("SPEED", "CORRECTNESS")


def get_round(db: Session, activity_id: uuid.UUID, number: int) -> Round | None:
    return db.get(Round, (activity_id, number))


def ensure_round(db: Session, activity_id: uuid.UUID, number: int, mode: str = "SPEED") -> Round:
    row = get_round(db, activity_id, number)
    if row is None:
        row = Round(activity_id=activity_id, number=number, mode=mode)
        db.add(row)
        db.flush()
    return row


def mode_of(db: Session, activity_id: uuid.UUID, number: int) -> str:
    """A missing row (data made outside the API) counts as the default speed mode."""
    row = get_round(db, activity_id, number)
    return row.mode if row is not None else "SPEED"


def preparing_round(db: Session, activity: Activity) -> int | None:
    if activity.state != "ENDED":
        return None
    return activity.current_round + 1 if get_round(db, activity.id, activity.current_round + 1) is not None else None


def editable_round(db: Session, activity: Activity) -> int | None:
    """The one round whose workbook and mapping may change, or None."""
    if activity.state == "WAITING":
        return activity.current_round
    return preparing_round(db, activity)


def require_editable(db: Session, activity: Activity) -> int:
    number = editable_round(db, activity)
    if number is None:
        raise ApiError(409, "MAPPING_FROZEN", "活動已開始，不能再更改學習單或映射。")
    return number


def display_round(db: Session, activity: Activity) -> int:
    """The round the teacher's mapping view shows: the editable one, else the current one."""
    return editable_round(db, activity) or activity.current_round


def round_state(activity: Activity, number: int) -> str:
    if number < activity.current_round:
        return "ENDED"
    if number == activity.current_round:
        return activity.state
    return "WAITING"


def prepare_next(db: Session, activity: Activity) -> int:
    """`activity` must already be locked."""
    if activity.state != "ENDED":
        raise ApiError(409, "ROUND_NOT_ENDED", "本輪結束後才能準備下一輪。")
    if preparing_round(db, activity) is not None:
        raise ApiError(409, "ROUND_ALREADY_PREPARING", "已經有一個準備中的下一輪。")
    current = ensure_round(db, activity.id, activity.current_round)
    if current.mode == "CORRECTNESS" and current.published_at is None:
        raise ApiError(409, "RESULTS_NOT_PUBLISHED", "正確性模式需先公布本輪結果，才能準備下一輪。")
    ensure_round(db, activity.id, activity.current_round + 1, mode=current.mode)
    db.commit()
    return activity.current_round + 1


def set_mode(db: Session, activity: Activity, mode: str) -> str:
    """Bonus BF-05 (009a). `activity` must be locked. Only a round that has not started may change."""
    if mode not in MODES:
        raise ApiError(422, "INVALID_REQUEST", "模式只能是速度模式或正確性模式。")
    number = editable_round(db, activity)
    if number is None:
        raise ApiError(409, "MODE_LOCKED", "這一輪已開始，模式不能再改。")
    ensure_round(db, activity.id, number).mode = mode
    db.commit()
    return mode


def awaiting_publication(db: Session, activity: Activity, number: int | None = None) -> bool:
    """Correctness mode, ended, not yet published: students and the projector only see 'waiting'."""
    number = number or activity.current_round
    row = get_round(db, activity.id, number)
    return (
        row is not None and row.mode == "CORRECTNESS" and row.published_at is None and round_state(activity, number) == "ENDED"
    )


def frozen_version_id(db: Session, activity: Activity, number: int) -> uuid.UUID | None:
    if number == activity.current_round:
        return activity.frozen_mapping_version_id
    return db.execute(
        select(MappingVersion.id).where(
            MappingVersion.activity_id == activity.id, MappingVersion.round_number == number, MappingVersion.status == "FROZEN"
        )
    ).scalar_one_or_none()


def resolve_round(activity: Activity, number: int | None) -> int:
    """A round that exists for reading: 1..current. None means the current round."""
    if number is None:
        return activity.current_round
    if not 1 <= number <= activity.current_round:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到這一輪。")
    return number


def require_ended(activity: Activity, number: int, message: str = "這一輪結束後才能匯出。") -> None:
    if round_state(activity, number) != "ENDED":
        raise ApiError(409, "NOT_STARTED", message)


def round_info(db: Session, activity: Activity) -> dict[str, Any]:
    rows = list(db.execute(select(Round).where(Round.activity_id == activity.id).order_by(Round.number)).scalars())
    if not rows:
        rows = [Round(activity_id=activity.id, number=1, mode="SPEED")]
    preparing = activity.current_round + 1 if activity.state == "ENDED" and any(r.number == activity.current_round + 1 for r in rows) else None
    # Each round's latest imported source decides how it is exported (Google write-back or .xlsx).
    sources: dict[int, str] = {}
    for number, kind in db.execute(
        select(MappingVersion.round_number, Workbook.source_kind)
        .join(Workbook, Workbook.id == MappingVersion.workbook_id)
        .where(MappingVersion.activity_id == activity.id)
        .order_by(MappingVersion.created_at, MappingVersion.revision)
    ):
        sources[number] = kind
    return {
        "current": activity.current_round,
        "preparing": preparing,
        "rounds": [
            {
                "number": r.number,
                "state": round_state(activity, r.number),
                "mode": r.mode,
                "sourceKind": sources.get(r.number),
                **({"published": True} if r.published_at else {}),
            }
            for r in rows
            if r.number <= activity.current_round + 1
        ],
    }
