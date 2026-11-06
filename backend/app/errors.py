"""Error contract: {error:{code,message,retryable,correlationId,details?}}."""
from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("quizflow.errors")


class ApiError(Exception):
    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        *,
        retryable: bool = False,
        details: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message
        self.retryable = retryable
        self.details = details
        self.headers = headers


def error_response(request: Request, error: ApiError) -> JSONResponse:
    correlation_id = request.state.correlation_id
    body: dict[str, Any] = {
        "code": error.code,
        "message": error.message,
        "retryable": error.retryable,
        "correlationId": correlation_id,
    }
    if error.details is not None:
        body["details"] = error.details
    headers = {"X-Correlation-Id": correlation_id, "Cache-Control": "no-store", **(error.headers or {})}
    return JSONResponse({"error": body}, status_code=error.status, headers=headers)


def _too_large(request: Request) -> JSONResponse | None:
    if request.scope.get("quizflow.body_too_large"):
        return error_response(request, ApiError(413, "FILE_TOO_LARGE", "內容超過大小上限。"))
    return None


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def handle_api_error(request: Request, error: ApiError) -> JSONResponse:
        return error_response(request, error)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(request: Request, error: RequestValidationError) -> JSONResponse:
        if (too_large := _too_large(request)) is not None:
            return too_large
        if any(item["type"] == "extra_forbidden" for item in error.errors()):
            return error_response(request, ApiError(422, "INVALID_REQUEST", "請求包含不允許的欄位。"))
        return error_response(request, ApiError(400, "INVALID_REQUEST", "請求內容不正確。"))

    @app.exception_handler(StarletteHTTPException)
    async def handle_http(request: Request, error: StarletteHTTPException) -> JSONResponse:
        if (too_large := _too_large(request)) is not None:
            return too_large
        if error.status_code == 404:
            return error_response(request, ApiError(404, "RESOURCE_NOT_FOUND", "找不到資源。"))
        return error_response(request, ApiError(400, "INVALID_REQUEST", "請求內容不正確。"))

    @app.exception_handler(Exception)
    async def handle_unexpected(request: Request, error: Exception) -> JSONResponse:
        # The exception text may contain SQL or secrets, so only its type is logged.
        logger.error("unhandled error type=%s correlationId=%s", type(error).__name__, request.state.correlation_id)
        return error_response(
            request,
            ApiError(503, "TEMPORARILY_UNAVAILABLE", "服務暫時無法使用，結果尚未確認，請重新查詢狀態。", retryable=True),
        )
