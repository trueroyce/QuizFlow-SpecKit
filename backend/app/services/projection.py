"""Role-scoped snapshots, read in one read-only REPEATABLE READ transaction."""
from __future__ import annotations

import uuid
from typing import Any, Iterator
from contextlib import contextmanager

from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import Activity, Group


@contextmanager
def snapshot_session(engine: Engine) -> Iterator[Session]:
    connection = engine.connect().execution_options(isolation_level="REPEATABLE READ")
    try:
        with Session(bind=connection) as db:
            db.execute(text("SET TRANSACTION READ ONLY"))
            yield db
            db.rollback()
    finally:
        connection.close()


def member_snapshot(engine: Engine, activity_id: uuid.UUID, group_id: uuid.UUID) -> dict[str, Any]:
    with snapshot_session(engine) as db:
        activity = db.get(Activity, activity_id)
        group = db.get(Group, group_id)
        if activity is None or group is None:
            raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
        return {
            "state": activity.state,
            "ownGroup": {"id": str(group.id), "name": group.display_name},
        }
