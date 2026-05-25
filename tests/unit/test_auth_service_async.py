"""Tests for the async AuthService."""

from __future__ import annotations

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.app.models.base import Base
from src.app.repositories.user import UserRepository
from src.app.schemas.auth import LoginRequest, RegisterRequest, TokenRefreshRequest
from src.app.services.auth import AuthService


@pytest_asyncio.fixture
async def auth_service() -> AuthService:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as session:
        yield AuthService(UserRepository(session))
    await engine.dispose()


@pytest.mark.asyncio
async def test_register_success(auth_service: AuthService):
    req = RegisterRequest(
        email="a@b.com",
        password="StrongPass1!",
        first_name="A",
        last_name="B",
    )
    result = await auth_service.register_user(req)
    assert result.is_success()
    assert result.get_data().user_id  # UUID string


@pytest.mark.asyncio
async def test_register_duplicate_fails(auth_service: AuthService):
    req = RegisterRequest(
        email="dup@x.com",
        password="StrongPass1!",
        first_name="A",
        last_name="B",
    )
    first = await auth_service.register_user(req)
    assert first.is_success()
    second = await auth_service.register_user(req)
    assert second.is_failure()
    assert "already" in second.get_error().lower()


@pytest.mark.asyncio
async def test_login_success_after_register(auth_service: AuthService):
    reg = RegisterRequest(
        email="u@x.com",
        password="StrongPass1!",
        first_name="U",
        last_name="X",
    )
    await auth_service.register_user(reg)

    login = LoginRequest(email="u@x.com", password="StrongPass1!")
    result = await auth_service.authenticate_user(login)
    assert result.is_success()
    data = result.get_data()
    assert data.access_token
    assert data.refresh_token
    assert data.token_type == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(auth_service: AuthService):
    reg = RegisterRequest(
        email="u@x.com",
        password="StrongPass1!",
        first_name="U",
        last_name="X",
    )
    await auth_service.register_user(reg)

    login = LoginRequest(email="u@x.com", password="NotThePassword1!")
    result = await auth_service.authenticate_user(login)
    assert result.is_failure()


@pytest.mark.asyncio
async def test_refresh_token_round_trip(auth_service: AuthService):
    import asyncio

    reg = RegisterRequest(
        email="u@x.com",
        password="StrongPass1!",
        first_name="U",
        last_name="X",
    )
    await auth_service.register_user(reg)
    login = await auth_service.authenticate_user(
        LoginRequest(email="u@x.com", password="StrongPass1!")
    )

    # JWT `exp` claim has 1-second resolution, so sleep briefly to ensure the
    # refreshed token differs from the original.
    await asyncio.sleep(1.1)

    refresh_result = await auth_service.refresh_token(
        TokenRefreshRequest(refresh_token=login.get_data().refresh_token)
    )
    assert refresh_result.is_success()
    new_access = refresh_result.get_data().access_token
    assert new_access and new_access != login.get_data().access_token


@pytest.mark.asyncio
async def test_register_weak_password_fails(auth_service: AuthService):
    req = RegisterRequest(
        email="weak@x.com",
        password="weakpass",  # 8 chars but fails strength rules
        first_name="A",
        last_name="B",
    )
    result = await auth_service.register_user(req)
    assert result.is_failure()


@pytest.mark.asyncio
async def test_login_unknown_user(auth_service: AuthService):
    result = await auth_service.authenticate_user(
        LoginRequest(email="ghost@x.com", password="StrongPass1!")
    )
    assert result.is_failure()
    assert "credentials" in result.get_error().lower()


@pytest.mark.asyncio
async def test_refresh_with_invalid_token(auth_service: AuthService):
    result = await auth_service.refresh_token(TokenRefreshRequest(refresh_token="garbage"))
    assert result.is_failure()


@pytest.mark.asyncio
async def test_refresh_rejects_access_token(auth_service: AuthService):
    reg = RegisterRequest(email="u@x.com", password="StrongPass1!", first_name="U", last_name="X")
    await auth_service.register_user(reg)
    login = await auth_service.authenticate_user(
        LoginRequest(email="u@x.com", password="StrongPass1!")
    )
    result = await auth_service.refresh_token(
        TokenRefreshRequest(refresh_token=login.get_data().access_token)
    )
    assert result.is_failure()


@pytest.mark.asyncio
async def test_get_current_user_valid_and_invalid(auth_service: AuthService):
    reg = RegisterRequest(email="u@x.com", password="StrongPass1!", first_name="U", last_name="X")
    await auth_service.register_user(reg)
    login = await auth_service.authenticate_user(
        LoginRequest(email="u@x.com", password="StrongPass1!")
    )
    access = login.get_data().access_token

    ok = await auth_service.get_current_user(access)
    assert ok.is_success()
    assert ok.get_data()["email"] == "u@x.com"

    bad = await auth_service.get_current_user("not-a-token")
    assert bad.is_failure()
