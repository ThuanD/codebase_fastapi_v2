"""Async database fixtures for integration tests.

These complement the root ``conftest.py`` fixtures with richer seeded data.
Only import these in tests that need pre-populated rows — most unit tests
should use the lighter ``conftest.py`` fixtures.
"""

from __future__ import annotations

import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.app.core.security import get_password_hash
from src.app.models.base import Base
from src.app.models.role import Role
from src.app.models.user import User


@pytest_asyncio.fixture
async def populated_engine() -> AsyncEngine:
    """In-memory async engine with tables created."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def populated_session(populated_engine: AsyncEngine) -> AsyncSession:
    """Async session pre-loaded with sample roles and users."""
    maker = async_sessionmaker(populated_engine, expire_on_commit=False)
    async with maker() as session:
        # Roles
        admin_role = Role(name="admin", description="Administrator")
        user_role = Role(name="user", description="Standard user")
        session.add_all([admin_role, user_role])
        await session.commit()

        # Users
        admin = User(
            email="admin@example.com",
            password_hash=get_password_hash("AdminPass1!"),
            first_name="Admin",
            last_name="User",
            is_active=True,
            is_verified=True,
        )
        regular = User(
            email="user@example.com",
            password_hash=get_password_hash("UserPass1!"),
            first_name="Regular",
            last_name="User",
            is_active=True,
        )
        inactive = User(
            email="inactive@example.com",
            password_hash=get_password_hash("InactivePass1!"),
            first_name="Inactive",
            last_name="User",
            is_active=False,
        )
        session.add_all([admin, regular, inactive])
        await session.commit()

        yield session
