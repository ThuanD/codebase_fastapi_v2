"""
Cache service for Redis operations.
"""

from collections.abc import Awaitable
from typing import Any

import redis.asyncio as aioredis
from redis.asyncio import Redis

from src.app.core.config import settings
from src.app.core.logging import get_logger

logger = get_logger(__name__)


class CacheService:
    """Redis cache service."""

    def __init__(self) -> None:
        """Initialize cache service."""
        self.redis_client: Redis | None = None
        self._connected = False

    async def connect(self) -> Redis:
        """Connect to Redis."""
        try:
            client: Redis = aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=2.0,
                socket_timeout=2.0,
            )
            self.redis_client = client
            self._connected = True
            logger.info("Connected to Redis cache")
            return client
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise

    async def _get_client(self) -> Redis:
        """Return connected Redis client, connecting if necessary."""
        if self.redis_client is None:
            return await self.connect()
        return self.redis_client

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self.redis_client:
            await self.redis_client.close()
            self._connected = False
            logger.info("Disconnected from Redis cache")

    async def ping(self) -> bool:
        """Ping Redis to check connection."""
        client = await self._get_client()
        try:
            raw: Awaitable[bool] | bool = client.ping()
            if isinstance(raw, Awaitable):
                return await raw
            return raw
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            raise

    async def get(self, key: str) -> Any:
        """Get value from cache."""
        client = await self._get_client()
        try:
            return await client.get(key)
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            return None

    async def set(self, key: str, value: str, ttl: int | None = None) -> bool:
        """Set value in cache."""
        client = await self._get_client()
        try:
            if ttl:
                await client.setex(key, ttl, value)
            else:
                await client.set(key, value)
            return True
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        client = await self._get_client()
        try:
            await client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False

    async def exists(self, key: str) -> int:
        """Check if key exists in cache."""
        client = await self._get_client()
        try:
            result: int = await client.exists(key)
            return result
        except Exception as e:
            logger.error(f"Cache exists error for key {key}: {e}")
            return 0


# Global cache service instance
cache_service = CacheService()
