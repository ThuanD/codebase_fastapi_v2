"""
Result pattern implementation for better error handling.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, cast


@dataclass
class Result[T]:
    """
    Result pattern for better error handling and type safety.

    Represents the result of an operation that can either succeed with data
    or fail with an error message.
    """

    # Stored under a private name so the public ``success``/``failure``
    # constructors below do not collide with the boolean state field.
    _success: bool
    data: T | None = None
    error: str | None = None

    @classmethod
    def success(cls, data: T) -> "Result[T]":
        """Create a successful result with data."""
        return cls(_success=True, data=data, error=None)

    @classmethod
    def failure(cls, error: str) -> "Result[T]":
        """Create a failed result with error message."""
        return cls(_success=False, data=None, error=error)

    def is_success(self) -> bool:
        """Check if the result is successful."""
        return self._success

    def is_failure(self) -> bool:
        """Check if the result is a failure."""
        return not self._success

    def get_data(self) -> T:
        """Get the data, raising ValueError if result is a failure."""
        if self.is_failure():
            raise ValueError(f"Cannot get data from failed result: {self.error}")
        return cast(T, self.data)

    def get_error(self) -> str | None:
        """Get the error message."""
        return self.error

    def propagate(self) -> "Result[Any]":
        """Re-wrap a failed result so its error can flow to a different type."""
        return Result.failure(self.error or "Operation failed")

    def map(self, func: Callable[[T], Any]) -> "Result[Any]":
        """Apply a function to the data if the result is successful."""
        if self.is_success():
            try:
                return Result.success(func(cast(T, self.data)))
            except Exception as e:
                return Result.failure(str(e))
        return Result.failure(cast(str, self.error))

    def flat_map(self, func: Callable[[T], "Result[Any]"]) -> "Result[Any]":
        """Apply a function that returns a Result to the data."""
        if self.is_success():
            try:
                return func(cast(T, self.data))
            except Exception as e:
                return Result.failure(str(e))
        return Result.failure(cast(str, self.error))

    def or_else(self, default: T) -> T:
        """Return the data or a default value if the result is a failure."""
        return cast(T, self.data) if self.is_success() else default

    def or_else_get(self, func: Callable[[], T]) -> T:
        """Return the data or compute a default value if the result is a failure."""
        return cast(T, self.data) if self.is_success() else func()

    def or_raise(self, exception_type: type[Exception] = Exception) -> T:
        """Return the data or raise an exception if the result is a failure."""
        if self.is_failure():
            raise exception_type(self.error)
        return cast(T, self.data)


# Convenience aliases
def Success[T](data: T) -> Result[T]:
    """Create a successful result."""
    return Result.success(data)


def Failure(error: str) -> Result[Any]:
    """Create a failed result."""
    return Result.failure(error)
