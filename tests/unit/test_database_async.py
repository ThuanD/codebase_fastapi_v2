"""Tests for the async database module."""

import os
from unittest.mock import patch

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

TEST_ENV = {
    "DATABASE_URL": "sqlite+aiosqlite:///:memory:",
    "REDIS_URL": "redis://localhost:6379/0",
    "SECRET_KEY": "a" * 32,
    "CELERY_BROKER_URL": "redis://localhost:6379/1",
    "CELERY_RESULT_BACKEND": "redis://localhost:6379/2",
}


@pytest.fixture(autouse=True)
def _clear_settings_cache():
    """Re-import the settings module so DATABASE_URL is read fresh."""
    import importlib

    with patch.dict(os.environ, TEST_ENV, clear=True):
        import src.app.core.config as cfg

        importlib.reload(cfg)
        import src.app.core.database as db

        importlib.reload(db)
        yield


def test_engine_is_async():
    from src.app.core.database import engine

    assert isinstance(engine, AsyncEngine)


def test_session_factory_returns_async_session():
    from src.app.core.database import AsyncSessionLocal

    session = AsyncSessionLocal()
    assert isinstance(session, AsyncSession)


@pytest.mark.asyncio
async def test_get_database_session_yields_async_session():
    from src.app.core.database import get_database_session

    gen = get_database_session()
    session = await anext(gen)
    try:
        assert isinstance(session, AsyncSession)
    finally:
        with pytest.raises(StopAsyncIteration):
            await anext(gen)


@pytest.mark.asyncio
async def test_session_rolls_back_on_exception():
    from src.app.core.database import get_database_session

    gen = get_database_session()
    session = await anext(gen)
    await session.execute(__import__("sqlalchemy").text("SELECT 1"))
    # Simulate generator being closed via exception
    with pytest.raises(RuntimeError):
        await gen.athrow(RuntimeError("boom"))
