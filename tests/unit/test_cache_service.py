"""Unit tests for the Redis CacheService (with a fake client)."""

from typing import Any

import pytest

from src.app.services.cache import CacheService


class FakeRedis:
    """Minimal async stand-in for redis.asyncio.Redis."""

    def __init__(self, *, fail: bool = False) -> None:
        self.store: dict[str, Any] = {}
        self.fail = fail
        self.closed = False

    async def ping(self) -> bool:
        if self.fail:
            raise ConnectionError("down")
        return True

    async def get(self, key: str) -> Any:
        if self.fail:
            raise ConnectionError("down")
        return self.store.get(key)

    async def set(self, key: str, value: str) -> None:
        if self.fail:
            raise ConnectionError("down")
        self.store[key] = value

    async def setex(self, key: str, ttl: int, value: str) -> None:
        self.store[key] = value

    async def delete(self, key: str) -> None:
        if self.fail:
            raise ConnectionError("down")
        self.store.pop(key, None)

    async def exists(self, key: str) -> int:
        if self.fail:
            raise ConnectionError("down")
        return 1 if key in self.store else 0

    async def close(self) -> None:
        self.closed = True


@pytest.fixture
def service() -> CacheService:
    svc = CacheService()
    svc.redis_client = FakeRedis()  # type: ignore[assignment]
    return svc


@pytest.mark.asyncio
async def test_ping(service: CacheService) -> None:
    assert await service.ping() is True


@pytest.mark.asyncio
async def test_set_get_roundtrip(service: CacheService) -> None:
    assert await service.set("k", "v") is True
    assert await service.get("k") == "v"


@pytest.mark.asyncio
async def test_set_with_ttl(service: CacheService) -> None:
    assert await service.set("k", "v", ttl=60) is True
    assert await service.get("k") == "v"


@pytest.mark.asyncio
async def test_exists(service: CacheService) -> None:
    await service.set("k", "v")
    assert await service.exists("k") == 1
    assert await service.exists("missing") == 0


@pytest.mark.asyncio
async def test_delete(service: CacheService) -> None:
    await service.set("k", "v")
    assert await service.delete("k") is True
    assert await service.get("k") is None


@pytest.mark.asyncio
async def test_disconnect(service: CacheService) -> None:
    client = service.redis_client
    await service.disconnect()
    assert client.closed is True  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_errors_are_swallowed() -> None:
    svc = CacheService()
    svc.redis_client = FakeRedis(fail=True)  # type: ignore[assignment]
    assert await svc.get("k") is None
    assert await svc.set("k", "v") is False
    assert await svc.delete("k") is False
    assert await svc.exists("k") == 0
    with pytest.raises(ConnectionError):
        await svc.ping()
