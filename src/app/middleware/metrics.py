"""
Metrics middleware for automatic performance monitoring.
"""

import re
import time
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.app.core.logging import get_logger
from src.app.services.metrics import metrics_collector

logger = get_logger(__name__)

# Pre-compile regex patterns for path normalization
_UUID_RE = re.compile(r"/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
_NUMERIC_ID_RE = re.compile(r"/\d+")


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware for automatic metrics collection."""

    def __init__(self, app: Any) -> None:
        """Initialize metrics middleware."""
        super().__init__(app)
        self.metrics = metrics_collector

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Process request and collect metrics."""
        method = request.method
        path = self._get_normalized_path(request)
        start_time = time.time()

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Record metrics using the real MetricsCollector API
        tags = {"method": method, "path": path, "status": str(response.status_code)}
        self.metrics.increment_counter("http_requests_total", tags=tags)
        self.metrics.record_histogram("http_request_duration_seconds", duration, tags=tags)

        # Log slow requests
        if duration > 1.0:
            logger.warning(
                f"Slow request detected: {method} {path} took {duration:.2f}s",
                extra={
                    "method": method,
                    "path": path,
                    "duration": duration,
                    "status_code": response.status_code,
                },
            )

        return response

    def _get_normalized_path(self, request: Request) -> str:
        """Get normalized path for metrics (replace IDs with placeholders)."""
        path = request.url.path
        path = _UUID_RE.sub("/{id}", path)
        path = _NUMERIC_ID_RE.sub("/{id}", path)
        return path


class DatabaseMetricsMiddleware:
    """Middleware for database metrics collection."""

    def __init__(self) -> None:
        """Initialize database metrics middleware."""
        self.metrics = metrics_collector

    def record_query(
        self,
        query_type: str,
        table: str,
        duration: float,
    ) -> None:
        """Record database query metrics."""
        tags = {"query_type": query_type, "table": table}
        self.metrics.increment_counter("db_queries_total", tags=tags)
        self.metrics.record_histogram("db_query_duration_seconds", duration, tags=tags)

        # Log slow queries
        if duration > 0.5:
            logger.warning(
                f"Slow database query: {query_type} on {table} took {duration:.3f}s",
                extra={
                    "query_type": query_type,
                    "table": table,
                    "duration": duration,
                },
            )


class CacheMetricsMiddleware:
    """Middleware for cache metrics collection."""

    def __init__(self) -> None:
        """Initialize cache metrics middleware."""
        self.metrics = metrics_collector

    def record_cache_hit(self, cache_type: str = "default") -> None:
        """Record cache hit."""
        self.metrics.increment_counter("cache_hits_total", tags={"cache_type": cache_type})

    def record_cache_miss(self, cache_type: str = "default") -> None:
        """Record cache miss."""
        self.metrics.increment_counter("cache_misses_total", tags={"cache_type": cache_type})


class TaskMetricsMiddleware:
    """Middleware for background task metrics collection."""

    def __init__(self) -> None:
        """Initialize task metrics middleware."""
        self.metrics = metrics_collector

    def record_task_start(self, task_name: str) -> None:
        """Record task start."""
        self.metrics.increment_counter("bg_tasks_started_total", tags={"task": task_name})

    def record_task_completion(
        self,
        task_name: str,
        duration: float,
        success: bool = True,
    ) -> None:
        """Record task completion."""
        tags = {"task": task_name, "success": str(success).lower()}
        self.metrics.increment_counter("bg_tasks_completed_total", tags=tags)
        self.metrics.record_histogram("bg_task_duration_seconds", duration, tags=tags)

        # Log failed tasks
        if not success:
            logger.error(
                f"Background task failed: {task_name} after {duration:.2f}s",
                extra={
                    "task_name": task_name,
                    "duration": duration,
                    "success": success,
                },
            )


# Global middleware instances
db_metrics = DatabaseMetricsMiddleware()
cache_metrics = CacheMetricsMiddleware()
task_metrics = TaskMetricsMiddleware()
