"""Base async repository with common CRUD operations."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.core.logging import get_logger
from src.app.models.base import BaseModel

logger = get_logger(__name__)


class BaseRepository[ModelType: BaseModel]:
    """Async repository exposing the common CRUD shape.

    Subclasses add aggregate-specific queries (e.g. `UserRepository.get_by_email`).
    """

    def __init__(self, model: type[ModelType], db: AsyncSession) -> None:
        self.model = model
        self.db = db

    async def get_by_id(self, entity_id: UUID) -> ModelType | None:
        try:
            result = await self.db.execute(select(self.model).where(self.model.id == entity_id))
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            logger.error(f"Error getting {self.model.__name__} by id={entity_id}: {e}")
            return None

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: dict[str, Any] | None = None,
    ) -> list[ModelType]:
        try:
            stmt = select(self.model)
            if filters:
                for key, value in filters.items():
                    if hasattr(self.model, key):
                        stmt = stmt.where(getattr(self.model, key) == value)
            stmt = stmt.offset(skip).limit(limit)
            result = await self.db.execute(stmt)
            return list(result.scalars().all())
        except SQLAlchemyError as e:
            logger.error(f"Error listing {self.model.__name__}: {e}")
            return []

    async def create(self, entity_data: dict[str, Any]) -> ModelType | None:
        try:
            entity = self.model(**entity_data)
            self.db.add(entity)
            await self.db.commit()
            await self.db.refresh(entity)
            return entity
        except SQLAlchemyError as e:
            logger.error(f"Error creating {self.model.__name__}: {e}")
            await self.db.rollback()
            return None

    async def update(self, entity_id: UUID, entity_data: dict[str, Any]) -> ModelType | None:
        try:
            entity = await self.get_by_id(entity_id)
            if entity is None:
                return None
            for key, value in entity_data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            await self.db.commit()
            await self.db.refresh(entity)
            return entity
        except SQLAlchemyError as e:
            logger.error(f"Error updating {self.model.__name__} id={entity_id}: {e}")
            await self.db.rollback()
            return None

    async def delete(self, entity_id: UUID) -> bool:
        try:
            entity = await self.get_by_id(entity_id)
            if entity is None:
                return False
            await self.db.delete(entity)
            await self.db.commit()
            return True
        except SQLAlchemyError as e:
            logger.error(f"Error deleting {self.model.__name__} id={entity_id}: {e}")
            await self.db.rollback()
            return False

    async def count(self, filters: dict[str, Any] | None = None) -> int:
        try:
            from sqlalchemy import func

            stmt = select(func.count()).select_from(self.model)
            if filters:
                for key, value in filters.items():
                    if hasattr(self.model, key):
                        stmt = stmt.where(getattr(self.model, key) == value)
            result = await self.db.execute(stmt)
            return int(result.scalar_one())
        except SQLAlchemyError as e:
            logger.error(f"Error counting {self.model.__name__}: {e}")
            return 0
