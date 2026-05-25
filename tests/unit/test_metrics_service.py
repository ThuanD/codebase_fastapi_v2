"""Unit tests for the in-memory MetricsCollector."""

import asyncio

import pytest

from src.app.services.metrics import MetricsCollector


@pytest.fixture
def collector() -> MetricsCollector:
    return MetricsCollector()


def test_counter_and_request_stats(collector: MetricsCollector) -> None:
    tags = {"method": "GET", "path": "/users", "status": "200"}
    collector.increment_counter("http_requests_total", tags=tags)
    collector.increment_counter("http_requests_total", tags=tags)

    stats = collector.get_request_stats()
    assert stats["total_requests"] == 2

    filtered = collector.get_request_stats("/users")
    assert filtered["total_requests"] == 2
    assert collector.get_request_stats("/missing")["total_requests"] == 0


def test_histogram_summary(collector: MetricsCollector) -> None:
    for v in (0.1, 0.2, 0.3):
        collector.record_histogram("http_request_duration_seconds", v)
    durations = collector.get_request_stats()["duration_seconds"]
    summary = next(iter(durations.values()))
    assert summary["count"] == 3
    assert summary["min"] == pytest.approx(0.1)
    assert summary["max"] == pytest.approx(0.3)


def test_histogram_caps_at_1000(collector: MetricsCollector) -> None:
    for i in range(1100):
        collector.record_histogram("m", float(i))
    assert len(collector._histograms["m"]) == 1000


def test_cache_stats_hit_rate(collector: MetricsCollector) -> None:
    collector.increment_counter("cache_hits_total", value=3)
    collector.increment_counter("cache_misses_total", value=1)
    stats = collector.get_cache_stats()
    assert stats["hits"] == 3
    assert stats["misses"] == 1
    assert stats["hit_rate"] == pytest.approx(0.75)


def test_cache_stats_no_data(collector: MetricsCollector) -> None:
    assert collector.get_cache_stats()["hit_rate"] == 0.0


def test_task_stats_counts_failures(collector: MetricsCollector) -> None:
    collector.increment_counter("bg_tasks_started_total", tags={"task": "t"})
    collector.increment_counter("bg_tasks_completed_total", tags={"task": "t", "success": "true"})
    collector.increment_counter("bg_tasks_completed_total", tags={"task": "t", "success": "false"})
    stats = collector.get_task_stats()
    assert stats["started"] == 1
    assert stats["completed"] == 2
    assert stats["failed"] == 1


def test_gauge_and_system_stats(collector: MetricsCollector) -> None:
    collector.set_gauge("memory", 12.5)
    assert collector.get_system_stats()["gauges"]["memory"] == 12.5


def test_timer_records_duration(collector: MetricsCollector) -> None:
    timer_id = collector.start_timer("job")
    collector.stop_timer("job", timer_id)
    # stop_timer records a "<name>_duration" histogram entry
    assert any(k.startswith("job_duration") for k in collector._histograms)


def test_stop_unknown_timer_is_noop(collector: MetricsCollector) -> None:
    collector.stop_timer("job", "does-not-exist")  # should not raise


def test_reset_clears_everything(collector: MetricsCollector) -> None:
    collector.increment_counter("c")
    collector.set_gauge("g", 1.0)
    collector.record_histogram("h", 1.0)
    collector.reset_metrics()
    assert collector._counters == {}
    assert collector._gauges == {}
    assert collector._histograms == {}


def test_get_all_metrics_shape(collector: MetricsCollector) -> None:
    collector.increment_counter("c")
    result = asyncio.run(collector.get_all_metrics())
    assert set(result.keys()) == {"counters", "gauges", "histograms", "active_timers"}


def test_database_stats(collector: MetricsCollector) -> None:
    collector.increment_counter("db_queries_total", value=4)
    assert collector.get_database_stats()["total_queries"] == 4
