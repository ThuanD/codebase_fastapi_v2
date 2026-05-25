"""
Repository interfaces for better abstraction and testing.
"""

from __future__ import annotations

import builtins
from typing import Any, Protocol
from uuid import UUID

from src.app.models.role import Role
from src.app.models.task import Task
from src.app.models.user import User


class IUserRepository(Protocol):
    """Interface for user repository operations."""

    def get_by_id(self, user_id: UUID) -> User | None:
        """Get user by ID."""
        ...

    def get_by_email(self, email: str) -> User | None:
        """Get user by email."""
        ...

    def create(self, user_data: dict[str, Any]) -> User | None:
        """Create a new user."""
        ...

    def create_with_roles(self, user_data: dict[str, Any], role_ids: list[UUID]) -> User | None:
        """Create a new user with assigned roles."""
        ...

    def update(self, user_id: UUID, user_data: dict[str, Any]) -> User | None:
        """Update user information."""
        ...

    def delete(self, user_id: UUID) -> bool:
        """Delete a user."""
        ...

    def list(self, skip: int = 0, limit: int = 100) -> list[User]:
        """List users with pagination."""
        ...

    def count(self) -> int:
        """Count total users."""
        ...

    def get_by_username(self, username: str) -> User | None:
        """Get user by username."""
        ...

    def email_exists(self, email: str) -> bool:
        """Check if email exists."""
        ...

    def update_password(self, user_id: UUID, hashed_password: str) -> bool:
        """Update user password."""
        ...

    def get_active_users(self, skip: int = 0, limit: int = 100) -> builtins.list[User]:
        """Get active users with pagination."""
        ...

    def get_admin_users(self, skip: int = 0, limit: int = 100) -> builtins.list[User]:
        """Get admin users with pagination."""
        ...


class ITaskRepository(Protocol):
    """Interface for task repository operations."""

    def get_by_id(self, task_id: UUID) -> Task | None:
        """Get task by ID."""
        ...

    def create(self, task_data: dict[str, Any]) -> Task | None:
        """Create a new task."""
        ...

    def update(self, task_id: UUID, task_data: dict[str, Any]) -> Task | None:
        """Update task information."""
        ...

    def delete(self, task_id: UUID) -> bool:
        """Delete a task."""
        ...

    def list(self, skip: int = 0, limit: int = 100) -> list[Task]:
        """List tasks with pagination."""
        ...

    def count(self) -> int:
        """Count total tasks."""
        ...

    def get_by_user_id(self, user_id: UUID, skip: int = 0, limit: int = 100) -> builtins.list[Task]:
        """Get tasks by user ID with pagination."""
        ...

    def get_by_status(self, status: str, skip: int = 0, limit: int = 100) -> builtins.list[Task]:
        """Get tasks by status with pagination."""
        ...

    def get_by_priority(
        self, priority: str, skip: int = 0, limit: int = 100
    ) -> builtins.list[Task]:
        """Get tasks by priority with pagination."""
        ...

    def get_overdue_tasks(self, skip: int = 0, limit: int = 100) -> builtins.list[Task]:
        """Get overdue tasks with pagination."""
        ...

    def search_tasks(self, query: str, skip: int = 0, limit: int = 100) -> builtins.list[Task]:
        """Search tasks by title or description."""
        ...

    def count_by_user_id(self, user_id: UUID) -> int:
        """Count tasks by user ID."""
        ...

    def count_by_status(self, status: str) -> int:
        """Count tasks by status."""
        ...


class IRoleRepository(Protocol):
    """Interface for role repository operations."""

    def get_by_id(self, role_id: UUID) -> Role | None:
        """Get role by ID."""
        ...

    def get_by_name(self, name: str) -> Role | None:
        """Get role by name."""
        ...

    def create(self, role_data: dict[str, Any]) -> Role | None:
        """Create a new role."""
        ...

    def update(self, role_id: UUID, role_data: dict[str, Any]) -> Role | None:
        """Update role information."""
        ...

    def delete(self, role_id: UUID) -> bool:
        """Delete a role."""
        ...

    def list(self, skip: int = 0, limit: int = 100) -> list[Role]:
        """List roles with pagination."""
        ...

    def count(self) -> int:
        """Count total roles."""
        ...

    def get_active_roles(self, skip: int = 0, limit: int = 100) -> builtins.list[Role]:
        """Get active roles with pagination."""
        ...

    def name_exists(self, name: str) -> bool:
        """Check if role name exists."""
        ...

    def get_user_roles(self, user_id: UUID) -> builtins.list[Role]:
        """Get roles assigned to a user."""
        ...

    def assign_role_to_user(self, user_id: UUID, role_id: UUID) -> bool:
        """Assign a role to a user."""
        ...

    def remove_role_from_user(self, user_id: UUID, role_id: UUID) -> bool:
        """Remove a role from a user."""
        ...

    def get_role_permissions(self, role_id: UUID) -> builtins.list[Any]:
        """Get permissions for a role."""
        ...


class IRepository(Protocol):
    """Base repository interface with common operations."""

    def get_by_id(self, entity_id: UUID) -> Any | None:
        """Get entity by ID."""
        ...

    def create(self, entity_data: dict[str, Any]) -> Any | None:
        """Create a new entity."""
        ...

    def update(self, entity_id: UUID, entity_data: dict[str, Any]) -> Any | None:
        """Update entity information."""
        ...

    def delete(self, entity_id: UUID) -> bool:
        """Delete an entity."""
        ...

    def list(self, skip: int = 0, limit: int = 100) -> list[Any]:
        """List entities with pagination."""
        ...

    def count(self) -> int:
        """Count total entities."""
        ...
