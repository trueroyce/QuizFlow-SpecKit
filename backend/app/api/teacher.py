"""Teacher endpoints. Every route checks the session and the activity owner on the server."""
from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, ConfigDict, StrictInt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import now, require_teacher, set_session_cookie, source_of
from app.db import get_db
from app.models import Activity, TeacherSession
from app.services import activity as activity_service
from app.services import auth

router = APIRouter(prefix="/teacher")


class TeacherLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: str


class ActivityCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    groupCount: StrictInt


@router.post("/session")
def login(body: TeacherLogin, request: Request, response: Response, db: Session = Depends(get_db)) -> dict[str, bool]:
    token = auth.login_teacher(
        db,
        request.app.state.settings.teacher_password_verifier,
        body.password,
        source_of(request),
        request.app.state.limiters,
        now(request),
    )
    set_session_cookie(response, request, auth.TEACHER_COOKIE, token)
    return {"authenticated": True}


@router.get("/session")
def session_status(_: TeacherSession = Depends(require_teacher)) -> dict[str, bool]:
    return {"authenticated": True}


@router.delete("/session", status_code=204)
def logout(
    request: Request, response: Response, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> None:
    auth.revoke(db, db.merge(teacher), now(request))
    response.delete_cookie(auth.TEACHER_COOKIE, path="/")


@router.post("/activities", status_code=201)
def create_activity(
    body: ActivityCreate, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    created = activity_service.create_activity(db, teacher.teacher_id, body.groupCount, request.app.state.cipher)
    return {
        "id": str(created.id),
        "activityCode": created.activity_code,
        "state": created.state,
        "groups": [{"id": str(g.id), "name": g.display_name} for g in activity_service.groups_of(db, created.id)],
    }


@router.get("/activities")
def list_activities(teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, Any]:
    rows = db.execute(select(Activity).where(Activity.owner_id == teacher.teacher_id)).scalars().all()
    return {"activities": [{"id": str(a.id), "activityCode": a.activity_code, "state": a.state} for a in rows]}


@router.get("/activities/{activity_id}/join-info")
def join_info(
    activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    return activity_service.join_info(db, activity, request.app.state.cipher)
