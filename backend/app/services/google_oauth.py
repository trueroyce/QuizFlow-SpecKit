"""Native Google Sheets path, step 1: the OAuth login itself.

This module gets a teacher from "not connected" to "we hold a refresh token for their
account", and checks that the stored grant can write (answers are written back to the
original sheet since 2026-11-17; Drive and Sheets calls themselves live in
sheets_adapter). Per common/SHEETS-FEASIBILITY.md section 3, scope stays the per-file
``drive.file`` grant, tokens are encrypted at rest, and nothing here is reachable
unless the teacher has supplied their own Google Cloud OAuth web-client — see
docs/GOOGLE-SHEETS-SETUP.md. We never create that client or request access on their
behalf.
"""
from __future__ import annotations

import secrets
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlencode

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import ApiError
from app.models import GoogleAccount

AUTHORIZE_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
USERINFO_ENDPOINT = "https://www.googleapis.com/oauth2/v3/userinfo"
SPREADSHEETS_ENDPOINT = "https://sheets.googleapis.com/v4/spreadsheets"
# Per-file grant only (Google's recommended minimal scope for picker-selected files),
# plus the two read-only identity scopes needed to show which account is linked.
SCOPE = "https://www.googleapis.com/auth/drive.file openid email"
STATE_TTL = timedelta(minutes=10)
HTTP_TIMEOUT = 10.0

NOT_CONFIGURED = ApiError(
    503,
    "GOOGLE_NOT_CONFIGURED",
    "尚未設定 Google OAuth 用戶端，請先完成 docs/GOOGLE-SHEETS-SETUP.md 的一次性設定。",
)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class _PendingState:
    issued_at: datetime


class StateStore:
    """One-time CSRF tokens for the OAuth round trip. In-memory: fine for a single
    local dev process: if the process restarts mid-login the teacher just retries.
    """

    def __init__(self, clock=utcnow) -> None:
        self._clock = clock
        self._pending: dict[str, _PendingState] = {}
        self._lock = threading.Lock()

    def issue(self) -> str:
        token = secrets.token_urlsafe(24)
        with self._lock:
            self._pending[token] = _PendingState(self._clock())
        return token

    def consume(self, token: str | None) -> None:
        now = self._clock()
        with self._lock:
            pending = self._pending.pop(token or "", None)
            # Prune while we're here so a long-idle dev server doesn't accumulate junk.
            self._pending = {k: v for k, v in self._pending.items() if now - v.issued_at < STATE_TTL}
        if pending is None or now - pending.issued_at >= STATE_TTL:
            raise ApiError(400, "GOOGLE_STATE_INVALID", "Google 登入連結已過期或重複使用，請重新連結。")


def require_configured(settings: Settings) -> None:
    if not settings.google_configured:
        raise NOT_CONFIGURED


def build_authorize_url(settings: Settings, state: str) -> str:
    require_configured(settings)
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": SCOPE,
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"{AUTHORIZE_ENDPOINT}?{urlencode(params)}"


def _token_request(settings: Settings, **extra: str) -> dict[str, Any]:
    data = {
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        **extra,
    }
    try:
        response = httpx.post(TOKEN_ENDPOINT, data=data, timeout=HTTP_TIMEOUT)
    except httpx.HTTPError as error:
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "無法連線到 Google，請稍後再試。", retryable=True) from error
    if response.status_code != 200:
        # Google's error body may echo the auth code; never log or return it verbatim.
        raise ApiError(502, "GOOGLE_TOKEN_REJECTED", "Google 拒絕了這次授權交換，請重新連結。")
    return response.json()


def exchange_code(settings: Settings, code: str) -> dict[str, Any]:
    require_configured(settings)
    return _token_request(
        settings,
        code=code,
        grant_type="authorization_code",
        redirect_uri=settings.google_redirect_uri,
    )


def refresh_access_token(settings: Settings, refresh_token: str) -> str:
    require_configured(settings)
    tokens = _token_request(settings, refresh_token=refresh_token, grant_type="refresh_token")
    access_token = tokens.get("access_token")
    if not access_token:
        raise ApiError(502, "GOOGLE_TOKEN_REJECTED", "Google 沒有回傳可用的存取權杖。")
    return access_token


def fetch_email(access_token: str) -> str | None:
    try:
        response = httpx.get(
            USERINFO_ENDPOINT, headers={"Authorization": f"Bearer {access_token}"}, timeout=HTTP_TIMEOUT
        )
    except httpx.HTTPError:
        return None
    if response.status_code != 200:
        return None
    return response.json().get("email")


def store_account(db: Session, cipher, teacher_id: uuid.UUID, tokens: dict[str, Any], now: datetime) -> GoogleAccount:
    refresh_token = tokens.get("refresh_token")
    if not refresh_token:
        # Google omits this when the teacher has already granted consent once before
        # and we didn't force a fresh one; prompt=consent above is meant to prevent
        # that, but fail loudly rather than silently keep a stale/absent token.
        raise ApiError(502, "GOOGLE_TOKEN_REJECTED", "Google 沒有回傳 refresh token，請在 Google 帳號移除既有授權後重試。")
    email = fetch_email(tokens.get("access_token", ""))
    encrypted = cipher.encrypt(refresh_token)
    account = db.get(GoogleAccount, teacher_id)
    if account is None:
        account = GoogleAccount(teacher_id=teacher_id, connected_at=now)
        db.add(account)
    account.google_email = email
    account.scope = tokens.get("scope", SCOPE)
    account.encrypted_refresh_token = encrypted
    account.updated_at = now
    db.commit()
    return account


def status(db: Session, teacher_id: uuid.UUID) -> dict[str, Any]:
    account = db.get(GoogleAccount, teacher_id)
    if account is None:
        return {"connected": False, "email": None}
    return {"connected": True, "email": account.google_email}


def disconnect(db: Session, teacher_id: uuid.UUID) -> None:
    account = db.get(GoogleAccount, teacher_id)
    if account is not None:
        db.delete(account)
        db.commit()


# Any of these lets the app write a sheet the teacher picked (drive.file covers picker-chosen files).
WRITE_SCOPES = frozenset(
    {
        "https://www.googleapis.com/auth/drive.file",
        "https://www.googleapis.com/auth/drive",
        "https://www.googleapis.com/auth/spreadsheets",
    }
)


def require_write_access(db: Session, teacher_id: uuid.UUID) -> None:
    """Answers are written back to the teacher's original sheet (2026-11-17), so a grant that
    cannot write is refused up front, before any Google call, instead of failing later."""
    account = db.get(GoogleAccount, teacher_id)
    if account is None:
        raise ApiError(409, "GOOGLE_NOT_CONNECTED", "尚未連結 Google 帳號。")
    if not set((account.scope or "").split()) & WRITE_SCOPES:
        raise ApiError(
            403,
            "GOOGLE_SCOPE_INSUFFICIENT",
            "目前連結的 Google 帳號沒有寫入試算表的權限。請在「Google Sheets 連結」中斷連結後重新連結，並同意存取權限。",
        )


def access_token_for(db: Session, cipher, settings: Settings, teacher_id: uuid.UUID) -> str:
    """Mints a fresh access token from the stored refresh token. Used by the smoke-test
    endpoint below, and later by the real snapshot/copy/write steps in T077."""
    account = db.execute(select(GoogleAccount).where(GoogleAccount.teacher_id == teacher_id)).scalar_one_or_none()
    if account is None:
        raise ApiError(409, "GOOGLE_NOT_CONNECTED", "尚未連結 Google 帳號。")
    refresh_token = cipher.decrypt(account.encrypted_refresh_token)
    return refresh_access_token(settings, refresh_token)


def fetch_spreadsheet_title(access_token: str, spreadsheet_id: str) -> str:
    """Smoke test only: proves the stored token can actually read a sheet the teacher
    picked. Not the real import path — no copy, no snapshot, no fingerprint yet."""
    try:
        response = httpx.get(
            f"{SPREADSHEETS_ENDPOINT}/{spreadsheet_id}",
            params={"fields": "properties.title"},
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=HTTP_TIMEOUT,
        )
    except httpx.HTTPError as error:
        raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "無法連線到 Google Sheets API，請稍後再試。", retryable=True) from error
    if response.status_code == 404:
        raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到這份試算表，或目前帳號沒有存取權限。")
    if response.status_code != 200:
        raise ApiError(502, "GOOGLE_SHEETS_REJECTED", "Google Sheets API 拒絕了這次讀取。")
    return response.json().get("properties", {}).get("title", "")
