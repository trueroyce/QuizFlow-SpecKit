"""Google account linking for the native Sheets path (OAuth login only — see
app/services/google_oauth.py for what this intentionally does not do yet).
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.deps import now, require_teacher
from app.config import Settings
from app.db import get_db
from app.errors import ApiError
from app.models import TeacherSession
from app.services import google_config, google_oauth
from app.services.auth import TEACHER_ID

router = APIRouter(prefix="/teacher/google")


class SpreadsheetCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    spreadsheetId: str


class GoogleConfigIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    clientId: str = Field(max_length=1000)
    clientSecret: str = Field(max_length=1000)
    redirectUri: str | None = Field(default=None, max_length=1000)
    pickerApiKey: str | None = Field(default=None, max_length=1000)
    projectNumber: str | None = Field(default=None, max_length=1000)


def _settings(request: Request, db: Session) -> Settings:
    """Environment client if complete, otherwise the one saved on the teacher page."""
    return google_config.settings_for(db, request.app.state.cipher, request.app.state.settings)


@router.get("/authorize")
def authorize(request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, str]:
    settings = _settings(request, db)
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
    # Absolute, not relative: under the Vite dev server the page origin (5173) differs
    # from this API's origin. The teacher page is the path /teacher (see frontend main.tsx).
    frontend_origin = request.app.state.settings.allowed_origins[0]
    target = f"{frontend_origin}/teacher?google=error"
    try:
        settings = _settings(request, db)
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
    """Whether a client is set and where it came from. Never the secret or the API key."""
    base = request.app.state.settings
    current = google_config.effective(db, request.app.state.cipher, base)
    result = google_oauth.status(db, teacher.teacher_id)
    result["configured"] = current.settings.google_configured
    result["pickerConfigured"] = current.settings.google_picker_configured
    result["source"] = current.source
    result["unreadable"] = current.unreadable
    result["redirectUri"] = current.settings.google_redirect_uri if current.settings.google_configured else None
    result["defaultRedirectUri"] = google_config.default_redirect_uri(base)
    return result


@router.post("/config")
def save_config(
    body: GoogleConfigIn, request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)
) -> dict[str, Any]:
    values = google_config.validate(body.clientId, body.clientSecret, body.redirectUri, body.pickerApiKey, body.projectNumber)
    google_config.save(db, request.app.state.cipher, request.app.state.settings, values, now(request))
    return status(request, teacher, db)


@router.delete("/config", status_code=204)
def clear_config(request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> None:
    google_config.clear(db, request.app.state.settings)


@router.get("/picker-config")
def picker_config(request: Request, teacher: TeacherSession = Depends(require_teacher), db: Session = Depends(get_db)) -> dict[str, str]:
    """What Google's file chooser needs in the browser. The access token is short-lived and
    limited to drive.file; the refresh token never leaves the server."""
    settings = _settings(request, db)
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
    settings = _settings(request, db)
    access_token = google_oauth.access_token_for(db, request.app.state.cipher, settings, teacher.teacher_id)
    title = google_oauth.fetch_spreadsheet_title(access_token, body.spreadsheetId)
    return {"title": title}
