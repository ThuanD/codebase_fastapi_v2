"""Integration tests for metrics and health endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient

from src.app.services.metrics import metrics_collector

BASE = "/api/v1/metrics"


@pytest.fixture(autouse=True)
def _seed_metrics() -> None:
    """Populate the in-memory collector so endpoints return real data."""
    metrics_collector.reset_metrics()
    tags = {"method": "GET", "path": "/users", "status": "200"}
    metrics_collector.increment_counter("http_requests_total", tags=tags)
    metrics_collector.record_histogram("http_request_duration_seconds", 0.05, tags=tags)
    metrics_collector.increment_counter("db_queries_total", tags={"table": "users"})
    metrics_collector.increment_counter("cache_hits_total")
    metrics_collector.increment_counter(
        "bg_tasks_completed_total", tags={"task": "t", "success": "true"}
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path",
    ["/overview", "/requests", "/database", "/cache", "/tasks", "/system", "/health"],
)
async def test_metrics_get_endpoints(async_test_client: AsyncClient, path: str) -> None:
    resp = await async_test_client.get(f"{BASE}{path}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "success"
    assert "data" in body


@pytest.mark.asyncio
async def test_requests_filter_by_endpoint(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.get(f"{BASE}/requests", params={"endpoint": "/users"})
    assert resp.status_code == 200
    assert resp.json()["data"]["total_requests"] == 1


@pytest.mark.asyncio
async def test_reset_endpoint_clears_metrics(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.delete(f"{BASE}/reset")
    assert resp.status_code == 200
    assert resp.json()["status"] == "success"
    # Seeded cache/db counters are cleared. (http_requests_total is immediately
    # repopulated by MetricsMiddleware recording this very request, so we don't
    # assert on it here.)
    assert metrics_collector.get_cache_stats()["total"] == 0
    assert metrics_collector.get_database_stats()["total_queries"] == 0


@pytest.mark.asyncio
async def test_health_root(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.get("/api/v1/health/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] in {"healthy", "degraded"}
    assert "database" in body["components"]


@pytest.mark.asyncio
async def test_liveness(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.get("/api/v1/health/live")
    assert resp.status_code == 200
    assert resp.json() == {"status": "alive"}


@pytest.mark.asyncio
async def test_readiness(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.get("/api/v1/health/ready")
    # 200 when all deps are reachable, 503 when redis/db is not (test env has no redis).
    assert resp.status_code in {200, 503}
    assert "components" in resp.json()
