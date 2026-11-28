"""Regression coverage for terminal startup and first password persistence."""
from __future__ import annotations

import asyncio
import json

import uvicorn
from argon2 import PasswordHasher

from scripts.run_local import LocalServer, load_config, save_config


def test_first_password_is_not_persisted_before_server_ready(tmp_path):
    config, password = load_config(tmp_path, e2e=False, reset_password=False)
    saved = json.loads((tmp_path / "config.json").read_text(encoding="utf-8"))
    assert "teacher_verifier" not in saved
    assert saved["db_password"] == config["db_password"]
    assert password and PasswordHasher().verify(config["teacher_verifier"], password)

    save_config(tmp_path, config)
    reopened, announced = load_config(tmp_path, e2e=False, reset_password=False)
    assert announced is None
    assert PasswordHasher().verify(reopened["teacher_verifier"], password)


def test_unsuccessful_reset_leaves_old_password_in_place(tmp_path):
    original, password = load_config(tmp_path, e2e=False, reset_password=False)
    save_config(tmp_path, original)
    reset, new_password = load_config(tmp_path, e2e=False, reset_password=True)
    assert new_password != password
    saved = json.loads((tmp_path / "config.json").read_text(encoding="utf-8"))
    assert saved["teacher_verifier"] == original["teacher_verifier"]
    save_config(tmp_path, reset)
    reopened, announced = load_config(tmp_path, e2e=False, reset_password=False)
    assert announced is None
    assert new_password and PasswordHasher().verify(reopened["teacher_verifier"], new_password)


def test_ready_callback_runs_only_after_successful_socket_start(monkeypatch):
    async def fake_startup(self, sockets=None):
        self.started = sockets is not None

    monkeypatch.setattr(uvicorn.Server, "startup", fake_startup)
    observed = []
    server = LocalServer(uvicorn.Config(lambda: None), lambda: observed.append(server.started))
    asyncio.run(server.startup())
    assert observed == []
    asyncio.run(server.startup(sockets=[]))
    assert observed == [True]
