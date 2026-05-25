"""Global exception handlers for the FastAPI application.

Converts domain exceptions into JSON responses following RFC 7807 Problem
Details (simplified: type, title, status, detail).
"""

from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.app.core.logging import get_logger
from src.app.schemas.errors import (
    AuthenticationError,
    AuthorizationError,
    BusinessError,
    ConflictError,
    NotFoundError,
    RateLimitError,
)

logger = get_logger(__name__)


def _problem(status_code: int, detail: str, error_type: str = "about:blank") -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "type": error_type,
            "title": detail,
            "status": status_code,
            "detail": detail,
        },
    )


async def _not_found_handler(request: Request, exc: Exception) -> JSONResponse:
    return _problem(status.HTTP_404_NOT_FOUND, str(exc))


async def _conflict_handler(request: Request, exc: Exception) -> JSONResponse:
    return _problem(status.HTTP_409_CONFLICT, str(exc))


async def _authn_handler(request: Request, exc: Exception) -> JSONResponse:
    return _problem(status.HTTP_401_UNAUTHORIZED, str(exc))


async def _authz_handler(request: Request, exc: Exception) -> JSONResponse:
    return _problem(status.HTTP_403_FORBIDDEN, str(exc))


async def _rate_limit_handler(request: Request, exc: Exception) -> JSONResponse:
    return _problem(status.HTTP_429_TOO_MANY_REQUESTS, str(exc))


async def _business_handler(request: Request, exc: Exception) -> JSONResponse:
    return _problem(status.HTTP_400_BAD_REQUEST, str(exc))


async def _validation_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)  # nosec B101 — type narrowing
    errors = exc.errors()
    detail = "; ".join(f"{'.'.join(str(loc) for loc in e['loc'])}: {e['msg']}" for e in errors)
    return _problem(status.HTTP_422_UNPROCESSABLE_CONTENT, detail)


async def _unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(f"Unhandled exception on {request.method} {request.url.path}: {exc}")
    return _problem(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Internal server error",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Wire all exception handlers into the app. Call once at startup."""
    app.add_exception_handler(NotFoundError, _not_found_handler)
    app.add_exception_handler(ConflictError, _conflict_handler)
    app.add_exception_handler(AuthenticationError, _authn_handler)
    app.add_exception_handler(AuthorizationError, _authz_handler)
    app.add_exception_handler(RateLimitError, _rate_limit_handler)
    app.add_exception_handler(BusinessError, _business_handler)
    app.add_exception_handler(RequestValidationError, _validation_handler)
    app.add_exception_handler(Exception, _unhandled_handler)
