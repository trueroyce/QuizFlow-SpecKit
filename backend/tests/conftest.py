"""Shared test fixtures: a throwaway PostgreSQL cluster, never the system service.

The cluster lives in a temp folder, listens on 127.0.0.1 only and needs no account
or password. Each test gets its own database copied from a migrated template.
"""
from __future__ import annotations

import shutil
import socket
import subprocess
import tempfile
import uuid
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

BACKEND = Path(__file__).resolve().parents[1]
USER = "quizflow_test"
TEMPLATE = "quizflow_template"


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _url(port: int, database: str) -> str:
    return f"postgresql+psycopg://{USER}@127.0.0.1:{port}/{database}"


def alembic_config(url: str) -> Config:
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "migrations"))
    config.attributes["database_url"] = url
    return config


@pytest.fixture(scope="session")
def pg_port():
    for tool in ("initdb", "pg_ctl"):
        if shutil.which(tool) is None:
            pytest.fail(f"{tool} not found on PATH; real PostgreSQL is required, tests must not be skipped")
    root = Path(tempfile.mkdtemp(prefix="quizflow-pg-"))
    data = root / "data"
    port = _free_port()
    subprocess.run(
        ["initdb", "-D", str(data), "-U", USER, "--auth=trust", "-E", "UTF8", "--locale=C"],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    options = f"-p {port} -c listen_addresses=127.0.0.1 -c fsync=off"
    subprocess.run(
        ["pg_ctl", "-D", str(data), "-w", "-l", str(root / "server.log"), "-o", options, "start"],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        yield port
    finally:
        subprocess.run(
            ["pg_ctl", "-D", str(data), "-w", "-m", "fast", "stop"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        shutil.rmtree(root, ignore_errors=True)


def _admin(port: int, statement: str) -> None:
    engine = create_engine(_url(port, "postgres"), isolation_level="AUTOCOMMIT")
    try:
        with engine.connect() as connection:
            connection.execute(text(statement))
    finally:
        engine.dispose()


@pytest.fixture(scope="session")
def migrated_template(pg_port) -> str:
    _admin(pg_port, f"CREATE DATABASE {TEMPLATE}")
    command.upgrade(alembic_config(_url(pg_port, TEMPLATE)), "head")
    return TEMPLATE


@pytest.fixture
def db_url(pg_port, migrated_template) -> str:
    name = f"t_{uuid.uuid4().hex}"
    _admin(pg_port, f"CREATE DATABASE {name} TEMPLATE {migrated_template}")
    return _url(pg_port, name)


@pytest.fixture
def engine(db_url):
    engine = create_engine(db_url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def session(engine: Engine):
    with Session(engine) as db:
        yield db
        db.rollback()
