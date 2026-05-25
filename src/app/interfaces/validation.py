"""
Validation interfaces and validators for business rules.
"""

from __future__ import annotations

from typing import Any, Protocol

from src.app.interfaces.result import Result
from src.app.schemas.auth import LoginRequest, RegisterRequest
from src.app.schemas.task import TaskCreate, TaskUpdate
from src.app.schemas.user import UserCreate, UserUpdate


class IValidator(Protocol):
    """Base validator interface."""

    def validate(self, data: Any) -> Result[Any]:
        """Validate data and return Result."""
        ...


class IUserValidator(Protocol):
    """Interface for user validation operations."""

    def validate_registration(self, data: RegisterRequest) -> Result[RegisterRequest]:
        """Validate user registration data."""
        ...

    def validate_login(self, data: LoginRequest) -> Result[LoginRequest]:
        """Validate login data."""
        ...

    def validate_user_create(self, data: UserCreate) -> Result[UserCreate]:
        """Validate user creation data."""
        ...

    def validate_user_update(self, data: UserUpdate) -> Result[UserUpdate]:
        """Validate user update data."""
        ...

    def validate_email(self, email: str) -> Result[str]:
        """Validate email format and rules."""
        ...

    def validate_password(self, password: str) -> Result[str]:
        """Validate password strength and rules."""
        ...

    def validate_username(self, username: str) -> Result[str]:
        """Validate username format and rules."""
        ...


class ITaskValidator(Protocol):
    """Interface for task validation operations."""

    def validate_task_create(self, data: TaskCreate) -> Result[TaskCreate]:
        """Validate task creation data."""
        ...

    def validate_task_update(self, data: TaskUpdate) -> Result[TaskUpdate]:
        """Validate task update data."""
        ...

    def validate_title(self, title: str) -> Result[str]:
        """Validate task title."""
        ...

    def validate_description(self, description: str) -> Result[str]:
        """Validate task description."""
        ...

    def validate_priority(self, priority: str) -> Result[str]:
        """Validate task priority."""
        ...

    def validate_status(self, status: str) -> Result[str]:
        """Validate task status."""
        ...


class UserValidator:
    """Concrete implementation of user validation rules."""

    def __init__(self) -> None:
        self.email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        self.password_min_length = 8
        self.password_require_uppercase = True
        self.password_require_lowercase = True
        self.password_require_numbers = True
        self.password_require_special = True

    def validate_registration(self, data: RegisterRequest) -> Result[RegisterRequest]:
        """Validate user registration data."""
        # Validate email
        email_result = self.validate_email(data.email)
        if email_result.is_failure():
            return email_result.propagate()

        # Validate password
        password_result = self.validate_password(data.password)
        if password_result.is_failure():
            return password_result.propagate()

        # Validate first/last name (RegisterRequest uses first_name + last_name).
        if not data.first_name or len(data.first_name.strip()) < 1:
            return Result.failure("First name is required")
        if len(data.first_name) > 100:
            return Result.failure("First name must be less than 100 characters")
        if not data.last_name or len(data.last_name.strip()) < 1:
            return Result.failure("Last name is required")
        if len(data.last_name) > 100:
            return Result.failure("Last name must be less than 100 characters")

        return Result.success(data)

    def validate_login(self, data: LoginRequest) -> Result[LoginRequest]:
        """Validate login data."""
        if not data.email:
            return Result.failure("Email is required")

        if not data.password:
            return Result.failure("Password is required")

        return Result.success(data)

    def validate_user_create(self, data: UserCreate) -> Result[UserCreate]:
        """Validate user creation data."""
        # Validate email
        email_result = self.validate_email(data.email)
        if email_result.is_failure():
            return email_result.propagate()

        # Validate password
        password_result = self.validate_password(data.password)
        if password_result.is_failure():
            return password_result.propagate()

        return Result.success(data)

    def validate_user_update(self, data: UserUpdate) -> Result[UserUpdate]:
        """Validate user update data."""
        if data.first_name is not None:
            if len(data.first_name.strip()) < 1:
                return Result.failure("First name cannot be blank")
            if len(data.first_name) > 100:
                return Result.failure("First name must be less than 100 characters")

        if data.last_name is not None:
            if len(data.last_name.strip()) < 1:
                return Result.failure("Last name cannot be blank")
            if len(data.last_name) > 100:
                return Result.failure("Last name must be less than 100 characters")

        return Result.success(data)

    def validate_email(self, email: str) -> Result[str]:
        """Validate email format and rules."""
        import re

        if not email:
            return Result.failure("Email is required")

        if len(email) > 255:
            return Result.failure("Email must be less than 255 characters")

        if not re.match(self.email_regex, email):
            return Result.failure("Invalid email format")

        # Additional business rules
        if email.count("@") != 1:
            return Result.failure("Email must contain exactly one @ symbol")

        local_part, domain = email.split("@")
        if len(local_part) < 1:
            return Result.failure("Email local part must be at least 1 character")

        if len(domain) < 4:
            return Result.failure("Email domain must be at least 4 characters")

        return Result.success(email)

    def validate_password(self, password: str) -> Result[str]:
        """Validate password strength and rules."""
        if not password:
            return Result.failure("Password is required")

        if len(password) < self.password_min_length:
            return Result.failure(
                f"Password must be at least {self.password_min_length} characters"
            )

        if len(password) > 128:
            return Result.failure("Password must be less than 128 characters")

        if self.password_require_uppercase and not any(c.isupper() for c in password):
            return Result.failure("Password must contain at least one uppercase letter")

        if self.password_require_lowercase and not any(c.islower() for c in password):
            return Result.failure("Password must contain at least one lowercase letter")

        if self.password_require_numbers and not any(c.isdigit() for c in password):
            return Result.failure("Password must contain at least one number")

        if self.password_require_special and not any(
            c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password
        ):
            return Result.failure("Password must contain at least one special character")

        # Check for common weak passwords
        weak_passwords = [
            "password",
            "123456",
            "qwerty",
            "abc123",
            "password123",
            "admin",
            "root",
            "user",
            "test",
            "guest",
        ]
        if password.lower() in weak_passwords:
            return Result.failure("Password is too common, please choose a stronger one")

        return Result.success(password)

    def validate_username(self, username: str) -> Result[str]:
        """Validate username format and rules."""
        if not username:
            return Result.failure("Username is required")

        if len(username) < 3:
            return Result.failure("Username must be at least 3 characters")

        if len(username) > 50:
            return Result.failure("Username must be less than 50 characters")

        # Username should only contain alphanumeric characters, underscores, and hyphens
        import re

        if not re.match(r"^[a-zA-Z0-9_-]+$", username):
            return Result.failure(
                "Username can only contain letters, numbers, underscores, and hyphens"
            )

        # Username cannot start or end with underscore or hyphen
        if username.startswith(("_", "-")) or username.endswith(("_", "-")):
            return Result.failure("Username cannot start or end with underscore or hyphen")

        return Result.success(username)


class TaskValidator:
    """Concrete implementation of task validation rules."""

    def validate_task_create(self, data: TaskCreate) -> Result[TaskCreate]:
        """Validate task creation data."""
        # Validate title
        title_result = self.validate_title(data.title)
        if title_result.is_failure():
            return title_result.propagate()

        # Validate description if provided
        if data.description:
            desc_result = self.validate_description(data.description)
            if desc_result.is_failure():
                return desc_result.propagate()

        # Validate priority if provided
        if data.priority:
            priority_result = self.validate_priority(data.priority)
            if priority_result.is_failure():
                return priority_result.propagate()

        # Validate status if provided
        if data.status:
            status_result = self.validate_status(data.status)
            if status_result.is_failure():
                return status_result.propagate()

        return Result.success(data)

    def validate_task_update(self, data: TaskUpdate) -> Result[TaskUpdate]:
        """Validate task update data."""
        if data.title:
            title_result = self.validate_title(data.title)
            if title_result.is_failure():
                return title_result.propagate()

        if data.description:
            desc_result = self.validate_description(data.description)
            if desc_result.is_failure():
                return desc_result.propagate()

        if data.priority:
            priority_result = self.validate_priority(data.priority)
            if priority_result.is_failure():
                return priority_result.propagate()

        if data.status:
            status_result = self.validate_status(data.status)
            if status_result.is_failure():
                return status_result.propagate()

        return Result.success(data)

    def validate_title(self, title: str) -> Result[str]:
        """Validate task title."""
        if not title or not title.strip():
            return Result.failure("Title is required")

        if len(title.strip()) < 3:
            return Result.failure("Title must be at least 3 characters")

        if len(title) > 200:
            return Result.failure("Title must be less than 200 characters")

        return Result.success(title.strip())

    def validate_description(self, description: str) -> Result[str]:
        """Validate task description."""
        if len(description) > 2000:
            return Result.failure("Description must be less than 2000 characters")

        return Result.success(description.strip())

    def validate_priority(self, priority: str) -> Result[str]:
        """Validate task priority."""
        valid_priorities = ["low", "medium", "high", "urgent"]
        if priority not in valid_priorities:
            return Result.failure(f"Priority must be one of: {', '.join(valid_priorities)}")

        return Result.success(priority)

    def validate_status(self, status: str) -> Result[str]:
        """Validate task status."""
        valid_statuses = ["pending", "in_progress", "completed", "failed", "cancelled"]
        if status not in valid_statuses:
            return Result.failure(f"Status must be one of: {', '.join(valid_statuses)}")

        return Result.success(status)
