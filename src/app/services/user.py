"""User service: CRUD over UserRepository with a thin cache pass."""

from __future__ import annotations

import json
from typing import Any
from uuid import UUID

from src.app.core.config import settings
from src.app.core.logging import get_logger
from src.app.core.security import get_password_hash
from src.app.repositories.user import UserRepository
from src.app.schemas.user import UserCreate, UserResponse, UserUpdate
from src.app.services.cache import cache_service
from src.app.services.pagination import PaginatedResponse, PaginationParams

logger = get_logger(__name__)


def _user_key(user_id: str | UUID) -> str:
    return f"user:{user_id}"


def _email_key(email: str) -> str:
    return f"user:email:{email}"


class UserService:
    """User service for CRUD operations with caching."""

    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repo = user_repository

    async def get_user_by_id(self, user_id: UUID) -> UserResponse | None:
        cached = await cache_service.get(_user_key(user_id))
        if cached:
            return UserResponse.model_validate(json.loads(cached))

        user = await self.user_repo.get_by_id(user_id)
        if user is None:
            return None
        resp = UserResponse.model_validate(user, from_attributes=True)
        await cache_service.set(
            _user_key(user_id),
            resp.model_dump_json(),
            ttl=settings.REDIS_CACHE_TTL,
        )
        return resp

    async def get_user_by_email(self, email: str) -> UserResponse | None:
        user = await self.user_repo.get_by_email(email)
        if user is None:
            return None
        return UserResponse.model_validate(user, from_attributes=True)

    async def create_user(self, user_data: UserCreate) -> UserResponse | None:
        existing = await self.user_repo.get_by_email(user_data.email)
        if existing is not None:
            logger.warning(f"Attempt to create existing user: {user_data.email}")
            return None
        payload = user_data.model_dump()
        payload["password_hash"] = get_password_hash(payload.pop("password"))
        user = await self.user_repo.create(payload)
        if user is None:
            return None
        resp = UserResponse.model_validate(user, from_attributes=True)
        await cache_service.set(
            _user_key(user.id),
            resp.model_dump_json(),
            ttl=settings.REDIS_CACHE_TTL,
        )
        return resp

    async def update_user(self, user_id: UUID, user_data: UserUpdate) -> UserResponse | None:
        user = await self.user_repo.update(user_id, user_data.model_dump(exclude_unset=True))
        if user is None:
            return None
        resp = UserResponse.model_validate(user, from_attributes=True)
        await cache_service.set(
            _user_key(user_id),
            resp.model_dump_json(),
            ttl=settings.REDIS_CACHE_TTL,
        )
        return resp

    async def delete_user(self, user_id: UUID) -> bool:
        success = await self.user_repo.delete(user_id)
        if success:
            await cache_service.delete(_user_key(user_id))
        return success

    async def get_users(
        self,
        params: PaginationParams,
        filters: dict[str, Any] | None = None,
    ) -> PaginatedResponse[UserResponse] | None:
        try:
            total = await self.user_repo.count(filters)
            users = await self.user_repo.get_all(
                skip=params.offset, limit=params.size, filters=filters
            )
            items = [UserResponse.model_validate(u, from_attributes=True) for u in users]
            return PaginatedResponse.create(items, total, params)
        except Exception as e:
            logger.error(f"Error listing users: {e}")
            return None

    async def search_users(
        self, query: str, params: PaginationParams
    ) -> PaginatedResponse[UserResponse] | None:
        try:
            users = await self.user_repo.search_users(query, skip=params.offset, limit=params.size)
            total = len(users)  # naive; Plan 3 can add a separate count query
            items = [UserResponse.model_validate(u, from_attributes=True) for u in users]
            return PaginatedResponse.create(items, total, params)
        except Exception as e:
            logger.error(f"Error searching users: {e}")
            return None
