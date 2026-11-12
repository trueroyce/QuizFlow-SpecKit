"""Application factory. Run with: uvicorn --factory app.main:create_app"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.config import Settings
from app.db import build_engine, build_sessions
from app.errors import install_error_handlers
from app.security import BodyLimit, install_request_rules
from app.services import auth
from app.services.google_oauth import StateStore
from app.storage.workbooks import WorkbookStore


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.workbook_store.ensure_ready()
    app.state.export_store.ensure_ready()
    yield
    app.state.engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(title="QuizFlow", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = build_engine(settings.database_url)
    app.state.sessions = build_sessions(app.state.engine)
    app.state.clock = auth.utcnow
    app.state.limiters = auth.Limiters.create(lambda: app.state.clock())
    app.state.cipher = auth.DisplayCipher(settings.secret_key)
    app.state.hooks = {}
    app.state.workbook_store = WorkbookStore(settings.workbook_dir)
    app.state.export_store = WorkbookStore(Path(settings.workbook_dir) / "exports")
    app.state.google_states = StateStore(lambda: app.state.clock())
    install_error_handlers(app)
    install_request_rules(app, settings.allowed_origins)
    app.add_middleware(BodyLimit)
    app.include_router(api_router)
    if settings.static_dir:
        _serve_frontend(app, Path(settings.static_dir))
    return app


def _serve_frontend(app: FastAPI, dist: Path) -> None:
    """Serve the built pages from the same origin as the API. /api paths are never handled here."""
    index = dist / "index.html"
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def page(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            from app.errors import ApiError

            raise ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。")
        return FileResponse(index)
