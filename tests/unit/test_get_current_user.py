"""Tests for the get_current_user dependency."""

from __future__ import annotations

import pytest
import pytest_asyncio
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.app.core.security import create_access_token, get_password_hash
from src.app.models.base import Base
from src.app.models.user import User
from src.app.repositories.user import UserRepository


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as s:
        yield s
    await engine.dispose()


@pytest_asyncio.fixture
async def seeded_user(session: AsyncSession) -> User:
    repo = UserRepository(session)
    user = await repo.create(
        {
            "email": "alice@example.com",
            "password_hash": get_password_hash("Password1!"),
            "first_name": "Alice",
            "last_name": "A",
        }
    )
    assert user is not None
    return user


@pytest.mark.asyncio
async def test_valid_access_token_returns_user(session, seeded_user):
    from src.app.api.deps import _resolve_current_user

    token = create_access_token(data={"sub": str(seeded_user.id), "email": seeded_user.email})
    user = await _resolve_current_user(token=token, db=session)
    assert user.email == "alice@example.com"
    assert user.id == seeded_user.id


@pytest.mark.asyncio
async def test_expired_token_raises_401(session):
    from datetime import timedelta

    from src.app.api.deps import _resolve_current_user

    token = create_access_token(
        data={"sub": "fake-id", "email": "a@b.com"},
        expires_delta=timedelta(seconds=-1),
    )
    with pytest.raises(HTTPException) as exc:
        await _resolve_current_user(token=token, db=session)
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_malformed_token_raises_401(session):
    from src.app.api.deps import _resolve_current_user

    with pytest.raises(HTTPException) as exc:
        await _resolve_current_user(token="not.a.jwt", db=session)
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_valid_token_but_deleted_user_raises_401(session, seeded_user):
    from src.app.api.deps import _resolve_current_user

    token = create_access_token(data={"sub": str(seeded_user.id), "email": seeded_user.email})
    # Hard-delete the user
    await session.delete(seeded_user)
    await session.commit()

    with pytest.raises(HTTPException) as exc:
        await _resolve_current_user(token=token, db=session)
    assert exc.value.status_code == 401
