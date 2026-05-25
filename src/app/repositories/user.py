"""Async user repository."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from src.app.core.logging import get_logger
from src.app.core.security import verify_password
from src.app.models.user import User
from src.app.models.user_role import UserRole
from src.app.repositories.base import BaseRepository

logger = get_logger(__name__)


class UserRepository(BaseRepository[User]):
    """User repository with authentication-specific operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> User | None:
        try:
            result = await self.db.execute(select(User).where(User.email == email))
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error getting user by email={email}: {e}")
            return None

    async def get_by_id_with_roles(self, user_id: UUID) -> User | None:
        try:
            stmt = (
                select(User)
                .options(joinedload(User.user_roles).joinedload(UserRole.role))
                .where(User.id == user_id)
            )
            result = await self.db.execute(stmt)
            return result.unique().scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error getting user with roles id={user_id}: {e}")
            return None

    async def create_with_roles(
        self, user_data: dict[str, Any], role_ids: list[UUID]
    ) -> User | None:
        try:
            user = await self.create(user_data)
            if user is None:
                return None
            for role_id in role_ids:
                self.db.add(
                    UserRole(
                        user_id=user.id,
                        role_id=role_id,
                        assigned_by_id=user.id,
                    )
                )
            await self.db.commit()
            await self.db.refresh(user)
            return user
        except SQLAlchemyError as e:
            logger.error(f"Error creating user with roles: {e}")
            await self.db.rollback()
            return None

    async def update_last_login(self, user_id: UUID) -> bool:
        try:
            user = await self.get_by_id(user_id)
            if user is None:
                return False
            user.last_login = datetime.now(UTC)
            await self.db.commit()
            return True
        except SQLAlchemyError as e:
            logger.error(f"Error updating last_login id={user_id}: {e}")
            await self.db.rollback()
            return False

    async def verify_password(self, user: User, password: str) -> bool:
        if user is None or not user.password_hash:
            return False
        return verify_password(password, user.password_hash)

    async def search_users(self, query: str, skip: int = 0, limit: int = 100) -> list[User]:
        try:
            stmt = (
                select(User)
                .where(
                    or_(
                        User.email.ilike(f"%{query}%"),
                        User.first_name.ilike(f"%{query}%"),
                        User.last_name.ilike(f"%{query}%"),
                    )
                )
                .offset(skip)
                .limit(limit)
            )
            result = await self.db.execute(stmt)
            return list(result.scalars().all())
        except SQLAlchemyError as e:
            logger.error(f"Error searching users q={query!r}: {e}")
            return []

    async def get_active_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        try:
            stmt = select(User).where(User.is_active.is_(True)).offset(skip).limit(limit)
            result = await self.db.execute(stmt)
            return list(result.scalars().all())
        except SQLAlchemyError as e:
            logger.error(f"Error getting active users: {e}")
            return []

    async def soft_delete(self, user_id: UUID) -> bool:
        try:
            user = await self.get_by_id(user_id)
            if user is None:
                return False
            user.is_active = False
            await self.db.commit()
            return True
        except SQLAlchemyError as e:
            logger.error(f"Error soft-deleting user id={user_id}: {e}")
            await self.db.rollback()
            return False
