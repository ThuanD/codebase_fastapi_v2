"""Data access layer — one repository per aggregate root."""

from src.app.repositories.base import BaseRepository
from src.app.repositories.user import UserRepository

__all__ = ["BaseRepository", "UserRepository"]
