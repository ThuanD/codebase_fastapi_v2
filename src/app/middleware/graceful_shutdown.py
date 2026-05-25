"""
Graceful shutdown middleware for handling HTTP connections.
"""

from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from src.app.core.lifecycle import http_connection_manager, shutdown_handler
from src.app.core.logging import get_logger

logger = get_logger(__name__)


class GracefulShutdownMiddleware(BaseHTTPMiddleware):
    """Middleware for graceful shutdown handling."""

    def __init__(self, app: Any) -> None:
        """Initialize graceful shutdown middleware."""
        super().__init__(app)
        self.is_shutting_down = False

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Process request with graceful shutdown handling."""
        # Check if application is shutting down
        if shutdown_handler.is_shutting_down and not self.is_shutting_down:
            self.is_shutting_down = True
            logger.info("Graceful shutdown middleware activated")

        # Reject new requests during shutdown (except health checks)
        if self.is_shutting_down and not self._is_health_check(request):
            logger.info(f"Rejecting request during shutdown: {request.method} {request.url.path}")
            return JSONResponse(
                status_code=503,
                content={
                    "error": "Service Unavailable",
                    "message": "Application is shutting down",
                    "retry_after": 30,
                },
                headers={"Retry-After": "30"},
            )

        # Track connection
        connection_id = id(request)
        http_connection_manager.add_connection(connection_id)

        try:
            # Process request
            response = await call_next(request)

            # Add shutdown headers if needed
            if self.is_shutting_down:
                response.headers["X-Shutdown"] = "in-progress"

            return response

        finally:
            # Remove connection from tracking
            http_connection_manager.remove_connection(connection_id)

    def _is_health_check(self, request: Request) -> bool:
        """Check if request is a health check."""
        health_paths = ["/health", "/api/v1/health", "/metrics/health"]
        return request.url.path in health_paths


class ConnectionTrackingMiddleware(BaseHTTPMiddleware):
    """Middleware for tracking active connections."""

    def __init__(self, app: Any) -> None:
        """Initialize connection tracking middleware."""
        super().__init__(app)
        self.active_connections: dict[int, dict[str, Any]] = {}

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Track connection during request processing."""
        connection_id = id(request)
        import time

        start_time: float = time.time()  # For tracking connection duration

        # Track connection
        self.active_connections[connection_id] = {
            "method": request.method,
            "path": request.url.path,
            "start_time": start_time,
            "client_ip": request.client.host if request.client else None,
        }

        try:
            # Process request
            response = await call_next(request)

            # Add connection info to response headers
            response.headers["X-Connection-ID"] = str(connection_id)

            return response

        finally:
            # Remove connection from tracking
            if connection_id in self.active_connections:
                del self.active_connections[connection_id]

    def get_active_connections(self) -> dict[str, Any]:
        """Get information about active connections."""
        return {
            "total_connections": len(self.active_connections),
            "connections": list(self.active_connections.values()),
        }


class RequestTimeoutMiddleware(BaseHTTPMiddleware):
    """Middleware for handling request timeouts during shutdown."""

    def __init__(self, app: Any, shutdown_timeout: float = 30.0) -> None:
        """Initialize request timeout middleware."""
        super().__init__(app)
        self.shutdown_timeout = shutdown_timeout

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Process request with timeout during shutdown."""
        import asyncio

        # If shutting down, apply shorter timeout
        if shutdown_handler.is_shutting_down:
            try:
                # Use shorter timeout during shutdown
                response = await asyncio.wait_for(
                    call_next(request),
                    timeout=5.0,  # 5 second timeout during shutdown
                )
                return response

            except TimeoutError:
                logger.warning(
                    f"Request timed out during shutdown: {request.method} {request.url.path}"
                )
                return JSONResponse(
                    status_code=504,
                    content={
                        "error": "Gateway Timeout",
                        "message": "Request timed out during shutdown",
                    },
                )
        else:
            # Normal processing
            return await call_next(request)


# Global middleware instances
graceful_shutdown_middleware = GracefulShutdownMiddleware
connection_tracking_middleware = ConnectionTrackingMiddleware
request_timeout_middleware = RequestTimeoutMiddleware
