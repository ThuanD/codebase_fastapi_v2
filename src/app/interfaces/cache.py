"""
Cache service interface for abstraction and testing.
"""

from collections.abc import Callable
from typing import Any, Protocol

from src.app.interfaces.result import Result


class ICacheService(Protocol):
    """Interface for cache service operations."""

    def get(self, key: str) -> Any | None:
        """Get value from cache."""
        ...

    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in cache with TTL (in seconds)."""
        ...

    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        ...

    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        ...

    def expire(self, key: str, ttl: int) -> bool:
        """Set expiration for existing key."""
        ...

    def increment(self, key: str, amount: int = 1) -> int | None:
        """Increment numeric value."""
        ...

    def decrement(self, key: str, amount: int = 1) -> int | None:
        """Decrement numeric value."""
        ...

    def get_ttl(self, key: str) -> int | None:
        """Get remaining TTL for key."""
        ...

    def clear(self) -> bool:
        """Clear all cache entries."""
        ...

    def keys(self, pattern: str = "*") -> list[str]:
        """Get keys matching pattern."""
        ...

    def mget(self, keys: list[str]) -> dict[str, Any]:
        """Get multiple values."""
        ...

    def mset(self, mapping: dict[str, Any], ttl: int = 3600) -> bool:
        """Set multiple values."""
        ...


class ICacheServiceAsync(Protocol):
    """Async interface for cache service operations."""

    async def get(self, key: str) -> Any | None:
        """Get value from cache asynchronously."""
        ...

    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in cache with TTL asynchronously."""
        ...

    async def delete(self, key: str) -> bool:
        """Delete key from cache asynchronously."""
        ...

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache asynchronously."""
        ...

    async def expire(self, key: str, ttl: int) -> bool:
        """Set expiration for existing key asynchronously."""
        ...

    async def increment(self, key: str, amount: int = 1) -> int | None:
        """Increment numeric value asynchronously."""
        ...

    async def decrement(self, key: str, amount: int = 1) -> int | None:
        """Decrement numeric value asynchronously."""
        ...

    async def get_ttl(self, key: str) -> int | None:
        """Get remaining TTL for key asynchronously."""
        ...

    async def clear(self) -> bool:
        """Clear all cache entries asynchronously."""
        ...

    async def keys(self, pattern: str = "*") -> list[str]:
        """Get keys matching pattern asynchronously."""
        ...

    async def mget(self, keys: list[str]) -> dict[str, Any]:
        """Get multiple values asynchronously."""
        ...

    async def mset(self, mapping: dict[str, Any], ttl: int = 3600) -> bool:
        """Set multiple values asynchronously."""
        ...


class CacheServiceDecorator:
    """Decorator for adding caching to service methods."""

    def __init__(self, cache_service: ICacheService) -> None:
        self.cache_service = cache_service

    def cache_result(
        self, key_prefix: str, ttl: int = 3600
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator to cache method results."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                # Generate cache key
                cache_key = f"{key_prefix}:{hash(str(args) + str(kwargs))}"

                # Try to get from cache
                cached_result = self.cache_service.get(cache_key)
                if cached_result is not None:
                    return cached_result

                # Execute function and cache result
                result = func(*args, **kwargs)
                self.cache_service.set(cache_key, result, ttl)
                return result

            return wrapper

        return decorator

    def cache_invalidate(
        self, key_pattern: str
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator to invalidate cache after method execution."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                result = func(*args, **kwargs)

                # Invalidate matching keys
                keys = self.cache_service.keys(key_pattern)
                for key in keys:
                    self.cache_service.delete(key)

                return result

            return wrapper

        return decorator


class CacheKeyBuilder:
    """Utility class for building cache keys."""

    @staticmethod
    def user_key(user_id: str) -> str:
        """Build user cache key."""
        return f"user:{user_id}"

    @staticmethod
    def user_by_email_key(email: str) -> str:
        """Build user by email cache key."""
        return f"user:email:{email}"

    @staticmethod
    def user_session_key(user_id: str, session_id: str) -> str:
        """Build user session cache key."""
        return f"session:{user_id}:{session_id}"

    @staticmethod
    def task_key(task_id: str) -> str:
        """Build task cache key."""
        return f"task:{task_id}"

    @staticmethod
    def user_tasks_key(user_id: str) -> str:
        """Build user tasks list cache key."""
        return f"tasks:user:{user_id}"

    @staticmethod
    def role_key(role_id: str) -> str:
        """Build role cache key."""
        return f"role:{role_id}"

    @staticmethod
    def user_roles_key(user_id: str) -> str:
        """Build user roles cache key."""
        return f"roles:user:{user_id}"

    @staticmethod
    def rate_limit_key(identifier: str, window: int) -> str:
        """Build rate limit cache key."""
        return f"rate_limit:{identifier}:{window}"

    @staticmethod
    def metrics_key(metric_name: str) -> str:
        """Build metrics cache key."""
        return f"metrics:{metric_name}"

    @staticmethod
    def auth_token_key(token_hash: str) -> str:
        """Build auth token cache key."""
        return f"auth_token:{token_hash}"


class CacheConfig:
    """Configuration for cache operations."""

    # Default TTL values (in seconds)
    DEFAULT_TTL = 3600  # 1 hour
    SHORT_TTL = 300  # 5 minutes
    MEDIUM_TTL = 1800  # 30 minutes
    LONG_TTL = 7200  # 2 hours
    DAILY_TTL = 86400  # 24 hours

    # Cache key prefixes
    USER_PREFIX = "user"
    TASK_PREFIX = "task"
    ROLE_PREFIX = "role"
    SESSION_PREFIX = "session"
    AUTH_PREFIX = "auth"
    METRICS_PREFIX = "metrics"
    RATE_LIMIT_PREFIX = "rate_limit"

    # Cache sizes
    MAX_CACHE_SIZE = 10000
    MAX_USER_CACHE_SIZE = 1000
    MAX_TASK_CACHE_SIZE = 5000

    @classmethod
    def get_ttl_for_entity(cls, entity_type: str) -> int:
        """Get appropriate TTL for entity type."""
        ttl_mapping = {
            "user": cls.MEDIUM_TTL,
            "task": cls.SHORT_TTL,
            "role": cls.LONG_TTL,
            "session": cls.SHORT_TTL,
            "auth": cls.SHORT_TTL,
            "metrics": cls.DEFAULT_TTL,
        }
        return ttl_mapping.get(entity_type, cls.DEFAULT_TTL)

    @classmethod
    def get_max_size_for_entity(cls, entity_type: str) -> int:
        """Get max cache size for entity type."""
        size_mapping = {
            "user": cls.MAX_USER_CACHE_SIZE,
            "task": cls.MAX_TASK_CACHE_SIZE,
        }
        return size_mapping.get(entity_type, cls.MAX_CACHE_SIZE)


class CacheResult(Result[Any]):
    """Specialized Result class for cache operations."""

    @classmethod
    def cache_hit(cls, data: Any) -> "CacheResult":
        """Create a cache hit result."""
        return cls(_success=True, data=data, error=None)

    @classmethod
    def cache_miss(cls) -> "CacheResult":
        """Create a cache miss result."""
        return cls(_success=False, data=None, error="Cache miss")

    @classmethod
    def cache_error(cls, error: str) -> "CacheResult":
        """Create a cache error result."""
        return cls(_success=False, data=None, error=error)

    def is_cache_hit(self) -> bool:
        """Check if result is a cache hit."""
        return self.is_success()

    def is_cache_miss(self) -> bool:
        """Check if result is a cache miss."""
        return self.is_failure() and self.error == "Cache miss"

    def is_cache_error(self) -> bool:
        """Check if result is a cache error."""
        return self.is_failure() and self.error != "Cache miss"
