"""T004: shared rules from specs/_shared/contracts/api-contract.md."""
import secrets

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.api.router import api_router
from app.config import ConfigError, Settings
from app.errors import ApiError
from app.main import create_app

ORIGIN = "http://127.0.0.1:5173"
GOOD = {"Origin": ORIGIN, "X-QuizFlow-CSRF": "1", "Content-Type": "application/json"}


def settings() -> Settings:
    return Settings(
        database_url="postgresql+psycopg://test@127.0.0.1/none",
        secret_key=secrets.token_urlsafe(48),
        teacher_password_verifier="$argon2id$v=19$m=65536,t=3,p=4$placeholder$placeholder",
        workbook_dir="unused",
        allowed_origins=(ORIGIN,),
        cookie_secure=False,
    )


@pytest.fixture
def client():
    app = create_app(settings())
    probe = APIRouter()

    @probe.post("/api/_probe")
    def post_probe():
        return {"ok": True}

    @probe.get("/api/_boom")
    def boom():
        raise RuntimeError("SELECT secret FROM teachers")

    @probe.get("/api/_conflict")
    def conflict():
        raise ApiError(409, "ALREADY_SUBMITTED", "此題本組已提交。")

    app.include_router(probe)
    return TestClient(app, raise_server_exceptions=False)


def assert_envelope(response, status, code):
    assert response.status_code == status
    error = response.json()["error"]
    assert error["code"] == code
    assert error["message"]
    assert isinstance(error["retryable"], bool)
    assert error["correlationId"] == response.headers["X-Correlation-Id"]
    return error


def test_router_is_mounted_under_api():
    assert all(route.path.startswith("/api") for route in api_router.routes)


def test_health_is_available_and_reveals_no_settings(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_api_responses_are_not_cached(client):
    assert client.get("/api/health").headers["Cache-Control"] == "no-store"


def test_unknown_path_uses_error_contract(client):
    assert_envelope(client.get("/api/nope"), 404, "RESOURCE_NOT_FOUND")


def test_api_error_uses_error_contract(client):
    assert_envelope(client.get("/api/_conflict"), 409, "ALREADY_SUBMITTED")


def test_unhandled_error_does_not_leak_details(client):
    response = client.get("/api/_boom")
    error = assert_envelope(response, 503, "TEMPORARILY_UNAVAILABLE")
    assert error["retryable"] is True
    assert "SELECT" not in response.text and "secret" not in response.text


@pytest.mark.parametrize(
    "headers",
    [
        {"X-QuizFlow-CSRF": "1", "Content-Type": "application/json"},
        {"Origin": "https://evil.example", "X-QuizFlow-CSRF": "1", "Content-Type": "application/json"},
        {"Origin": ORIGIN, "Content-Type": "application/json"},
    ],
    ids=["missing-origin", "wrong-origin", "missing-csrf"],
)
def test_state_change_requires_origin_and_csrf(client, headers):
    assert_envelope(client.post("/api/_probe", headers=headers, content="{}"), 403, "FORBIDDEN")


def test_state_change_rejects_unexpected_content_type(client):
    headers = {**GOOD, "Content-Type": "text/plain"}
    assert_envelope(client.post("/api/_probe", headers=headers, content="x"), 400, "INVALID_REQUEST")


def test_state_change_succeeds_with_origin_and_csrf(client):
    response = client.post("/api/_probe", headers=GOOD, content="{}")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_missing_settings_refuse_to_start_and_name_only_the_variables(monkeypatch):
    for name in ("DATABASE_URL", "SECRET_KEY", "TEACHER_PASSWORD_VERIFIER", "WORKBOOK_DIR"):
        monkeypatch.delenv(f"QUIZFLOW_{name}", raising=False)
    with pytest.raises(ConfigError) as caught:
        create_app()
    assert "QUIZFLOW_SECRET_KEY" in str(caught.value)


def test_short_secret_key_is_rejected_without_echoing_it(monkeypatch):
    monkeypatch.setenv("QUIZFLOW_DATABASE_URL", "postgresql+psycopg://x@127.0.0.1/x")
    monkeypatch.setenv("QUIZFLOW_SECRET_KEY", "tooshort-value")
    monkeypatch.setenv("QUIZFLOW_TEACHER_PASSWORD_VERIFIER", "$argon2id$x")
    monkeypatch.setenv("QUIZFLOW_WORKBOOK_DIR", "unused")
    with pytest.raises(ConfigError) as caught:
        Settings.from_env()
    assert "QUIZFLOW_SECRET_KEY" in str(caught.value)
    assert "tooshort-value" not in str(caught.value)


def test_verifier_must_be_argon2id(monkeypatch):
    monkeypatch.setenv("QUIZFLOW_DATABASE_URL", "postgresql+psycopg://x@127.0.0.1/x")
    monkeypatch.setenv("QUIZFLOW_SECRET_KEY", secrets.token_urlsafe(48))
    monkeypatch.setenv("QUIZFLOW_TEACHER_PASSWORD_VERIFIER", "plain-text-password")
    monkeypatch.setenv("QUIZFLOW_WORKBOOK_DIR", "unused")
    with pytest.raises(ConfigError) as caught:
        Settings.from_env()
    assert "QUIZFLOW_TEACHER_PASSWORD_VERIFIER" in str(caught.value)
    assert "plain-text-password" not in str(caught.value)
