"""
Pagination utilities for API responses.
"""

from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Query


class PaginationParams(BaseModel):
    """Pagination parameters for API requests."""

    page: int = 1
    size: int = 20

    @property
    def offset(self) -> int:
        """Calculate offset for database query."""
        return (self.page - 1) * self.size

    @property
    def limit(self) -> int:
        """Get limit for database query."""
        return self.size


class PaginatedResponse[T](BaseModel):
    """Paginated response schema."""

    items: list[T]
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        params: PaginationParams,
    ) -> "PaginatedResponse[T]":
        """Create paginated response from items and total count."""
        pages = (total + params.size - 1) // params.size
        return cls(
            items=items,
            total=total,
            page=params.page,
            size=params.size,
            pages=pages,
        )


def paginate_query(query: Query[Any], params: PaginationParams) -> Query[Any]:
    """Apply pagination to a SQLAlchemy query."""
    return query.offset(params.offset).limit(params.limit)
