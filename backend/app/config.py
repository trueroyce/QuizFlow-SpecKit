"""Deployment settings. Secrets come from outside the repo; a missing value stops startup."""
from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_ORIGINS = ("http://127.0.0.1:5173", "http://localhost:5173")
MIN_SECRET_KEY_LENGTH = 32


class ConfigError(RuntimeError):
    """Names the variables that are wrong. Never includes their values."""


@dataclass(frozen=True)
class Settings:
    database_url: str
    secret_key: str
    teacher_password_verifier: str
    workbook_dir: str
    allowed_origins: tuple[str, ...] = DEFAULT_ORIGINS
    cookie_secure: bool = False
    static_dir: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        required = {
            name: os.environ.get(f"QUIZFLOW_{name}", "")
            for name in ("DATABASE_URL", "SECRET_KEY", "TEACHER_PASSWORD_VERIFIER", "WORKBOOK_DIR")
        }
        problems = [f"QUIZFLOW_{name} 未設定" for name, value in required.items() if not value]
        if required["SECRET_KEY"] and len(required["SECRET_KEY"]) < MIN_SECRET_KEY_LENGTH:
            problems.append(f"QUIZFLOW_SECRET_KEY 長度不足 {MIN_SECRET_KEY_LENGTH}")
        verifier = required["TEACHER_PASSWORD_VERIFIER"]
        if verifier and not verifier.startswith("$argon2id$"):
            problems.append("QUIZFLOW_TEACHER_PASSWORD_VERIFIER 不是 Argon2id verifier")
        if problems:
            raise ConfigError("；".join(problems))

        origins = os.environ.get("QUIZFLOW_ALLOWED_ORIGINS", "")
        return cls(
            database_url=required["DATABASE_URL"],
            secret_key=required["SECRET_KEY"],
            teacher_password_verifier=verifier,
            workbook_dir=required["WORKBOOK_DIR"],
            allowed_origins=tuple(o.strip() for o in origins.split(",") if o.strip()) or DEFAULT_ORIGINS,
            cookie_secure=os.environ.get("QUIZFLOW_COOKIE_SECURE", "false").lower() == "true",
            static_dir=os.environ.get("QUIZFLOW_STATIC_DIR") or None,
        )
