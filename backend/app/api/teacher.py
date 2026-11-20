"""Teacher endpoints. Every route checks the session and the activity owner on the server."""
from __future__ import annotations

import uuid
from typing import Any

from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Request, Response, UploadFile
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import now, require_teacher, set_session_cookie, source_of
from app.db import get_db
from app.errors import ApiError
from app.limits import MAX_WORKBOOK_BYTES
from app.models import Activity, TeacherSession
from app.services import activity as activity_service
from app import samples
from app.services import auth, correctness, csv_export, export, google_config, google_oauth, mapping, native_sheets, projection, rounds

router = APIRouter(prefix="/teacher")


class TeacherLogin(BaseModel):
    model_config = ConfigDict(extra="forbid")
    password: str


class ActivityCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    groupCount: StrictInt
    name: str | None = Field(default=None, max_length=1000)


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
    showQuestionText: bool | None = None


class MappingConfirm(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expectedRevision: int
    acknowledgedWarnings: bool = False


class ExportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: str
    operationId: str = Field(min_length=1, max_length=128)
    round: StrictInt | None = None  # bonus BF-08: None means the current round


class GoogleSource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    spreadsheetId: str = Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9_-]+$")
    folderId: str = Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9_-]+$")
    requestId: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9_-]+$")


class ExampleRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: str = Field(max_length=20)


class ActivityEnd(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirmed: bool


class ModeChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: str = Field(max_length=20)


class Judgment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    questionId: uuid.UUID
    groupId: uuid.UUID
    partId: uuid.UUID
    verdict: str | None = Field(default=None, max_length=20)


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
    created = activity_service.create_activity(db, teacher.teacher_id, body.groupCount, request.app.state.cipher, body.name)
    return {
        "id": str(created.id),
        "activityCode": created.activity_code,
        "name": created.name,
        "state": created.state,
        "groups": [{"id": str(g.id), "name": g.display_name} for g in activity_service.groups_of(db, created.id)],
    }


@router.get("/activities")
def list_activities(teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, Any]:
    rows = db.execute(select(Activity).where(Activity.owner_id == teacher.teacher_id)).scalars().all()
    return {
        "activities": [
            {"id": str(a.id), "activityCode": a.activity_code, "name": a.name, "state": a.state, "archived": a.archived_at is not None}
            for a in rows
        ]
    }


@router.post("/activities/{activity_id}/archive")
def archive_activity(
    activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, bool]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    return {"archived": activity_service.set_archived(db, activity, True, now(request)).archived_at is not None}


@router.post("/activities/{activity_id}/unarchive")
def unarchive_activity(
    activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, bool]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    return {"archived": activity_service.set_archived(db, activity, False, now(request)).archived_at is not None}


@router.get("/activities/{activity_id}/join-info")
def join_info(
    activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    # `join` (bonus BF-03) rides on this existing request so the teacher page loads nothing extra.
    return {**activity_service.join_info(db, activity, request.app.state.cipher), "join": _join_link(request, activity)}


def _join_link(request: Request, activity: Activity) -> dict[str, Any]:
    return activity_service.join_link(
        activity, request.app.state.settings.join_base_url, request.url.scheme, request.headers.get("host", "")
    )


@router.get("/activities/{activity_id}/join-link")
def join_link(
    activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bonus BF-03: the same link for copying and for the QR code; activity code only."""
    return _join_link(request, activity_service.owned_activity(db, activity_id, teacher.teacher_id))


@router.get("/activities/{activity_id}/projection")
def projection_view(
    activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bonus BF-04: the redacted classroom-screen view."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    url = _join_link(request, activity)["url"]
    db.rollback()
    return projection.projector_view(request.app.state.engine, activity_id, teacher.teacher_id, url)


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


@router.post("/activities/{activity_id}/example", status_code=201)
def load_example(
    activity_id: uuid.UUID,
    body: ExampleRequest,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Import one of the two official sample workbooks through the same path as an upload."""
    name, data = samples.sample(body.kind)
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    return mapping.preview(mapping.import_workbook(db, request.app.state.workbook_store, activity, name, data))


@router.post("/activities/{activity_id}/google-source", status_code=201)
def choose_google_source(
    activity_id: uuid.UUID,
    body: GoogleSource,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Copy a native Google Sheet into a frozen snapshot and use it as the activity's source.
    The answers are written back to that sheet later, so the grant must be able to write."""
    google_oauth.require_write_access(db, teacher.teacher_id)
    state = request.app.state
    token = google_oauth.access_token_for(db, state.cipher, google_config.settings_for(db, state.cipher, state.settings), teacher.teacher_id)
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    version = native_sheets.import_source(
        db, state.workbook_store, activity, token, body.spreadsheetId, body.folderId, body.requestId
    )
    return mapping.preview(version)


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
        db, request.app.state.workbook_store, activity, body.expectedRevision, body.selectedSheets, questions, body.confirmSheetQualifier,
        body.showQuestionText,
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
    if activity.archived_at is not None and activity.state == "WAITING":
        raise ApiError(409, "ACTIVITY_ARCHIVED", "這個活動已封存，請先還原再開始。")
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


@router.post("/activities/{activity_id}/rounds", status_code=201)
def prepare_round(
    activity_id: uuid.UUID, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bonus BF-08: after the current round ended, open the next round for preparation."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    rounds.prepare_next(db, activity)
    return rounds.round_info(db, activity)


@router.put("/activities/{activity_id}/mode")
def choose_mode(
    activity_id: uuid.UUID, body: ModeChoice, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, str]:
    """Bonus BF-05 (009a): speed or correctness mode, before the round starts."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    return {"mode": rounds.set_mode(db, activity, body.mode)}


def _guard_expected_round(activity: Activity, expected_round: int | None) -> None:
    if expected_round is not None and expected_round != activity.current_round:
        raise ApiError(409, "ROUND_CHANGED", "目前輪次已變更，請重新開啟本輪結果。")


@router.put("/activities/{activity_id}/judgments")
def judge(
    activity_id: uuid.UUID,
    body: Judgment,
    request: Request,
    expected_round: int | None = None,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Bonus BF-05 (009b): the teacher's verdict on one submitted part; null clears it."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    _guard_expected_round(activity, expected_round)
    number = activity.current_round
    correctness.set_verdict(db, activity, body.questionId, body.groupId, body.partId, body.verdict)
    return export.teacher_results(request.app.state.engine, activity_id, number)


@router.post("/activities/{activity_id}/publish")
def publish(
    activity_id: uuid.UUID,
    request: Request,
    expected_round: int | None = None,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Bonus BF-05 (009c): every submitted part decided, then verdicts lock and students see results."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id, lock=True)
    _guard_expected_round(activity, expected_round)
    number = activity.current_round
    correctness.publish(db, activity)
    return export.teacher_results(request.app.state.engine, activity_id, number)


@router.get("/activities/{activity_id}/export-preview")
def export_preview(
    activity_id: uuid.UUID, round: int | None = None, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    """Bonus BF-06: figures shown beside the download buttons, no confirmation dialog."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    return export.preview(db, activity, round)


@router.get("/activities/{activity_id}/review")
def review(
    activity_id: uuid.UUID,
    request: Request,
    round: int | None = None,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Bonus BF-07 (009d): per-question review table, teacher only."""
    activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    return export.review(request.app.state.engine, activity_id, round)


@router.get("/activities/{activity_id}/snapshot")
def teacher_snapshot(activity_id: uuid.UUID, request: Request, teacher: TeacherSession = Depends(require_teacher)) -> dict[str, Any]:
    return projection.teacher_snapshot(request.app.state.engine, activity_id, teacher.teacher_id)


@router.get("/activities/{activity_id}/results.csv")
def results_csv(
    activity_id: uuid.UUID,
    request: Request,
    round: int | None = None,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> Response:
    """All valid submissions as CSV, from the same data as the results page (FR-M07-05)."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    number = rounds.resolve_round(activity, round)
    rounds.require_ended(activity, number, "活動結束後才能下載結果 CSV。")
    data = csv_export.render(export.teacher_results(request.app.state.engine, activity.id, number))
    return Response(
        data,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(csv_export.filename(activity.activity_code))}"},
    )


@router.post("/activities/{activity_id}/exports")
def create_export(
    activity_id: uuid.UUID,
    body: ExportRequest,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> JSONResponse:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    if body.kind == "sheets":
        # Writes the winning answers back into the original Google Sheet (2026-11-17).
        native_sheets.exportable_workbook(db, activity, body.round)
        token = _write_token(request, db, teacher)
        status, view = native_sheets.create_export(db, activity, token, body.operationId, body.round)
        return JSONResponse(view, status_code=status)
    status, view = export.create_export(
        db, request.app.state.workbook_store, request.app.state.export_store, activity, body.kind, body.operationId, body.round
    )
    return JSONResponse(view, status_code=status)


class RestoreRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operationId: str = Field(min_length=1, max_length=128)


def _write_token(request: Request, db: Session, teacher: TeacherSession) -> str:
    google_oauth.require_write_access(db, teacher.teacher_id)
    state = request.app.state
    return google_oauth.access_token_for(db, state.cipher, google_config.settings_for(db, state.cipher, state.settings), teacher.teacher_id)


@router.post("/activities/{activity_id}/exports/{export_id}/restore")
def restore_export(
    activity_id: uuid.UUID,
    export_id: uuid.UUID,
    body: RestoreRequest,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> JSONResponse:
    """Put the snapshot values back into the answer cells this app wrote (only those still unchanged)."""
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    source = export.owned_export(db, activity, export_id)
    if source.kind != native_sheets.SOURCE_KIND or source.status != "COMPLETE":
        raise ApiError(409, "INVALID_REQUEST", "只能還原已完成的 Google 試算表寫回。")
    token = _write_token(request, db, teacher)
    status, view = native_sheets.restore(db, activity, token, export_id, body.operationId)
    return JSONResponse(view, status_code=status)


@router.get("/activities/{activity_id}/exports/{export_id}")
def export_status(
    activity_id: uuid.UUID,
    export_id: uuid.UUID,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    artifact = export.owned_export(db, activity, export_id)
    if artifact.kind in (native_sheets.SOURCE_KIND, native_sheets.RESTORE_KIND):
        return native_sheets.status(artifact)
    return export.export_status(db, request.app.state.workbook_store, activity, export_id)


@router.get("/activities/{activity_id}/exports/{export_id}/download")
def download_export(
    activity_id: uuid.UUID,
    export_id: uuid.UUID,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> Response:
    activity = activity_service.owned_activity(db, activity_id, teacher.teacher_id)
    data, name = export.read_export(db, request.app.state.export_store, activity, export_id)
    return Response(
        data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"},
    )
