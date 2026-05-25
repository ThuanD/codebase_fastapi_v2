"""Integration tests for auth endpoints against the real app."""

from __future__ import annotations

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


@pytest_asyncio.fixture
async def engine() -> AsyncEngine:
    e = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with e.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield e
    await e.dispose()


@pytest_asyncio.fixture
async def client(engine: AsyncEngine) -> AsyncClient:
    maker = async_sessionmaker(engine, expire_on_commit=False)

    async def _override() -> AsyncSession:
        async with maker() as s:
            yield s

    app.dependency_overrides[get_database_session] = _override
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


REGISTER_BODY = {
    "email": "alice@example.com",
    "password": "StrongPass1!",
    "first_name": "Alice",
    "last_name": "Wonderland",
}


# --- Registration ---


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    r = await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    assert r.status_code == 201
    data = r.json()
    assert data["success"] is True
    assert "user_id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    r = await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    assert r.status_code == 400


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient):
    body = {**REGISTER_BODY, "email": "b@x.com", "password": "weak"}
    r = await client.post("/api/v1/auth/register", json=body)
    assert r.status_code == 422  # validation error


# --- Login ---


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_BODY["email"], "password": REGISTER_BODY["password"]},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_BODY["email"], "password": "WrongPass1!"},
    )
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    r = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "Whatever1!"},
    )
    assert r.status_code == 401


# --- Token refresh ---


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_BODY["email"], "password": REGISTER_BODY["password"]},
    )
    refresh = login.json()["refresh_token"]
    r = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 200
    assert r.json()["access_token"]


# --- /me ---


@pytest.mark.asyncio
async def test_me_returns_user_profile(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=REGISTER_BODY)
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_BODY["email"], "password": REGISTER_BODY["password"]},
    )
    token = login.json()["access_token"]
    r = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert data["email"] == REGISTER_BODY["email"]
    assert data["first_name"] == "Alice"
    assert data["last_name"] == "Wonderland"
    assert "password_hash" not in data


@pytest.mark.asyncio
async def test_me_without_token_returns_401(client: AsyncClient):
    r = await client.get("/api/v1/auth/me")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_me_with_invalid_token_returns_401(client: AsyncClient):
    r = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer bad.token.here"})
    assert r.status_code == 401
