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
    google_client_id: str | None = None
    google_client_secret: str | None = None
    google_redirect_uri: str | None = None
    google_picker_api_key: str | None = None
    google_project_number: str | None = None
    # Bonus BF-03: base URL phones on the same network can open, e.g. http://192.168.1.5:8000.
    # Empty means only this computer can use the join link, so no QR code is offered.
    join_base_url: str | None = None

    @property
    def google_configured(self) -> bool:
        """True once a teacher has supplied their own Google Cloud OAuth client.

        Unset by default: no OAuth client is created or requested on their behalf.
        See common/SHEETS-FEASIBILITY.md — real login stays NOT_RUN until this is set.
        """
        return bool(self.google_client_id and self.google_client_secret and self.google_redirect_uri)

    @property
    def google_picker_configured(self) -> bool:
        """The file chooser needs a browser API key and the project number as well."""
        return bool(self.google_configured and self.google_picker_api_key and self.google_project_number)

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
            # Optional: a teacher's own Google Cloud OAuth web-client, created outside this
            # repo. Empty means the Google-linking endpoints answer NOT_CONFIGURED instead
            # of starting a login — see docs/GOOGLE-SHEETS-SETUP.md.
            google_client_id=os.environ.get("QUIZFLOW_GOOGLE_CLIENT_ID") or None,
            google_client_secret=os.environ.get("QUIZFLOW_GOOGLE_CLIENT_SECRET") or None,
            google_redirect_uri=os.environ.get("QUIZFLOW_GOOGLE_REDIRECT_URI") or None,
            google_picker_api_key=os.environ.get("QUIZFLOW_GOOGLE_PICKER_API_KEY") or None,
            google_project_number=os.environ.get("QUIZFLOW_GOOGLE_PROJECT_NUMBER") or None,
            join_base_url=(os.environ.get("QUIZFLOW_JOIN_BASE_URL") or "").rstrip("/") or None,
        )
