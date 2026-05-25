"""
Performance tests for API endpoints.
"""

from __future__ import annotations

import time

import pytest
import pytest_asyncio
from httpx import AsyncClient

REGISTER_BODY = {
    "email": "perf@example.com",
    "password": "PerfPassword123!",
    "first_name": "Perf",
    "last_name": "User",
}


@pytest_asyncio.fixture
async def perf_auth(async_test_client: AsyncClient) -> dict[str, str]:
    """Register + login and return Bearer headers for perf tests."""
    r = await async_test_client.post("/api/v1/auth/register", json=REGISTER_BODY)
    assert r.status_code == 201, r.text
    r = await async_test_client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_BODY["email"], "password": REGISTER_BODY["password"]},
    )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.mark.performance
@pytest.mark.slow
class TestAPIPerformance:
    """Performance tests for API endpoints."""

    @pytest.mark.asyncio
    async def test_user_registration_performance(self, async_test_client: AsyncClient):
        """Test user registration endpoint performance."""
        user_data = {
            "email": "perf-reg@example.com",
            "password": "PerfPassword123!",
            "first_name": "Perf",
            "last_name": "Registration",
        }

        start_time = time.perf_counter()
        response = await async_test_client.post("/api/v1/auth/register", json=user_data)
        response_time = time.perf_counter() - start_time

        assert response.status_code == 201
        assert response_time < 1.0, f"Registration took {response_time:.3f}s, should be < 1.0s"

    @pytest.mark.asyncio
    async def test_user_login_performance(self, async_test_client: AsyncClient):
        """Test user login endpoint performance."""
        user_data = {
            "email": "perf-login@example.com",
            "password": "PerfPassword123!",
            "first_name": "Perf",
            "last_name": "Login",
        }
        r = await async_test_client.post("/api/v1/auth/register", json=user_data)
        assert r.status_code == 201

        login_data = {"email": user_data["email"], "password": user_data["password"]}

        start_time = time.perf_counter()
        response = await async_test_client.post("/api/v1/auth/login", json=login_data)
        response_time = time.perf_counter() - start_time

        assert response.status_code == 200
        assert response_time < 1.0, f"Login took {response_time:.3f}s, should be < 1.0s"

    @pytest.mark.asyncio
    async def test_get_current_user_performance(
        self, async_test_client: AsyncClient, perf_auth: dict[str, str]
    ):
        """Test get current user endpoint performance."""
        start_time = time.perf_counter()
        response = await async_test_client.get("/api/v1/auth/me", headers=perf_auth)
        response_time = time.perf_counter() - start_time

        assert response.status_code == 200
        assert response_time < 0.5, f"Get current user took {response_time:.3f}s, should be < 0.5s"

    @pytest.mark.asyncio
    async def test_user_list_performance(
        self, async_test_client: AsyncClient, perf_auth: dict[str, str]
    ):
        """Test user list endpoint performance."""
        # Register a handful of extra users
        for i in range(5):
            await async_test_client.post(
                "/api/v1/auth/register",
                json={
                    "email": f"perf-list-{i}@example.com",
                    "password": "StrongPass1!",
                    "first_name": f"Perf{i}",
                    "last_name": "List",
                },
            )

        start_time = time.perf_counter()
        response = await async_test_client.get("/api/v1/users/", headers=perf_auth)
        response_time = time.perf_counter() - start_time

        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert response_time < 2.0, f"User list took {response_time:.3f}s, should be < 2.0s"

    @pytest.mark.asyncio
    async def test_sequential_burst_performance(self, async_test_client: AsyncClient):
        """Test API performance under sequential burst load.

        Note: true concurrent requests against the in-memory SQLite test
        session cause session-state conflicts, so we measure sequential
        burst throughput instead.
        """
        user_data = {
            "email": "perf-burst@example.com",
            "password": "PerfPassword123!",
            "first_name": "Perf",
            "last_name": "Burst",
        }
        r = await async_test_client.post("/api/v1/auth/register", json=user_data)
        assert r.status_code == 201

        login_data = {"email": user_data["email"], "password": user_data["password"]}

        # Fire requests sequentially in a tight loop
        num_requests = 5
        response_times: list[float] = []
        for _ in range(num_requests):
            start = time.perf_counter()
            resp = await async_test_client.post("/api/v1/auth/login", json=login_data)
            elapsed = time.perf_counter() - start
            assert resp.status_code == 200
            response_times.append(elapsed)

        avg_response_time = sum(response_times) / len(response_times)
        max_response_time = max(response_times)

        assert avg_response_time < 2.0, (
            f"Average response time {avg_response_time:.3f}s, should be < 2.0s"
        )
        assert max_response_time < 5.0, (
            f"Max response time {max_response_time:.3f}s, should be < 5.0s"
        )

    @pytest.mark.asyncio
    async def test_database_query_performance(
        self, async_test_client: AsyncClient, test_db_session
    ):
        """Test raw database query performance (bypasses middleware / Redis)."""
        from uuid import uuid4

        from src.app.core.security import get_password_hash
        from src.app.models.user import User

        # Seed a user directly in the DB to avoid middleware overhead
        user = User(
            id=uuid4(),
            email="perf-dbq@example.com",
            password_hash=get_password_hash("PerfPassword123!"),
            first_name="Perf",
            last_name="DBQuery",
            is_active=True,
            is_verified=False,
        )
        test_db_session.add(user)
        await test_db_session.commit()

        from src.app.repositories.user import UserRepository

        repo = UserRepository(test_db_session)

        iterations = 20
        start_time = time.perf_counter()
        for _ in range(iterations):
            result = await repo.get_by_id(user.id)
            assert result is not None
        total_time = time.perf_counter() - start_time
        avg_time = total_time / iterations

        assert avg_time < 0.05, f"Average DB query time {avg_time:.4f}s, should be < 0.05s"

    @pytest.mark.asyncio
    async def test_cache_performance(self, mock_redis):
        """Test cache performance with mock Redis."""
        from src.app.services.cache import CacheService

        cache_service = CacheService()
        cache_service.redis_client = mock_redis

        # Test cache set performance
        iterations = 100
        start_time = time.perf_counter()
        for i in range(iterations):
            await cache_service.set(f"test_key_{i}", f"test_value_{i}", ttl=3600)
        set_time = time.perf_counter() - start_time
        avg_set_time = set_time / iterations

        # Test cache get performance
        start_time = time.perf_counter()
        for i in range(iterations):
            value = await cache_service.get(f"test_key_{i}")
            assert value == f"test_value_{i}"
        get_time = time.perf_counter() - start_time
        avg_get_time = get_time / iterations

        assert avg_set_time < 0.01, f"Average cache set time {avg_set_time:.4f}s, should be < 0.01s"
        assert avg_get_time < 0.01, f"Average cache get time {avg_get_time:.4f}s, should be < 0.01s"

    @pytest.mark.asyncio
    async def test_memory_stability(self, async_test_client: AsyncClient):
        """Test that repeated requests do not leak memory significantly."""
        import tracemalloc

        tracemalloc.start()
        snapshot_before = tracemalloc.take_snapshot()

        # Perform several register + login cycles
        for i in range(10):
            await async_test_client.post(
                "/api/v1/auth/register",
                json={
                    "email": f"mem-{i}@example.com",
                    "password": "StrongPass1!",
                    "first_name": f"Mem{i}",
                    "last_name": "Test",
                },
            )
            await async_test_client.post(
                "/api/v1/auth/login",
                json={"email": f"mem-{i}@example.com", "password": "StrongPass1!"},
            )

        snapshot_after = tracemalloc.take_snapshot()
        tracemalloc.stop()

        # Compute memory growth
        stats = snapshot_after.compare_to(snapshot_before, "lineno")
        total_increase_mb = sum(s.size_diff for s in stats) / 1024 / 1024

        assert total_increase_mb < 50, f"Memory grew by {total_increase_mb:.1f}MB, should be < 50MB"


@pytest.mark.performance
@pytest.mark.slow
class TestLoadTesting:
    """Load testing scenarios."""

    @pytest.mark.asyncio
    async def test_sustained_load(self, async_test_client: AsyncClient):
        """Test API under sustained load."""
        user_data = {
            "email": "load-test@example.com",
            "password": "LoadTestPass1!",
            "first_name": "Load",
            "last_name": "Test",
        }
        r = await async_test_client.post("/api/v1/auth/register", json=user_data)
        assert r.status_code == 201

        login_data = {"email": user_data["email"], "password": user_data["password"]}

        # Send requests sequentially to measure sustained throughput
        total_requests = 10
        response_times: list[float] = []

        for _ in range(total_requests):
            start = time.perf_counter()
            resp = await async_test_client.post("/api/v1/auth/login", json=login_data)
            elapsed = time.perf_counter() - start
            assert resp.status_code == 200
            response_times.append(elapsed)

        avg_response_time = sum(response_times) / len(response_times)
        p95_index = int(len(response_times) * 0.95)
        p95_response_time = sorted(response_times)[min(p95_index, len(response_times) - 1)]

        assert avg_response_time < 2.0, (
            f"Average response time {avg_response_time:.3f}s, should be < 2.0s"
        )
        assert p95_response_time < 3.0, (
            f"P95 response time {p95_response_time:.3f}s, should be < 3.0s"
        )
