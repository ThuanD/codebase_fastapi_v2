"""Health check endpoints for container orchestration.

- ``/live`` -- is the process alive? (always 200 unless crashed)
- ``/ready`` -- can it serve traffic? (checks DB + Redis connectivity)
- ``/`` -- combined summary
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text

from src.app.core.database import AsyncSessionLocal
from src.app.core.logging import get_logger
from src.app.services.cache import cache_service

logger = get_logger(__name__)
router = APIRouter()


async def _check_db() -> tuple[bool, str]:
    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        return True, "connected"
    except Exception as e:
        logger.warning(f"DB health check failed: {e}")
        return False, str(e)


async def _check_redis() -> tuple[bool, str]:
    try:
        await cache_service.ping()
        return True, "connected"
    except Exception as e:
        logger.warning(f"Redis health check failed: {e}")
        return False, str(e)


@router.get("/")
async def health_check() -> dict[str, Any]:
    """Combined health: returns 200 always, but includes component status."""
    db_ok, db_msg = await _check_db()
    redis_ok, redis_msg = await _check_redis()
    return {
        "status": "healthy" if (db_ok and redis_ok) else "degraded",
        "components": {
            "database": {"status": "up" if db_ok else "down", "detail": db_msg},
            "redis": {"status": "up" if redis_ok else "down", "detail": redis_msg},
        },
    }


@router.get("/live")
async def liveness() -> dict[str, str]:
    """Liveness probe -- is the process running?"""
    return {"status": "alive"}


@router.get("/ready", response_model=None)
async def readiness() -> JSONResponse | dict[str, Any]:
    """Readiness probe -- can the app serve traffic?

    Returns 503 if any critical dependency is unreachable.
    """
    db_ok, db_msg = await _check_db()
    redis_ok, redis_msg = await _check_redis()
    body = {
        "status": "ready" if (db_ok and redis_ok) else "not_ready",
        "components": {
            "database": {"status": "up" if db_ok else "down", "detail": db_msg},
            "redis": {"status": "up" if redis_ok else "down", "detail": redis_msg},
        },
    }
    if not (db_ok and redis_ok):
        return JSONResponse(status_code=503, content=body)
    return body
