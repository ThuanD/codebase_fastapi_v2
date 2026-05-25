"""
Metrics service for application monitoring.
"""

import time
from collections import defaultdict
from typing import Any

from src.app.core.logging import get_logger

logger = get_logger(__name__)

# Metric names recorded by the middleware layer (src/app/middleware/metrics.py).
_HTTP_REQUESTS = "http_requests_total"
_HTTP_DURATION = "http_request_duration_seconds"
_DB_QUERIES = "db_queries_total"
_DB_DURATION = "db_query_duration_seconds"
_CACHE_HITS = "cache_hits_total"
_CACHE_MISSES = "cache_misses_total"
_TASKS_STARTED = "bg_tasks_started_total"
_TASKS_COMPLETED = "bg_tasks_completed_total"
_TASK_DURATION = "bg_task_duration_seconds"


class MetricsCollector:
    """Service for collecting and managing application metrics."""

    def __init__(self) -> None:
        """Initialize metrics collector."""
        self.logger = get_logger(__name__)
        self._counters: dict[str, int] = defaultdict(int)
        self._gauges: dict[str, float] = defaultdict(float)
        self._histograms: dict[str, list[float]] = defaultdict(list)
        self._timers: dict[str, dict[str, float]] = defaultdict(dict)

    def increment_counter(
        self, metric_name: str, value: int = 1, tags: dict[str, str] | None = None
    ) -> None:
        """Increment a counter metric."""
        key = self._make_key(metric_name, tags)
        self._counters[key] += value
        self.logger.debug(f"Counter incremented: {key} +{value}")

    def set_gauge(self, metric_name: str, value: float, tags: dict[str, str] | None = None) -> None:
        """Set a gauge metric."""
        key = self._make_key(metric_name, tags)
        self._gauges[key] = value
        self.logger.debug(f"Gauge set: {key} = {value}")

    def record_histogram(
        self, metric_name: str, value: float, tags: dict[str, str] | None = None
    ) -> None:
        """Record a histogram metric."""
        key = self._make_key(metric_name, tags)
        self._histograms[key].append(value)
        # Keep only last 1000 values to prevent memory issues
        if len(self._histograms[key]) > 1000:
            self._histograms[key] = self._histograms[key][-1000:]
        self.logger.debug(f"Histogram recorded: {key} = {value}")

    def start_timer(self, metric_name: str, tags: dict[str, str] | None = None) -> str:
        """Start a timer and return timer ID."""
        timer_id = f"{metric_name}_{int(time.time() * 1000)}"
        key = self._make_key(metric_name, tags)
        self._timers[key][timer_id] = time.time()
        self.logger.debug(f"Timer started: {timer_id}")
        return timer_id

    def stop_timer(
        self, metric_name: str, timer_id: str, tags: dict[str, str] | None = None
    ) -> None:
        """Stop a timer and record the duration."""
        key = self._make_key(metric_name, tags)
        if key in self._timers and timer_id in self._timers[key]:
            start_time = self._timers[key].pop(timer_id)
            duration = time.time() - start_time
            self.record_histogram(f"{metric_name}_duration", duration, tags)
            self.logger.debug(f"Timer stopped: {timer_id} = {duration:.3f}s")
        else:
            self.logger.warning(f"Timer not found: {timer_id}")

    async def get_all_metrics(self) -> dict[str, Any]:
        """Get all collected metrics."""
        return {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "histograms": {
                key: self._summarize(values) for key, values in self._histograms.items()
            },
            "active_timers": {key: len(timers) for key, timers in self._timers.items()},
        }

    def get_request_stats(self, endpoint: str | None = None) -> dict[str, Any]:
        """Get HTTP request metrics, optionally filtered by endpoint path."""
        counts = self._counters_for(_HTTP_REQUESTS)
        durations = self._histograms_for(_HTTP_DURATION)
        if endpoint is not None:
            counts = {k: v for k, v in counts.items() if self._tag_matches(k, "path", endpoint)}
            durations = {
                k: v for k, v in durations.items() if self._tag_matches(k, "path", endpoint)
            }
        return {
            "total_requests": sum(counts.values()),
            "counts_by_label": counts,
            "duration_seconds": {k: self._summarize(v) for k, v in durations.items()},
        }

    def get_database_stats(self) -> dict[str, Any]:
        """Get database performance metrics."""
        counts = self._counters_for(_DB_QUERIES)
        durations = self._histograms_for(_DB_DURATION)
        return {
            "total_queries": sum(counts.values()),
            "counts_by_label": counts,
            "duration_seconds": {k: self._summarize(v) for k, v in durations.items()},
        }

    def get_cache_stats(self) -> dict[str, Any]:
        """Get cache performance metrics."""
        hits = sum(self._counters_for(_CACHE_HITS).values())
        misses = sum(self._counters_for(_CACHE_MISSES).values())
        total = hits + misses
        return {
            "hits": hits,
            "misses": misses,
            "total": total,
            "hit_rate": hits / total if total else 0.0,
        }

    def get_task_stats(self) -> dict[str, Any]:
        """Get background task metrics."""
        started = self._counters_for(_TASKS_STARTED)
        completed = self._counters_for(_TASKS_COMPLETED)
        durations = self._histograms_for(_TASK_DURATION)
        failures = {k: v for k, v in completed.items() if self._tag_matches(k, "success", "false")}
        return {
            "started": sum(started.values()),
            "completed": sum(completed.values()),
            "failed": sum(failures.values()),
            "duration_seconds": {k: self._summarize(v) for k, v in durations.items()},
        }

    def get_system_stats(self) -> dict[str, Any]:
        """Get system resource metrics (whatever has been recorded as gauges)."""
        return {
            "gauges": dict(self._gauges),
            "active_timers": {key: len(timers) for key, timers in self._timers.items()},
        }

    def reset_metrics(self) -> None:
        """Reset all metrics."""
        self._counters.clear()
        self._gauges.clear()
        self._histograms.clear()
        self._timers.clear()
        self.logger.info("All metrics reset")

    @staticmethod
    def _summarize(values: list[float]) -> dict[str, float]:
        """Summarize a list of histogram values."""
        return {
            "count": len(values),
            "sum": sum(values),
            "min": min(values) if values else 0,
            "max": max(values) if values else 0,
            "avg": sum(values) / len(values) if values else 0,
        }

    def _counters_for(self, metric_name: str) -> dict[str, int]:
        """Return counter entries belonging to a metric name (with or without tags)."""
        return {k: v for k, v in self._counters.items() if self._belongs_to(k, metric_name)}

    def _histograms_for(self, metric_name: str) -> dict[str, list[float]]:
        """Return histogram entries belonging to a metric name (with or without tags)."""
        return {k: v for k, v in self._histograms.items() if self._belongs_to(k, metric_name)}

    @staticmethod
    def _belongs_to(key: str, metric_name: str) -> bool:
        """Check whether a metric key is the given metric name with or without tags."""
        return key == metric_name or key.startswith(f"{metric_name}{{")

    @staticmethod
    def _tag_matches(key: str, tag: str, value: str) -> bool:
        """Check whether a tagged metric key contains tag=value."""
        return f"{tag}={value}" in key

    @staticmethod
    def _make_key(metric_name: str, tags: dict[str, str] | None = None) -> str:
        """Create a key from metric name and tags."""
        if not tags:
            return metric_name

        tag_str = ",".join(f"{k}={v}" for k, v in sorted(tags.items()))
        return f"{metric_name}{{{tag_str}}}"


# Global metrics collector instance
metrics_collector = MetricsCollector()
