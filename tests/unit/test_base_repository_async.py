"""Tests for the async BaseRepository."""

from __future__ import annotations

from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.app.models.base import Base
from src.app.models.user import User
from src.app.repositories.base import BaseRepository


@pytest_asyncio.fixture
async def session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as s:
        yield s
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_and_get_by_id(session):
    repo = BaseRepository(User, session)
    user = await repo.create(
        {
            "email": "a@b.com",
            "password_hash": "x",
            "first_name": "A",
            "last_name": "B",
        }
    )
    assert user is not None
    fetched = await repo.get_by_id(user.id)
    assert fetched is not None
    assert fetched.email == "a@b.com"


@pytest.mark.asyncio
async def test_get_all_with_filter(session):
    repo = BaseRepository(User, session)
    await repo.create(
        {"email": "a@b.com", "password_hash": "x", "first_name": "A", "last_name": "B"}
    )
    await repo.create(
        {
            "email": "c@d.com",
            "password_hash": "x",
            "first_name": "C",
            "last_name": "D",
            "is_active": False,
        }
    )
    active = await repo.get_all(filters={"is_active": True})
    assert len(active) == 1
    assert active[0].email == "a@b.com"


@pytest.mark.asyncio
async def test_update(session):
    repo = BaseRepository(User, session)
    user = await repo.create(
        {"email": "a@b.com", "password_hash": "x", "first_name": "A", "last_name": "B"}
    )
    updated = await repo.update(user.id, {"first_name": "Z"})
    assert updated is not None
    assert updated.first_name == "Z"


@pytest.mark.asyncio
async def test_delete(session):
    repo = BaseRepository(User, session)
    user = await repo.create(
        {"email": "a@b.com", "password_hash": "x", "first_name": "A", "last_name": "B"}
    )
    assert await repo.delete(user.id) is True
    assert await repo.get_by_id(user.id) is None


@pytest.mark.asyncio
async def test_count(session):
    repo = BaseRepository(User, session)
    await repo.create(
        {"email": "a@b.com", "password_hash": "x", "first_name": "A", "last_name": "B"}
    )
    await repo.create(
        {"email": "c@d.com", "password_hash": "x", "first_name": "C", "last_name": "D"}
    )
    assert await repo.count() == 2
    assert await repo.count(filters={"email": "a@b.com"}) == 1


@pytest.mark.asyncio
async def test_update_missing_returns_none(session):
    repo = BaseRepository(User, session)
    assert await repo.update(uuid4(), {"first_name": "Z"}) is None


@pytest.mark.asyncio
async def test_delete_missing_returns_false(session):
    repo = BaseRepository(User, session)
    assert await repo.delete(uuid4()) is False


@pytest.mark.asyncio
async def test_create_duplicate_returns_none(session):
    repo = BaseRepository(User, session)
    data = {"email": "dup@b.com", "password_hash": "x", "first_name": "A", "last_name": "B"}
    assert await repo.create(dict(data)) is not None
    # Duplicate email violates the unique constraint -> SQLAlchemyError -> None.
    assert await repo.create(dict(data)) is None
