"""Async database engine + session factory.

Prod uses `postgresql+asyncpg://...` via `settings.DATABASE_URL`.
Tests use `sqlite+aiosqlite:///:memory:` (configured in `tests/conftest.py`).
Sync migrations (Alembic offline) run via `psycopg2` against the same
PostgreSQL URL (Alembic env.py swaps drivers internally).
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.app.core.config import settings


def _build_engine() -> AsyncEngine:
    """Build the async engine.

    SQLite (aiosqlite) uses a StaticPool and does not accept pool_size /
    max_overflow kwargs. Only pass pool tuning for non-sqlite URLs.
    """
    kwargs: dict[str, Any] = {"echo": settings.DEBUG}
    if not settings.DATABASE_URL.startswith("sqlite"):
        kwargs["pool_size"] = settings.DATABASE_POOL_SIZE
        kwargs["max_overflow"] = settings.DATABASE_MAX_OVERFLOW
        kwargs["pool_pre_ping"] = True
    return create_async_engine(settings.DATABASE_URL, **kwargs)


engine: AsyncEngine = _build_engine()

AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


async def get_database_session() -> AsyncGenerator[AsyncSession]:
    """FastAPI dependency that yields an AsyncSession per request.

    Rolls back on exception; closes on exit.
    """
    session = AsyncSessionLocal()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
