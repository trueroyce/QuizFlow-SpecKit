"""Teacher and member identities. See specs/_shared/plan.md, sections on credentials and joining."""
from __future__ import annotations

import base64
import hashlib
import math
import secrets
import threading
import uuid
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import ApiError
from app.models import Activity, Group, MemberSession, TeacherSession

# Allowed characters leave out 0 O 1 I L, which are easy to confuse on a projector.
CODE_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
ACTIVITY_CODE_LENGTH = 6
GROUP_PASSWORD_LENGTH = 12
SESSION_IDLE = timedelta(hours=8)
SESSION_ABSOLUTE = timedelta(hours=24)
LAST_SEEN_RESOLUTION = timedelta(seconds=60)
JOIN_FAILURE_LIMIT = 10
JOIN_OPTIONS_LIMIT = 60
WINDOW_SECONDS = 60
TEACHER_ID = uuid.uuid5(uuid.NAMESPACE_URL, "quizflow:teacher")
TEACHER_COOKIE = "qf_teacher"
MEMBER_COOKIE = "qf_member"
JOIN_INVALID_MESSAGE = "活動或組別資訊不正確。"

_hasher = PasswordHasher()
_dummy_hash = _hasher.hash(secrets.token_urlsafe(16))


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def random_code(length: int) -> str:
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(length))


def normalize_code(value: str) -> str:
    """Trim and upper-case typed codes. Only used for activity codes and group passwords."""
    return value.strip().upper()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def password_matches(verifier: str, password: str) -> bool:
    try:
        return _hasher.verify(verifier, password)
    except (VerificationError, InvalidHashError):
        return False


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class DisplayCipher:
    """Encrypted copy of group passwords, readable only for the owner's join information."""

    def __init__(self, secret_key: str) -> None:
        key = base64.urlsafe_b64encode(hashlib.sha256(secret_key.encode("utf-8")).digest())
        self._fernet = Fernet(key)

    def encrypt(self, text: str) -> bytes:
        return self._fernet.encrypt(text.encode("utf-8"))

    def decrypt(self, token: bytes) -> str:
        try:
            return self._fernet.decrypt(bytes(token)).decode("utf-8")
        except InvalidToken as error:
            raise ApiError(503, "TEMPORARILY_UNAVAILABLE", "分發資訊無法讀取，請確認伺服器金鑰。", retryable=False) from error


class RollingLimiter:
    """Blocks a key for a fixed period once it reaches the limit inside a rolling window."""

    def __init__(self, limit: int, clock: Callable[[], datetime], window_seconds: int = WINDOW_SECONDS) -> None:
        self._limit = limit
        self._clock = clock
        self._window = timedelta(seconds=window_seconds)
        self._events: dict[object, deque[datetime]] = {}
        self._blocked_until: dict[object, datetime] = {}
        self._lock = threading.Lock()

    def check(self, key: object) -> None:
        now = self._clock()
        with self._lock:
            until = self._blocked_until.get(key)
            if until is None:
                return
            if now < until:
                retry = max(1, math.ceil((until - now).total_seconds()))
                raise ApiError(
                    429, "RATE_LIMITED", "嘗試次數過多，請稍後再試。", retryable=True, headers={"Retry-After": str(retry)}
                )
            del self._blocked_until[key]
            self._events.pop(key, None)

    def record(self, key: object) -> None:
        now = self._clock()
        with self._lock:
            events = self._events.setdefault(key, deque())
            while events and now - events[0] >= self._window:
                events.popleft()
            events.append(now)
            if len(events) >= self._limit:
                self._blocked_until[key] = now + self._window


@dataclass
class Limiters:
    join: RollingLimiter
    teacher: RollingLimiter
    join_options: RollingLimiter

    @classmethod
    def create(cls, clock: Callable[[], datetime]) -> "Limiters":
        return cls(
            join=RollingLimiter(JOIN_FAILURE_LIMIT, clock),
            teacher=RollingLimiter(JOIN_FAILURE_LIMIT, clock),
            join_options=RollingLimiter(JOIN_OPTIONS_LIMIT, clock),
        )


@dataclass(frozen=True)
class NewSession:
    token: str
    expires_at: datetime


def _session_values(now: datetime) -> tuple[str, dict]:
    token = secrets.token_urlsafe(32)
    return token, {
        "token_hash": token_hash(token),
        "created_at": now,
        "last_seen": now,
        "expires_at": now + SESSION_ABSOLUTE,
    }


def login_teacher(db: Session, verifier: str, password: str, source: str, limiters: Limiters, now: datetime) -> str:
    key = ("teacher", source)
    limiters.teacher.check(key)
    if not password_matches(verifier, password):
        limiters.teacher.record(key)
        raise ApiError(401, "SESSION_REQUIRED", "教師密碼不正確。")
    token, values = _session_values(now)
    db.add(TeacherSession(id=uuid.uuid4(), teacher_id=TEACHER_ID, **values))
    db.commit()
    return token


def _resolve(db: Session, model, token: str | None, now: datetime):
    if not token:
        raise ApiError(401, "SESSION_REQUIRED", "請先登入或加入活動。")
    row = db.execute(select(model).where(model.token_hash == token_hash(token))).scalar_one_or_none()
    if row is None or row.revoked_at is not None:
        raise ApiError(401, "SESSION_REQUIRED", "請先登入或加入活動。")
    if now >= row.expires_at or now - row.last_seen >= SESSION_IDLE:
        raise ApiError(401, "SESSION_EXPIRED", "工作階段已過期，請重新驗證。")
    if now - row.last_seen >= LAST_SEEN_RESOLUTION:
        row.last_seen = now
        db.commit()
    return row


def current_teacher(db: Session, token: str | None, now: datetime) -> TeacherSession:
    return _resolve(db, TeacherSession, token, now)


def current_member(db: Session, token: str | None, now: datetime) -> MemberSession:
    return _resolve(db, MemberSession, token, now)


def revoke(db: Session, row, now: datetime) -> None:
    row.revoked_at = now
    db.commit()


def join_activity(
    db: Session,
    code: str,
    group_id: str,
    password: str,
    source: str,
    limiters: Limiters,
    now: datetime,
    after_password_verified: Callable[[], None],
) -> tuple[str, MemberSession]:
    code = normalize_code(code)
    password = normalize_code(password)
    key = (code, group_id, source)
    limiters.join.check(key)

    candidate = _find_group(db, code, group_id)
    verifier = candidate.password_verifier if candidate else _dummy_hash
    version = candidate.password_version if candidate else None
    activity_id = candidate.activity_id if candidate else None
    verified_group_id = candidate.id if candidate else None
    db.rollback()  # no transaction stays open during the slow hash

    if not password_matches(verifier, password) or verified_group_id is None:
        limiters.join.record(key)
        raise ApiError(401, "JOIN_INVALID", JOIN_INVALID_MESSAGE)
    after_password_verified()

    activity = db.execute(select(Activity).where(Activity.id == activity_id).with_for_update()).scalar_one()
    group = db.get(Group, verified_group_id)
    if activity.state == "ENDED":
        db.rollback()
        raise ApiError(409, "ACTIVITY_ENDED", "活動已結束，無法加入。")
    if group is None or group.password_version != version:
        db.rollback()
        raise ApiError(401, "JOIN_INVALID", JOIN_INVALID_MESSAGE)
    token, values = _session_values(now)
    member = MemberSession(id=uuid.uuid4(), activity_id=activity.id, group_id=group.id, **values)
    db.add(member)
    db.commit()
    return token, member


def _find_group(db: Session, code: str, group_id: str) -> Group | None:
    try:
        parsed = uuid.UUID(group_id)
    except ValueError:
        return None
    return db.execute(
        select(Group).join(Activity, Group.activity_id == Activity.id).where(Activity.activity_code == code, Group.id == parsed)
    ).scalar_one_or_none()
