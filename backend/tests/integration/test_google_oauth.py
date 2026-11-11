"""Native Sheets path, step 1: the OAuth login itself (app/services/google_oauth.py).

Google's own endpoints are stubbed — these tests prove QuizFlow's state handling,
storage and error contract, not that a real Google account can log in. GS-F01 (real
account, real spreadsheet) stays NOT_RUN until a teacher supplies real Cloud OAuth
credentials and clicks through consent by hand; see docs/GOOGLE-SHEETS-SETUP.md.
"""
from __future__ import annotations

from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from app.config import Settings
from app.main import create_app
from app.services import google_oauth
from tests.builders import login_teacher

FAKE_CLIENT = {
    "google_client_id": "fake-client-id.apps.googleusercontent.com",
    "google_client_secret": "fake-client-secret",
    "google_redirect_uri": "http://127.0.0.1:8000/api/teacher/google/callback",
}


@pytest.fixture
def configured_settings(settings: Settings) -> Settings:
    return Settings(**{**settings.__dict__, **FAKE_CLIENT})


@pytest.fixture
def configured_clients(configured_settings, clients_factory):
    return clients_factory(create_app(configured_settings))


def test_authorize_is_disabled_without_a_client(clients):
    teacher = login_teacher(clients)
    status = teacher.get("/api/teacher/google/status")
    assert status.status_code == 200
    # source/redirectUri fields were added with the teacher-page setup (test_google_config.py).
    assert {k: status.json()[k] for k in ("connected", "email", "configured", "pickerConfigured", "source")} == {
        "connected": False, "email": None, "configured": False, "pickerConfigured": False, "source": None
    }
    response = teacher.get("/api/teacher/google/authorize")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "GOOGLE_NOT_CONFIGURED"


def test_authorize_url_carries_a_one_time_state(configured_clients):
    teacher = login_teacher(configured_clients)
    response = teacher.get("/api/teacher/google/authorize")
    assert response.status_code == 200
    url = urlparse(response.json()["authorizeUrl"])
    assert url.netloc == "accounts.google.com"
    query = parse_qs(url.query)
    assert query["client_id"] == [FAKE_CLIENT["google_client_id"]]
    assert query["access_type"] == ["offline"]
    assert len(query["state"][0]) > 16


def test_callback_rejects_an_unknown_state(configured_clients):
    response = configured_clients("teacher").get(
        "/api/teacher/google/callback", params={"code": "irrelevant", "state": "never-issued"}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"].endswith("/teacher?google=error")


def test_callback_exchanges_code_and_stores_the_refresh_token(monkeypatch, configured_clients):
    teacher = login_teacher(configured_clients)
    state = parse_qs(urlparse(teacher.get("/api/teacher/google/authorize").json()["authorizeUrl"]).query)["state"][0]

    def fake_post(url, data, timeout):
        assert url == google_oauth.TOKEN_ENDPOINT
        assert data["grant_type"] == "authorization_code"
        assert data["code"] == "auth-code-123"
        return httpx.Response(200, json={"access_token": "at-1", "refresh_token": "rt-1", "scope": google_oauth.SCOPE})

    def fake_get(url, headers, timeout):
        assert url == google_oauth.USERINFO_ENDPOINT
        assert headers["Authorization"] == "Bearer at-1"
        return httpx.Response(200, json={"email": "teacher@example.com"})

    monkeypatch.setattr(google_oauth.httpx, "post", fake_post)
    monkeypatch.setattr(google_oauth.httpx, "get", fake_get)

    response = configured_clients("teacher").get(
        "/api/teacher/google/callback", params={"code": "auth-code-123", "state": state}, follow_redirects=False
    )
    assert response.status_code == 303
    assert response.headers["location"].endswith("/teacher?google=connected")

    status = teacher.get("/api/teacher/google/status")
    assert {k: status.json()[k] for k in ("connected", "email", "configured", "pickerConfigured", "source")} == {
        "connected": True, "email": "teacher@example.com", "configured": True, "pickerConfigured": False, "source": "environment"
    }
    assert FAKE_CLIENT["google_client_secret"] not in status.text

    # The one-time state cannot be replayed.
    replay = configured_clients("teacher").get(
        "/api/teacher/google/callback", params={"code": "auth-code-123", "state": state}, follow_redirects=False
    )
    assert replay.headers["location"].endswith("/teacher?google=error")

    disconnected = teacher.delete("/api/teacher/google/account")
    assert disconnected.status_code == 204
    assert teacher.get("/api/teacher/google/status").json()["connected"] is False


def test_check_spreadsheet_requires_a_connected_account(configured_clients):
    teacher = login_teacher(configured_clients)
    response = teacher.post("/api/teacher/google/check", json={"spreadsheetId": "does-not-matter"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "GOOGLE_NOT_CONNECTED"


def test_picker_config_needs_the_key_and_project_number(configured_clients):
    teacher = login_teacher(configured_clients)
    response = teacher.get("/api/teacher/google/picker-config")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "GOOGLE_NOT_CONFIGURED"


def test_picker_config_gives_a_short_lived_token_to_the_teacher_only(monkeypatch, configured_settings, clients_factory):
    settings = Settings(**{**configured_settings.__dict__, "google_picker_api_key": "browser-key", "google_project_number": "123456"})
    clients = clients_factory(create_app(settings))
    assert clients("stranger").get("/api/teacher/google/picker-config").status_code == 401
    teacher = login_teacher(clients)
    assert teacher.get("/api/teacher/google/picker-config").json()["error"]["code"] == "GOOGLE_NOT_CONNECTED"
    monkeypatch.setattr(google_oauth, "access_token_for", lambda db, cipher, settings, teacher_id: "short-lived")
    body = teacher.get("/api/teacher/google/picker-config").json()
    assert body == {"apiKey": "browser-key", "appId": "123456", "accessToken": "short-lived"}
    assert "refresh" not in str(body).lower() and FAKE_CLIENT["google_client_secret"] not in str(body)
