"""Teacher endpoints. Every route checks the session and the activity owner on the server."""
from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, File, Request, Response, UploadFile
from pydantic import BaseModel, ConfigDict, StrictInt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import now, require_teacher, set_session_cookie, source_of
from app.db import get_db
from app.errors import ApiError
from app.limits import MAX_WORKBOOK_BYTES
from app.models import Activity, TeacherSession
from app.services import activity as activity_service
from app.services import auth, mapping, projection

router = APIRouter(prefix="/teacher")


class TeacherLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: str


class ActivityCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    groupCount: StrictInt


class MappingPart(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str
    anchor: str | None
    overwriteConfirmed: bool = False


class MappingQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    displayNumber: str
    worksheetIdentity: str
    parts: list[MappingPart]


class MappingUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expectedRevision: int
    selectedSheets: list[str] | None = None
    questions: list[MappingQuestion] | None = None
    confirmSheetQualifier: bool | None = None


class MappingConfirm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expectedRevision: int
    acknowledgedWarnings: bool = False


class ActivityEnd(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirmed: bool


class ActivityStart(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mappingVersionId: uuid.UUID | None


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


@router.post("/activities/{activity_id}/workbooks", status_code=201)
def upload_workbook(
    activity_id: uuid.UUID,
    request: Request,
    file: UploadFile = File(...),
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    data = file.file.read(MAX_WORKBOOK_BYTES + 1)
    if len(data) > MAX_WORKBOOK_BYTES:
        raise ApiError(413, "FILE_TOO_LARGE", "檔案超過大小上限。")
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    return mapping.preview(mapping.import_workbook(db, request.app.state.workbook_store, activity, file.filename or "", data))


@router.get("/activities/{activity_id}/mapping")
def get_mapping(activity_id: uuid.UUID, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, Any]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    version = mapping.latest_version(db, activity.id)
    if version is None:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "尚未匯入學習單。")
    return mapping.preview(version)


@router.patch("/activities/{activity_id}/mapping")
def update_mapping(
    activity_id: uuid.UUID,
    body: MappingUpdate,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    questions = [q.model_dump() for q in body.questions] if body.questions is not None else None
    version = mapping.update_mapping(
        db, request.app.state.workbook_store, activity, body.expectedRevision, body.selectedSheets, questions, body.confirmSheetQualifier
    )
    return mapping.preview(version)


@router.post("/activities/{activity_id}/mapping/confirm")
def confirm_mapping(
    activity_id: uuid.UUID,
    body: MappingConfirm,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    version = mapping.confirm_mapping(db, activity, body.expectedRevision, body.acknowledgedWarnings, now(request))
    return mapping.preview(version)


@router.post("/activities/{activity_id}/start")
def start_activity(
    activity_id: uuid.UUID, body: ActivityStart, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, str]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    started = mapping.start_activity(db, activity, body.mappingVersionId)
    return {"state": started.state}


@router.post("/activities/{activity_id}/end")
def end_activity(
    activity_id: uuid.UUID, body: ActivityEnd, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, str]:
    if not body.confirmed:
        raise ApiError(400, "INVALID_REQUEST", "結束活動需要二次確認。")
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    return {"state": activity_service.end_activity(db, activity).state}


@router.get("/activities/{activity_id}/snapshot")
def teacher_snapshot(activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher)) -> dict[str, Any]:
    return projection.teacher_snapshot(request.app.state.engine, activity_id, teacher.teacher_id)
