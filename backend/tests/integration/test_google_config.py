"""Google OAuth client entered on the teacher page (app/services/google_config.py).

No request reaches Google here. These tests prove storage, precedence, validation and
that no endpoint ever hands back the client secret or the Picker API key. Whether a
client typed into the page can really log in to Google is still for the teacher to try.
"""
from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from sqlalchemy import text

from app.config import Settings
from app.main import create_app
from app.services import google_oauth
from tests.builders import login_teacher
from tests.conftest import ORIGIN

WEB_CLIENT = {
    "clientId": "web-client-123.apps.googleusercontent.com",
    "clientSecret": "web-secret-should-never-come-back",
    "pickerApiKey": "web-browser-key-should-never-come-back-from-status",
    "projectNumber": "987654321",
}
ENV_CLIENT = {
    "google_client_id": "env-client.apps.googleusercontent.com",
    "google_client_secret": "env-secret",
    "google_redirect_uri": "http://127.0.0.1:8000/api/teacher/google/callback",
}
CONFIG = "/api/teacher/google/config"
STATUS = "/api/teacher/google/status"


def _no_secret_in(body) -> None:
    dumped = str(body)
    assert WEB_CLIENT["clientSecret"] not in dumped
    assert WEB_CLIENT["pickerApiKey"] not in dumped


def test_saving_requires_a_teacher_session_and_the_csrf_header(clients):
    assert clients("anonymous").post(CONFIG, json=WEB_CLIENT).status_code == 401
    assert clients("anonymous").delete(CONFIG).status_code == 401
    teacher = login_teacher(clients)
    assert teacher.post(CONFIG, json=WEB_CLIENT, headers={"X-QuizFlow-CSRF": ""}).status_code == 403
    assert teacher.delete(CONFIG, headers={"Origin": "http://evil.example"}).status_code == 403
    assert teacher.get(STATUS).json()["configured"] is False


def test_saved_client_is_reported_without_the_secret_or_key(clients):
    teacher = login_teacher(clients)
    before = teacher.get(STATUS).json()
    assert before["configured"] is False and before["source"] is None
    assert before["defaultRedirectUri"] == f"{ORIGIN}/api/teacher/google/callback"

    saved = teacher.post(CONFIG, json=WEB_CLIENT)
    assert saved.status_code == 200, saved.text
    _no_secret_in(saved.json())
    status = teacher.get(STATUS)
    _no_secret_in(status.text)
    body = status.json()
    assert body["configured"] is True and body["pickerConfigured"] is True
    assert body["source"] == "web"
    assert body["redirectUri"] == f"{ORIGIN}/api/teacher/google/callback"


def test_secret_and_key_are_not_stored_as_plain_text(clients, session):
    teacher = login_teacher(clients)
    assert teacher.post(CONFIG, json=WEB_CLIENT).status_code == 200
    row = session.execute(text("SELECT * FROM google_client_configs")).mappings().one()
    stored = b"".join(bytes(v) for v in (row["encrypted_client_secret"], row["encrypted_picker_api_key"]))
    assert WEB_CLIENT["clientSecret"].encode() not in stored
    assert WEB_CLIENT["pickerApiKey"].encode() not in stored
    assert all(WEB_CLIENT["clientSecret"] not in str(v) for v in row.values())
    assert row["client_id"] == WEB_CLIENT["clientId"] and row["project_number"] == "987654321"


def test_authorize_uses_the_client_saved_on_the_page(clients):
    teacher = login_teacher(clients)
    assert teacher.get("/api/teacher/google/authorize").json()["error"]["code"] == "GOOGLE_NOT_CONFIGURED"
    teacher.post(CONFIG, json={**WEB_CLIENT, "redirectUri": "  http://127.0.0.1:8000/api/teacher/google/callback  "})
    query = parse_qs(urlparse(teacher.get("/api/teacher/google/authorize").json()["authorizeUrl"]).query)
    assert query["client_id"] == [WEB_CLIENT["clientId"]]
    assert query["redirect_uri"] == ["http://127.0.0.1:8000/api/teacher/google/callback"]


def test_picker_config_hands_out_the_saved_key_only_with_a_token(monkeypatch, clients):
    teacher = login_teacher(clients)
    teacher.post(CONFIG, json=WEB_CLIENT)
    assert teacher.get("/api/teacher/google/picker-config").json()["error"]["code"] == "GOOGLE_NOT_CONNECTED"
    seen = {}

    def fake_token(db, cipher, settings, teacher_id):
        seen["secret"] = settings.google_client_secret
        return "short-lived"

    monkeypatch.setattr(google_oauth, "access_token_for", fake_token)
    body = teacher.get("/api/teacher/google/picker-config").json()
    assert body == {"apiKey": WEB_CLIENT["pickerApiKey"], "appId": "987654321", "accessToken": "short-lived"}
    assert seen["secret"] == WEB_CLIENT["clientSecret"]  # decrypted on the server, used only there


def test_environment_client_wins_over_the_saved_one(clients, settings, clients_factory):
    teacher = login_teacher(clients)
    assert teacher.post(CONFIG, json=WEB_CLIENT).status_code == 200
    env_app = create_app(Settings(**{**settings.__dict__, **ENV_CLIENT}))  # same database
    env_teacher = login_teacher(clients_factory(env_app))
    status = env_teacher.get(STATUS).json()
    assert status["source"] == "environment" and status["configured"] is True
    assert status["pickerConfigured"] is False  # never mixed: the saved Picker key is not borrowed
    query = parse_qs(urlparse(env_teacher.get("/api/teacher/google/authorize").json()["authorizeUrl"]).query)
    assert query["client_id"] == [ENV_CLIENT["google_client_id"]]
    rejected = env_teacher.post(CONFIG, json=WEB_CLIENT)
    assert rejected.status_code == 409
    assert rejected.json()["error"]["code"] == "GOOGLE_CONFIG_FROM_ENVIRONMENT"


def test_clearing_returns_to_not_configured_and_drops_the_link(clients, session):
    teacher = login_teacher(clients)
    teacher.post(CONFIG, json=WEB_CLIENT)
    session.execute(
        text(
            "INSERT INTO google_accounts (teacher_id, google_email, scope, encrypted_refresh_token, connected_at, updated_at) "
            "SELECT teacher_id, 't@example.com', 'drive.file', '\\x00', now(), now() FROM google_client_configs"
        )
    )
    session.commit()
    assert teacher.get(STATUS).json()["connected"] is True
    assert teacher.delete(CONFIG).status_code == 204
    body = teacher.get(STATUS).json()
    assert body["configured"] is False and body["source"] is None and body["connected"] is False
    assert teacher.delete(CONFIG).status_code == 204  # clearing twice is harmless


def test_changing_the_client_id_drops_a_grant_from_the_old_client(clients, session):
    teacher = login_teacher(clients)
    teacher.post(CONFIG, json=WEB_CLIENT)
    session.execute(
        text(
            "INSERT INTO google_accounts (teacher_id, google_email, scope, encrypted_refresh_token, connected_at, updated_at) "
            "SELECT teacher_id, 't@example.com', 'drive.file', '\\x00', now(), now() FROM google_client_configs"
        )
    )
    session.commit()
    teacher.post(CONFIG, json={**WEB_CLIENT, "pickerApiKey": "other-key"})  # same client: link kept
    assert teacher.get(STATUS).json()["connected"] is True
    teacher.post(CONFIG, json={**WEB_CLIENT, "clientId": "another.apps.googleusercontent.com"})
    assert teacher.get(STATUS).json()["connected"] is False


def test_input_is_trimmed_and_validated(clients):
    teacher = login_teacher(clients)
    cases = [
        ({"clientId": "not-a-google-client"}, "clientId"),
        ({"clientId": "   "}, "clientId"),
        ({"clientSecret": ""}, "clientSecret"),
        ({"projectNumber": "my-project-id"}, "projectNumber"),
        ({"projectNumber": "１２３"}, "projectNumber"),
        ({"pickerApiKey": ""}, "pickerApiKey"),
        ({"redirectUri": "javascript:alert(1)"}, "redirectUri"),
        ({"clientId": "x" * 300 + ".apps.googleusercontent.com"}, "clientId"),
    ]
    for change, field in cases:
        response = teacher.post(CONFIG, json={**WEB_CLIENT, **change})
        assert response.status_code == 422, change
        assert response.json()["error"]["details"]["field"] == field, change
    assert teacher.get(STATUS).json()["configured"] is False
    ok = teacher.post(CONFIG, json={k: f"  {v}\n" for k, v in WEB_CLIENT.items()})
    assert ok.status_code == 200, ok.text
    assert teacher.post(CONFIG, json={"clientId": WEB_CLIENT["clientId"], "clientSecret": "s"}).json()["pickerConfigured"] is False


def test_an_unreadable_saved_client_can_still_be_cleared(clients, settings, clients_factory):
    teacher = login_teacher(clients)
    teacher.post(CONFIG, json=WEB_CLIENT)
    rotated = login_teacher(clients_factory(create_app(Settings(**{**settings.__dict__, "secret_key": "r" * 48}))))
    body = rotated.get(STATUS).json()
    assert body["configured"] is False and body["source"] == "web" and body["unreadable"] is True
    assert rotated.get("/api/teacher/google/authorize").json()["error"]["code"] == "GOOGLE_CONFIG_UNREADABLE"
    assert rotated.delete(CONFIG).status_code == 204
    assert rotated.get(STATUS).json()["source"] is None
