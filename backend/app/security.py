"""Request-level rules shared by every endpoint: Origin, CSRF, content type, caching."""
from __future__ import annotations

import uuid
from typing import Awaitable, Callable

from fastapi import FastAPI, Request, Response

from app.errors import ApiError, error_response
from app.limits import MAX_JSON_BODY_BYTES, MAX_WORKBOOK_BYTES

CSRF_HEADER = "X-QuizFlow-CSRF"
UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
ALLOWED_CONTENT_TYPES = ("application/json", "multipart/form-data")
BODY_TOO_LARGE = "quizflow.body_too_large"


class BodyLimit:
    """Counts bytes as they arrive, because Content-Length cannot be trusted.

    Over the limit, the rest of the body is dropped and the request is marked, so the
    error handlers answer 413 without buffering the remainder.
    """

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        limit = MAX_WORKBOOK_BYTES + MAX_JSON_BODY_BYTES if scope["path"].endswith("/workbooks") else MAX_JSON_BODY_BYTES
        total = 0

        async def limited_receive():
            nonlocal total
            message = await receive()
            if message["type"] == "http.request":
                total += len(message.get("body", b""))
                if total > limit:
                    scope[BODY_TOO_LARGE] = True
                    return {"type": "http.request", "body": b"", "more_body": False}
            return message

        await self.app(scope, limited_receive, send)


def _rejection(request: Request, allowed_origins: tuple[str, ...]) -> ApiError | None:
    if request.method not in UNSAFE_METHODS:
        return None
    if request.headers.get("origin") not in allowed_origins or request.headers.get(CSRF_HEADER) != "1":
        return ApiError(403, "FORBIDDEN", "請求來源未通過驗證。")
    content_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if content_type and content_type not in ALLOWED_CONTENT_TYPES:
        return ApiError(400, "INVALID_REQUEST", "不支援的內容類型。")
    return None


def install_request_rules(app: FastAPI, allowed_origins: tuple[str, ...]) -> None:
    @app.middleware("http")
    async def request_rules(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        request.state.correlation_id = str(uuid.uuid4())
        rejection = _rejection(request, allowed_origins)
        if rejection is not None:
            return error_response(request, rejection)
        response = await call_next(request)
        response.headers["X-Correlation-Id"] = request.state.correlation_id
        response.headers["Cache-Control"] = "no-store"
        return response
