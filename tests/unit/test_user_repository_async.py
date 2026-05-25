"""Tests for the async UserRepository."""

from __future__ import annotations

from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.app.core.security import get_password_hash
from src.app.models.base import Base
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


@pytest.mark.asyncio
async def test_get_by_email_returns_user(session):
    repo = UserRepository(session)
    await repo.create(
        {
            "email": "a@b.com",
            "password_hash": get_password_hash("Passw0rd!"),
            "first_name": "A",
            "last_name": "B",
        }
    )
    user = await repo.get_by_email("a@b.com")
    assert user is not None
    assert user.email == "a@b.com"


@pytest.mark.asyncio
async def test_get_by_email_missing(session):
    repo = UserRepository(session)
    assert await repo.get_by_email("nope@example.com") is None


@pytest.mark.asyncio
async def test_verify_password(session):
    repo = UserRepository(session)
    user = await repo.create(
        {
            "email": "a@b.com",
            "password_hash": get_password_hash("Passw0rd!"),
            "first_name": "A",
            "last_name": "B",
        }
    )
    assert await repo.verify_password(user, "Passw0rd!") is True
    assert await repo.verify_password(user, "wrong") is False


@pytest.mark.asyncio
async def test_update_last_login(session):
    repo = UserRepository(session)
    user = await repo.create(
        {
            "email": "a@b.com",
            "password_hash": "x",
            "first_name": "A",
            "last_name": "B",
        }
    )
    assert user.last_login is None
    assert await repo.update_last_login(user.id) is True
    await session.refresh(user)
    assert user.last_login is not None


@pytest.mark.asyncio
async def test_search_users(session):
    repo = UserRepository(session)
    await repo.create(
        {"email": "alice@x.com", "password_hash": "x", "first_name": "Alice", "last_name": "A"}
    )
    await repo.create(
        {"email": "bob@x.com", "password_hash": "x", "first_name": "Bob", "last_name": "B"}
    )
    results = await repo.search_users("alice")
    assert len(results) == 1
    assert results[0].email == "alice@x.com"


@pytest.mark.asyncio
async def test_soft_delete(session):
    repo = UserRepository(session)
    user = await repo.create(
        {"email": "a@b.com", "password_hash": "x", "first_name": "A", "last_name": "B"}
    )
    assert await repo.soft_delete(user.id) is True
    await session.refresh(user)
    assert user.is_active is False


@pytest.mark.asyncio
async def test_get_active_users(session):
    repo = UserRepository(session)
    active = await repo.create(
        {"email": "act@x.com", "password_hash": "x", "first_name": "A", "last_name": "A"}
    )
    inactive = await repo.create(
        {"email": "ina@x.com", "password_hash": "x", "first_name": "I", "last_name": "I"}
    )
    await repo.soft_delete(inactive.id)
    emails = {u.email for u in await repo.get_active_users()}
    assert active.email in emails
    assert inactive.email not in emails


@pytest.mark.asyncio
async def test_get_by_id_with_roles(session):
    repo = UserRepository(session)
    user = await repo.create(
        {"email": "r@x.com", "password_hash": "x", "first_name": "R", "last_name": "R"}
    )
    fetched = await repo.get_by_id_with_roles(user.id)
    assert fetched is not None
    assert fetched.id == user.id
    assert list(fetched.user_roles) == []


@pytest.mark.asyncio
async def test_create_with_roles(session):
    from src.app.models.role import Role

    role = Role(name="admin", is_active=True)
    session.add(role)
    await session.commit()
    await session.refresh(role)

    repo = UserRepository(session)
    user = await repo.create_with_roles(
        {"email": "wr@x.com", "password_hash": "x", "first_name": "W", "last_name": "R"},
        role_ids=[role.id],
    )
    assert user is not None
    fetched = await repo.get_by_id_with_roles(user.id)
    assert fetched is not None
    assert len(list(fetched.user_roles)) == 1


@pytest.mark.asyncio
async def test_update_last_login_missing_user(session):
    repo = UserRepository(session)
    assert await repo.update_last_login(uuid4()) is False


@pytest.mark.asyncio
async def test_soft_delete_missing_user(session):
    repo = UserRepository(session)
    assert await repo.soft_delete(uuid4()) is False
