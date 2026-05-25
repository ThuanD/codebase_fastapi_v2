"""Base Pydantic schemas for request/response patterns."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    """Base schema with ORM mode enabled."""

    model_config = ConfigDict(from_attributes=True)


class TimestampSchema(BaseSchema):
    """Schema with created_at / updated_at timestamps."""

    created_at: datetime | None = None
    updated_at: datetime | None = None


class ResponseSchema(BaseSchema):
    """Standard API response wrapper."""

    success: bool = True
    message: str = ""
    data: Any | None = None


class ErrorSchema(BaseSchema):
    """Standard error response."""

    success: bool = False
    error_code: str = ""
    message: str = ""
    details: dict[str, Any] | None = None
