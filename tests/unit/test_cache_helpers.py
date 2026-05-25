"""Unit tests for cache key building, config, and CacheResult."""

from src.app.interfaces.cache import CacheConfig, CacheKeyBuilder, CacheResult


class TestCacheKeyBuilder:
    def test_user_key(self) -> None:
        assert CacheKeyBuilder.user_key("42") == "user:42"

    def test_user_by_email_key(self) -> None:
        assert CacheKeyBuilder.user_by_email_key("a@b.com") == "user:email:a@b.com"

    def test_session_key(self) -> None:
        assert CacheKeyBuilder.user_session_key("u", "s") == "session:u:s"

    def test_task_key(self) -> None:
        assert CacheKeyBuilder.task_key("7") == "task:7"

    def test_user_tasks_key(self) -> None:
        assert CacheKeyBuilder.user_tasks_key("u") == "tasks:user:u"

    def test_role_key(self) -> None:
        assert CacheKeyBuilder.role_key("r") == "role:r"

    def test_user_roles_key(self) -> None:
        assert CacheKeyBuilder.user_roles_key("u") == "roles:user:u"

    def test_rate_limit_key(self) -> None:
        assert CacheKeyBuilder.rate_limit_key("ip", 60) == "rate_limit:ip:60"

    def test_metrics_key(self) -> None:
        assert CacheKeyBuilder.metrics_key("m") == "metrics:m"

    def test_auth_token_key(self) -> None:
        assert CacheKeyBuilder.auth_token_key("h") == "auth_token:h"


class TestCacheConfig:
    def test_ttl_known_entity(self) -> None:
        assert CacheConfig.get_ttl_for_entity("task") == CacheConfig.SHORT_TTL

    def test_ttl_unknown_entity_defaults(self) -> None:
        assert CacheConfig.get_ttl_for_entity("unknown") == CacheConfig.DEFAULT_TTL

    def test_max_size_known(self) -> None:
        assert CacheConfig.get_max_size_for_entity("user") == CacheConfig.MAX_USER_CACHE_SIZE

    def test_max_size_unknown_defaults(self) -> None:
        assert CacheConfig.get_max_size_for_entity("x") == CacheConfig.MAX_CACHE_SIZE


class TestCacheResult:
    def test_cache_hit(self) -> None:
        r = CacheResult.cache_hit({"k": "v"})
        assert r.is_cache_hit()
        assert not r.is_cache_miss()
        assert r.get_data() == {"k": "v"}

    def test_cache_miss(self) -> None:
        r = CacheResult.cache_miss()
        assert r.is_cache_miss()
        assert not r.is_cache_hit()
        assert not r.is_cache_error()

    def test_cache_error(self) -> None:
        r = CacheResult.cache_error("redis down")
        assert r.is_cache_error()
        assert not r.is_cache_miss()
        assert r.get_error() == "redis down"
