"""Google account linking for the native Sheets path (OAuth login only — see
app/services/google_oauth.py for what this intentionally does not do yet).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.api.deps import require_teacher
from app.db import get_db
from app.errors import ApiError
from app.models import TeacherSession
from app.services import google_oauth
from app.services.auth import TEACHER_ID

router = APIRouter(prefix="/teacher/google")


class SpreadsheetCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    spreadsheetId: str


@router.get("/authorize")
def authorize(request: Request, teacher: TeacherSession = Depends(require_teacher)) -> dict[str, str]:
    settings = request.app.state.settings
    google_oauth.require_configured(settings)
    state = request.app.state.google_states.issue()
    return {"authorizeUrl": google_oauth.build_authorize_url(settings, state)}


@router.get("/callback", include_in_schema=False)
def callback(
    request: Request,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> RedirectResponse:
    # Google redirects the teacher's browser here as a top-level navigation, so no
    # QuizFlow session cookie is expected to arrive with it (SameSite=strict). The
    # one-time `state` value is the only credential we rely on; this is a single
    # teacher app, so the stored grant belongs to the fixed TEACHER_ID constant.
    settings = request.app.state.settings
    # Absolute, not relative: under the Vite dev server the page origin (5173) differs
    # from this API's origin. The teacher page is the path /teacher (see frontend main.tsx).
    frontend_origin = settings.allowed_origins[0]
    target = f"{frontend_origin}/teacher?google=error"
    try:
        request.app.state.google_states.consume(state)
        if error:
            raise ApiError(400, "GOOGLE_DENIED", "Google 授權被拒絕或取消。")
        if not code:
            raise ApiError(400, "INVALID_REQUEST", "Google 回呼缺少授權碼。")
        tokens = google_oauth.exchange_code(settings, code)
        google_oauth.store_account(db, request.app.state.cipher, TEACHER_ID, tokens, google_oauth.utcnow())
        target = f"{frontend_origin}/teacher?google=connected"
    except ApiError:
        pass
    return RedirectResponse(target, status_code=303)


@router.get("/status")
def status(request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, Any]:
    result = google_oauth.status(db, teacher.teacher_id)
    result["configured"] = request.app.state.settings.google_configured
    result["pickerConfigured"] = request.app.state.settings.google_picker_configured
    return result


@router.get("/picker-config")
def picker_config(request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, str]:
    """What Google's file chooser needs in the browser. The access token is short-lived and
    limited to drive.file; the refresh token never leaves the server."""
    settings = request.app.state.settings
    if not settings.google_picker_configured:
        raise ApiError(503, "GOOGLE_NOT_CONFIGURED", "尚未設定 Google Picker（API key 與專案編號）。")
    token = google_oauth.access_token_for(db, request.app.state.cipher, settings, teacher.teacher_id)
    return {"apiKey": settings.google_picker_api_key, "appId": settings.google_project_number, "accessToken": token}


@router.delete("/account", status_code=204)
def disconnect(request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> None:
    google_oauth.disconnect(db, teacher.teacher_id)


@router.post("/check")
def check_spreadsheet(
    body: SpreadsheetCheck,
    request: Request,
    teacher: TeacherSession = Depends(require_teacher),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Local smoke test for GS-F01's first half: proves a stored token can read a
    spreadsheet the teacher names. Not the import path — see module docstring."""
    settings = request.app.state.settings
    access_token = google_oauth.access_token_for(db, request.app.state.cipher, settings, teacher.teacher_id)
    title = google_oauth.fetch_spreadsheet_title(access_token, body.spreadsheetId)
    return {"title": title}
