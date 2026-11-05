"""Application factory. Run with: uvicorn --factory app.main:create_app"""
from __future__ import annotations

from fastapi import FastAPI

from app.api.router import api_router
from app.config import Settings
from app.errors import install_error_handlers
from app.security import install_request_rules


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(title="QuizFlow", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.settings = settings
    install_error_handlers(app)
    install_request_rules(app, settings.allowed_origins)
    app.include_router(api_router)
    return app
