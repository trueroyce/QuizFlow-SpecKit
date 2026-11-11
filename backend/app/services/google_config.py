"""Where the Google OAuth client comes from: environment variables, or the teacher page.

Order: when the environment supplies a complete OAuth client (client ID, secret and
redirect URI), it is used as a whole, Picker values included, and the stored row is
ignored. Otherwise the row typed into the teacher page is used. The two sources are
never mixed field by field, so the Picker key always belongs to the same client.

The client secret and the Picker API key are encrypted with DisplayCipher before they
are stored and are never returned by any endpoint or written to a log.
"""
from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, replace
from datetime import datetime

from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import ApiError
from app.models import GoogleAccount, GoogleClientConfig
from app.services.auth import TEACHER_ID

SOURCE_ENVIRONMENT = "environment"
SOURCE_WEB = "web"
CALLBACK_PATH = "/api/teacher/google/callback"
CLIENT_ID_SUFFIX = ".apps.googleusercontent.com"
MAX_CLIENT_ID = 200
MAX_SECRET = 200
MAX_API_KEY = 200
MAX_REDIRECT_URI = 500
MAX_PROJECT_NUMBER = 30
# Single-teacher app: the OAuth callback also stores its grant under this constant.
OWNER = TEACHER_ID
_PRINTABLE_TOKEN = re.compile(r"^[\x21-\x7e]+$")

UNREADABLE = ApiError(503, "GOOGLE_CONFIG_UNREADABLE", "已儲存的 Google 設定無法解密（伺服器金鑰可能已變更），請清除後重新填寫。")


@dataclass(frozen=True)
class Effective:
    settings: Settings
    source: str | None
    unreadable: bool = False


def default_redirect_uri(settings: Settings) -> str:
    return f"{settings.allowed_origins[0]}{CALLBACK_PATH}"


def _env_configured(settings: Settings) -> bool:
    return settings.google_configured


def effective(db: Session, cipher, settings: Settings) -> Effective:
    """The Google client actually in use. Never raises for an unreadable row; see `settings_for`."""
    if _env_configured(settings):
        return Effective(settings, SOURCE_ENVIRONMENT)
    row = db.get(GoogleClientConfig, OWNER)
    blank = replace(
        settings,
        google_client_id=None,
        google_client_secret=None,
        google_redirect_uri=None,
        google_picker_api_key=None,
        google_project_number=None,
    )
    if row is None:
        return Effective(blank, None)
    try:
        secret = cipher.decrypt(row.encrypted_client_secret)
        api_key = cipher.decrypt(row.encrypted_picker_api_key) if row.encrypted_picker_api_key else None
    except ApiError:
        return Effective(blank, SOURCE_WEB, unreadable=True)
    merged = replace(
        blank,
        google_client_id=row.client_id,
        google_client_secret=secret,
        google_redirect_uri=row.redirect_uri or default_redirect_uri(settings),
        google_picker_api_key=api_key,
        google_project_number=row.project_number,
    )
    return Effective(merged, SOURCE_WEB)


def settings_for(db: Session, cipher, settings: Settings) -> Settings:
    """Settings with the effective Google client filled in, for the OAuth and Picker calls."""
    result = effective(db, cipher, settings)
    if result.unreadable:
        raise UNREADABLE
    return result.settings


def _clean(value: str | None) -> str:
    return (value or "").strip()


def _invalid(field: str, message: str) -> ApiError:
    return ApiError(422, "INVALID_REQUEST", message, details={"field": field})


def validate(
    client_id: str | None,
    client_secret: str | None,
    redirect_uri: str | None,
    picker_api_key: str | None,
    project_number: str | None,
) -> dict[str, str | None]:
    values = {
        "clientId": _clean(client_id),
        "clientSecret": _clean(client_secret),
        "redirectUri": _clean(redirect_uri),
        "pickerApiKey": _clean(picker_api_key),
        "projectNumber": _clean(project_number),
    }
    cid = values["clientId"]
    if not cid:
        raise _invalid("clientId", "請填寫用戶端 ID。")
    if len(cid) > MAX_CLIENT_ID or not cid.endswith(CLIENT_ID_SUFFIX) or not _PRINTABLE_TOKEN.match(cid):
        raise _invalid("clientId", f"用戶端 ID 格式不正確，應以 {CLIENT_ID_SUFFIX} 結尾。")
    secret = values["clientSecret"]
    if not secret:
        raise _invalid("clientSecret", "請填寫用戶端密鑰。")
    if len(secret) > MAX_SECRET or not _PRINTABLE_TOKEN.match(secret):
        raise _invalid("clientSecret", "用戶端密鑰格式不正確。")
    uri = values["redirectUri"]
    if uri and (len(uri) > MAX_REDIRECT_URI or not re.match(r"^https?://[^\s]+$", uri)):
        raise _invalid("redirectUri", "重新導向網址必須是 http:// 或 https:// 開頭的完整網址。")
    key = values["pickerApiKey"]
    if key and (len(key) > MAX_API_KEY or not _PRINTABLE_TOKEN.match(key)):
        raise _invalid("pickerApiKey", "Picker API 金鑰格式不正確。")
    number = values["projectNumber"]
    if number and (len(number) > MAX_PROJECT_NUMBER or not number.isascii() or not number.isdigit()):
        raise _invalid("projectNumber", "專案編號只能是數字（不是專案 ID）。")
    if bool(key) != bool(number):
        raise _invalid("pickerApiKey" if not key else "projectNumber", "選檔器需要 API 金鑰與專案編號兩者一起填寫，或兩者都不填。")
    return {name: (value or None) for name, value in values.items()}


def save(db: Session, cipher, settings: Settings, values: dict[str, str | None], now: datetime) -> None:
    if _env_configured(settings):
        raise ApiError(409, "GOOGLE_CONFIG_FROM_ENVIRONMENT", "目前使用環境變數中的 Google 設定；要改用網頁設定，請先移除那些環境變數並重新啟動。")
    owner = OWNER
    row = db.get(GoogleClientConfig, owner)
    if row is not None and row.client_id != values["clientId"]:
        # A refresh token belongs to the client that issued it; keep no grant from the old client.
        _drop_account(db, owner)
    if row is None:
        row = GoogleClientConfig(teacher_id=owner)
        db.add(row)
    row.client_id = values["clientId"]
    row.encrypted_client_secret = cipher.encrypt(values["clientSecret"])
    row.redirect_uri = values["redirectUri"]
    row.encrypted_picker_api_key = cipher.encrypt(values["pickerApiKey"]) if values["pickerApiKey"] else None
    row.project_number = values["projectNumber"]
    row.updated_at = now
    db.commit()


def clear(db: Session, settings: Settings) -> None:
    """Removes the stored row. The linked account goes too, unless the environment client is in use."""
    owner = OWNER
    row = db.get(GoogleClientConfig, owner)
    if row is None:
        return
    db.delete(row)
    if not _env_configured(settings):
        _drop_account(db, owner)
    db.commit()


def _drop_account(db: Session, owner: uuid.UUID) -> None:
    account = db.get(GoogleAccount, owner)
    if account is not None:
        db.delete(account)
