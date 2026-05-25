"""Tests for the async UserService."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from src.app.schemas.user import UserCreate, UserUpdate
from src.app.services.pagination import PaginationParams
from src.app.services.user import UserService


def _make_mock_user(**overrides):
    """Return a simple object that quacks like a User ORM instance."""
    from datetime import datetime
    from types import SimpleNamespace

    defaults = {
        "id": uuid4(),
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "is_active": True,
        "is_verified": False,
        "last_login": None,
        "created_at": datetime(2025, 1, 1),
        "updated_at": datetime(2025, 1, 1),
        "password_hash": "hashed",
    }
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


@pytest.fixture
def mock_repo():
    repo = AsyncMock()
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.create = AsyncMock(return_value=None)
    repo.update = AsyncMock(return_value=None)
    repo.delete = AsyncMock(return_value=False)
    repo.count = AsyncMock(return_value=0)
    repo.get_all = AsyncMock(return_value=[])
    repo.search_users = AsyncMock(return_value=[])
    return repo


@pytest.fixture
def service(mock_repo):
    return UserService(mock_repo)


# --- get_user_by_id --------------------------------------------------------


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_get_user_by_id_found(mock_cache, service, mock_repo):
    mock_cache.get = AsyncMock(return_value=None)
    mock_cache.set = AsyncMock()
    user = _make_mock_user()
    mock_repo.get_by_id.return_value = user

    result = await service.get_user_by_id(user.id)
    assert result is not None
    assert result.email == "test@example.com"
    assert result.first_name == "Test"


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_get_user_by_id_not_found(mock_cache, service, mock_repo):
    mock_cache.get = AsyncMock(return_value=None)
    mock_repo.get_by_id.return_value = None

    result = await service.get_user_by_id(uuid4())
    assert result is None


# --- get_user_by_email ------------------------------------------------------


@pytest.mark.asyncio
async def test_get_user_by_email_found(service, mock_repo):
    user = _make_mock_user(email="alice@test.com")
    mock_repo.get_by_email.return_value = user

    result = await service.get_user_by_email("alice@test.com")
    assert result is not None
    assert result.email == "alice@test.com"


@pytest.mark.asyncio
async def test_get_user_by_email_not_found(service, mock_repo):
    mock_repo.get_by_email.return_value = None
    result = await service.get_user_by_email("nobody@test.com")
    assert result is None


# --- create_user -----------------------------------------------------------


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_create_user_success(mock_cache, service, mock_repo):
    mock_cache.set = AsyncMock()
    mock_repo.get_by_email.return_value = None
    created = _make_mock_user(email="new@example.com")
    mock_repo.create.return_value = created

    data = UserCreate(
        email="new@example.com", password="Strong1!x", first_name="New", last_name="User"
    )
    result = await service.create_user(data)
    assert result is not None
    assert result.email == "new@example.com"


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_create_user_duplicate_email(mock_cache, service, mock_repo):
    mock_cache.get = AsyncMock(return_value=None)
    mock_repo.get_by_email.return_value = _make_mock_user()

    data = UserCreate(email="test@example.com", password="Strong1!x", first_name="X", last_name="Y")
    result = await service.create_user(data)
    assert result is None


# --- update_user -----------------------------------------------------------


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_update_user_success(mock_cache, service, mock_repo):
    mock_cache.set = AsyncMock()
    updated = _make_mock_user(first_name="Updated")
    mock_repo.update.return_value = updated

    result = await service.update_user(updated.id, UserUpdate(first_name="Updated"))
    assert result is not None
    assert result.first_name == "Updated"


@pytest.mark.asyncio
async def test_update_user_not_found(service, mock_repo):
    mock_repo.update.return_value = None
    result = await service.update_user(uuid4(), UserUpdate(first_name="X"))
    assert result is None


# --- delete_user -----------------------------------------------------------


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_delete_user_success(mock_cache, service, mock_repo):
    mock_cache.delete = AsyncMock()
    mock_repo.delete.return_value = True
    assert await service.delete_user(uuid4()) is True


@pytest.mark.asyncio
async def test_delete_user_not_found(service, mock_repo):
    mock_repo.delete.return_value = False
    assert await service.delete_user(uuid4()) is False


# --- get_users (paginated) --------------------------------------------------


@pytest.mark.asyncio
async def test_get_users_paginated(service, mock_repo):
    users = [_make_mock_user(email=f"u{i}@x.com") for i in range(3)]
    mock_repo.count.return_value = 3
    mock_repo.get_all.return_value = users

    result = await service.get_users(PaginationParams(page=1, size=10))
    assert result is not None
    assert result.total == 3
    assert len(result.items) == 3


@pytest.mark.asyncio
async def test_get_users_empty(service, mock_repo):
    mock_repo.count.return_value = 0
    mock_repo.get_all.return_value = []

    result = await service.get_users(PaginationParams(page=1, size=10))
    assert result is not None
    assert result.total == 0
    assert len(result.items) == 0


@pytest.mark.asyncio
@patch("src.app.services.user.cache_service")
async def test_get_user_by_id_cache_hit(mock_cache, service, mock_repo):
    from src.app.schemas.user import UserResponse

    user = _make_mock_user(email="cached@x.com")
    cached_json = UserResponse.model_validate(user, from_attributes=True).model_dump_json()
    mock_cache.get = AsyncMock(return_value=cached_json)

    result = await service.get_user_by_id(user.id)
    assert result is not None
    assert result.email == "cached@x.com"
    mock_repo.get_by_id.assert_not_called()


@pytest.mark.asyncio
async def test_search_users(service, mock_repo):
    mock_repo.search_users.return_value = [_make_mock_user(email="found@x.com")]
    result = await service.search_users("found", PaginationParams(page=1, size=10))
    assert result is not None
    assert result.total == 1
    assert result.items[0].email == "found@x.com"
