"""Unit tests for global exception handlers."""

import json

import pytest

from src.app.core.exceptions import (
    _authn_handler,
    _authz_handler,
    _business_handler,
    _conflict_handler,
    _not_found_handler,
    _rate_limit_handler,
    _unhandled_handler,
)
from src.app.schemas.errors import (
    AuthenticationError,
    AuthorizationError,
    BusinessError,
    ConflictError,
    NotFoundError,
    RateLimitError,
)


class _FakeURL:
    path = "/x"


class _FakeRequest:
    method = "GET"
    url = _FakeURL()


def _status_of(response) -> int:
    return response.status_code


def _body_of(response) -> dict:
    return json.loads(bytes(response.body))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("handler", "exc", "expected"),
    [
        (_not_found_handler, NotFoundError("nope"), 404),
        (_conflict_handler, ConflictError("dup"), 409),
        (_authn_handler, AuthenticationError("no"), 401),
        (_authz_handler, AuthorizationError("no"), 403),
        (_rate_limit_handler, RateLimitError("slow"), 429),
        (_business_handler, BusinessError("bad"), 400),
    ],
)
async def test_domain_handlers_map_status(handler, exc, expected) -> None:
    response = await handler(_FakeRequest(), exc)
    assert _status_of(response) == expected
    body = _body_of(response)
    assert body["status"] == expected
    assert "detail" in body


@pytest.mark.asyncio
async def test_unhandled_handler_returns_500() -> None:
    response = await _unhandled_handler(_FakeRequest(), RuntimeError("boom"))
    assert _status_of(response) == 500
    assert _body_of(response)["detail"] == "Internal server error"
