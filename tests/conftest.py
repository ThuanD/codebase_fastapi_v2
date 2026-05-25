"""Pytest configuration and fixtures."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.app.core.database import get_database_session
from src.app.main import app
from src.app.models.base import Base

# ------------------------------------------------------------------------- env


@pytest.fixture
def temp_env_vars(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Temporary environment variables for testing."""
    test_vars = {
        "ENVIRONMENT": "testing",
        "DEBUG": "true",
        "DATABASE_URL": "sqlite+aiosqlite:///:memory:",
        "REDIS_URL": "redis://localhost:6379/15",
        "SECRET_KEY": "test-secret-key-for-testing-minimum-32chars",
        "CELERY_BROKER_URL": "redis://localhost:6379/1",
        "CELERY_RESULT_BACKEND": "redis://localhost:6379/2",
        "ACCESS_TOKEN_EXPIRE_MINUTES": "30",
    }
    for k, v in test_vars.items():
        monkeypatch.setenv(k, v)
    return test_vars


@pytest.fixture(autouse=True)
def setup_test_environment(temp_env_vars: dict[str, str]) -> None:
    """Autouse hook so every test sees the test env vars."""


# ----------------------------------------------------------------------- async


@pytest.fixture(scope="session")
def event_loop() -> asyncio.AbstractEventLoop:
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def test_engine() -> AsyncGenerator[AsyncEngine]:
    """Per-test async engine backed by in-memory SQLite."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def test_db_session(test_engine: AsyncEngine) -> AsyncGenerator[AsyncSession]:
    maker = async_sessionmaker(test_engine, expire_on_commit=False)
    async with maker() as session:
        yield session


@pytest_asyncio.fixture
async def async_test_client(
    test_db_session: AsyncSession,
) -> AsyncGenerator[AsyncClient]:
    """Async httpx client wired to the in-memory test session."""

    async def _override_get_db() -> AsyncGenerator[AsyncSession]:
        yield test_db_session

    app.dependency_overrides[get_database_session] = _override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


# --------------------------------------------------------------- sample bodies


@pytest.fixture
def sample_user_data() -> dict[str, Any]:
    """Registration body that passes `RegisterRequest` validation."""
    return {
        "email": "test@example.com",
        "password": "TestPassword123!",
        "first_name": "Test",
        "last_name": "User",
    }


@pytest.fixture
def sample_admin_user_data() -> dict[str, Any]:
    return {
        "email": "admin@example.com",
        "password": "AdminPassword123!",
        "first_name": "Admin",
        "last_name": "User",
    }


# ----------------------------------------------------------------- auth helper


@pytest_asyncio.fixture
async def auth_headers(
    async_test_client: AsyncClient, sample_user_data: dict[str, Any]
) -> dict[str, str]:
    """Register + login the sample user and return Bearer headers."""
    r = await async_test_client.post("/api/v1/auth/register", json=sample_user_data)
    assert r.status_code == 201, r.text
    r = await async_test_client.post(
        "/api/v1/auth/login",
        json={"email": sample_user_data["email"], "password": sample_user_data["password"]},
    )
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ----------------------------------------------------------------- mock stubs
# (Preserved from the previous conftest for tests still using them. None of the
# currently green tests depend on these, but they are kept to avoid breaking
# any hypothetical new tests Plan 3/4 may add.)


@pytest.fixture
def mock_redis():
    from collections import defaultdict

    class MockRedis:
        def __init__(self):
            self.data = defaultdict(dict)

        async def ping(self):
            return True

        async def get(self, key: str):
            return self.data.get(key)

        async def set(self, key: str, value: Any, ex: int | None = None):
            self.data[key] = value
            return True

        async def setex(self, key: str, ttl: int, value: Any):
            self.data[key] = value
            return True

        async def delete(self, key: str):
            self.data.pop(key, None)
            return True

        async def exists(self, key: str):
            return key in self.data

        async def close(self):
            pass

    return MockRedis()


@pytest.fixture
def mock_celery():
    class MockCelery:
        def __init__(self):
            self.tasks = {}

        def task(self, name: str):
            def decorator(func):
                self.tasks[name] = func
                return func

            return decorator

        def send_task(self, name: str, args: Any = None, kwargs: Any = None):
            if name in self.tasks:
                return self.tasks[name](*(args or []), **(kwargs or {}))
            return None

    return MockCelery()


# --------------------------------------------------------------------- markers


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "unit: mark test as unit test")
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "slow: mark test as slow running")
