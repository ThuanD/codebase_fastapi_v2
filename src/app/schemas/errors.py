"""
Error response schemas.
"""

from typing import Any

from fastapi import HTTPException, status


class ValidationError(Exception):
    """Custom validation error."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


def create_validation_error(
    message: str,
    details: dict[str, Any] | None = None,
    status_code: int = status.HTTP_422_UNPROCESSABLE_CONTENT,
) -> HTTPException:
    """Create a validation error HTTPException."""
    return HTTPException(
        status_code=status_code,
        detail={
            "error": "validation_error",
            "message": message,
            "details": details or {},
        },
    )


class BusinessError(Exception):
    """Custom business logic error."""

    def __init__(self, message: str, error_code: str | None = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class NotFoundError(BusinessError):
    """Resource not found error."""

    def __init__(self, resource: str, identifier: Any = None):
        message = f"{resource} not found"
        if identifier is not None:
            message += f" with identifier: {identifier}"
        super().__init__(message, "not_found")


class ConflictError(BusinessError):
    """Resource conflict error."""

    def __init__(self, message: str):
        super().__init__(message, "conflict")


class AuthenticationError(BusinessError):
    """Authentication error."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "authentication_error")


class AuthorizationError(BusinessError):
    """Authorization error."""

    def __init__(self, message: str = "Access denied"):
        super().__init__(message, "authorization_error")


class RateLimitError(BusinessError):
    """Rate limit error."""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, "rate_limit_exceeded")
