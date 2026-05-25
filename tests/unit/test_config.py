"""Tests for application configuration loading."""

import os
from unittest.mock import patch

import pytest
from pydantic import ValidationError

from src.app.core.config import Settings

REQUIRED_ENV = {
    "DATABASE_URL": "postgresql://u:p@localhost:5432/testdb",
    "REDIS_URL": "redis://localhost:6379/0",
    "SECRET_KEY": "a" * 32,
    "CELERY_BROKER_URL": "redis://localhost:6379/1",
    "CELERY_RESULT_BACKEND": "redis://localhost:6379/2",
}


def test_settings_load_with_required_env():
    with patch.dict(os.environ, REQUIRED_ENV, clear=True):
        s = Settings(_env_file=None)
        assert s.DATABASE_URL == REQUIRED_ENV["DATABASE_URL"]
        assert s.DEBUG is False
        assert s.APP_NAME == "FastAPI Boilerplate"


def test_settings_missing_required_raises():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValidationError):
            Settings(_env_file=None)


def test_secret_key_must_be_at_least_32_chars():
    env = {**REQUIRED_ENV, "SECRET_KEY": "short"}
    with patch.dict(os.environ, env, clear=True):
        with pytest.raises(ValidationError) as exc:
            Settings(_env_file=None)
        assert "SECRET_KEY" in str(exc.value)


def test_allowed_origins_parses_comma_separated_string():
    """Bug repro: current code has @validator OUTSIDE the class → dead code.
    A comma-separated env string should split into a list."""
    env = {
        **REQUIRED_ENV,
        "ALLOWED_ORIGINS": "http://a.com,http://b.com,http://c.com",
    }
    with patch.dict(os.environ, env, clear=True):
        s = Settings(_env_file=None)
        assert s.ALLOWED_ORIGINS == ["http://a.com", "http://b.com", "http://c.com"]


def test_allowed_origins_accepts_json_list():
    env = {
        **REQUIRED_ENV,
        "ALLOWED_ORIGINS": '["http://a.com","http://b.com"]',
    }
    with patch.dict(os.environ, env, clear=True):
        s = Settings(_env_file=None)
        assert s.ALLOWED_ORIGINS == ["http://a.com", "http://b.com"]


def test_debug_coerces_truthy_string():
    env = {**REQUIRED_ENV, "DEBUG": "true"}
    with patch.dict(os.environ, env, clear=True):
        s = Settings(_env_file=None)
        assert s.DEBUG is True
