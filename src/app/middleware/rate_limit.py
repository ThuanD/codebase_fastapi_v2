"""
Per-IP rate-limit middleware backed by Redis (atomic INCR + EXPIRE).

Limit and window come from settings (RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW).
Fails open: if Redis is unreachable the request is allowed, so a cache
outage does not become an outage of the whole API.

When Redis errors out, a short circuit-breaker (`_BACKOFF_SECONDS`) keeps
us from paying the full socket timeout on every subsequent request.
"""

import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.app.core.config import settings
from src.app.core.logging import get_logger
from src.app.services.cache import cache_service

logger = get_logger(__name__)

_KEY_PREFIX = "ratelimit"
_BACKOFF_SECONDS = 30.0


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Sliding-window-ish rate limit using a fixed-window Redis counter."""

    def __init__(
        self,
        app: object,
        limit: int | None = None,
        window: int | None = None,
        exclude_paths: tuple[str, ...] = ("/metrics", "/api/v1/health/live"),
    ) -> None:
        super().__init__(app)  # type: ignore[arg-type]
        self.limit = limit if limit is not None else settings.RATE_LIMIT_REQUESTS
        self.window = window if window is not None else settings.RATE_LIMIT_WINDOW
        self.exclude_paths = exclude_paths
        self._backoff_until = 0.0

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.path in self.exclude_paths:
            return await call_next(request)

        # Skip the Redis round-trip while the circuit breaker is open.
        if time.monotonic() < self._backoff_until:
            return await call_next(request)

        ident = self._client_identifier(request)
        key = f"{_KEY_PREFIX}:{ident}:{request.url.path}"

        try:
            client = await cache_service._get_client()
            current = await client.incr(key)
            if current == 1:
                await client.expire(key, self.window)
        except Exception as exc:
            # Fail open + open the circuit so we do not pay the full
            # socket timeout on every subsequent request.
            self._backoff_until = time.monotonic() + _BACKOFF_SECONDS
            logger.warning(f"Rate-limit disabled for {_BACKOFF_SECONDS:.0f}s (cache error): {exc}")
            return await call_next(request)

        if current > self.limit:
            ttl = await client.ttl(key)
            retry_after = ttl if ttl > 0 else self.window
            return JSONResponse(
                status_code=429,
                content={
                    "type": "about:blank",
                    "title": "Too Many Requests",
                    "status": 429,
                    "detail": (
                        f"Rate limit exceeded: {self.limit} requests per "
                        f"{self.window}s. Retry after {retry_after}s."
                    ),
                },
                headers={"Retry-After": str(retry_after)},
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.limit)
        response.headers["X-RateLimit-Remaining"] = str(max(0, self.limit - current))
        return response

    @staticmethod
    def _client_identifier(request: Request) -> str:
        """Prefer X-Forwarded-For (first hop) when behind a proxy, else peer IP."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
