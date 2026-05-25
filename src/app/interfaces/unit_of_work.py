"""
Unit of Work pattern interface for transaction management.
"""

from collections.abc import Callable
from contextlib import AbstractAsyncContextManager, AbstractContextManager
from types import TracebackType
from typing import Any, Protocol

from sqlalchemy import text
from sqlalchemy.orm import Session

from src.app.interfaces.repositories import (
    IRepository,
    IRoleRepository,
    ITaskRepository,
    IUserRepository,
)


class IUnitOfWork(Protocol, AbstractContextManager["IUnitOfWork"]):
    """Interface for Unit of Work pattern."""

    def __enter__(self) -> "IUnitOfWork":
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the transaction."""
        ...

    def begin(self) -> None:
        """Begin a new transaction."""
        ...

    def close(self) -> None:
        """Close the unit of work."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class IUnitOfWorkAsync(Protocol, AbstractAsyncContextManager["IUnitOfWorkAsync"]):
    """Async interface for Unit of Work pattern."""

    async def __aenter__(self) -> "IUnitOfWorkAsync":
        """Enter the unit of work context asynchronously."""
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context asynchronously."""
        ...

    async def commit(self) -> None:
        """Commit the transaction asynchronously."""
        ...

    async def rollback(self) -> None:
        """Rollback the transaction asynchronously."""
        ...

    async def begin(self) -> None:
        """Begin a new transaction asynchronously."""
        ...

    async def close(self) -> None:
        """Close the unit of work asynchronously."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class IUnitOfWorkFactory(Protocol):
    """Interface for creating Unit of Work instances."""

    def create(self) -> IUnitOfWork:
        """Create a new Unit of Work instance."""
        ...


class IUnitOfWorkFactoryAsync(Protocol):
    """Async interface for creating Unit of Work instances."""

    async def create(self) -> IUnitOfWorkAsync:
        """Create a new async Unit of Work instance."""
        ...


class IGenericUnitOfWork[T](Protocol):
    """Generic Unit of Work interface for specific entities."""

    def __enter__(self) -> "IGenericUnitOfWork[T]":
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the transaction."""
        ...

    def begin(self) -> None:
        """Begin a new transaction."""
        ...

    def close(self) -> None:
        """Close the unit of work."""
        ...

    @property
    def repository(self) -> IRepository:
        """Get the repository for this unit of work."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class IUserUnitOfWork(Protocol):
    """Unit of Work interface for user operations."""

    def __enter__(self) -> "IUserUnitOfWork":
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the transaction."""
        ...

    def begin(self) -> None:
        """Begin a new transaction."""
        ...

    def close(self) -> None:
        """Close the unit of work."""
        ...

    @property
    def users(self) -> IUserRepository:
        """Get the user repository."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class ITaskUnitOfWork(Protocol):
    """Unit of Work interface for task operations."""

    def __enter__(self) -> "ITaskUnitOfWork":
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the transaction."""
        ...

    def begin(self) -> None:
        """Begin a new transaction."""
        ...

    def close(self) -> None:
        """Close the unit of work."""
        ...

    @property
    def tasks(self) -> ITaskRepository:
        """Get the task repository."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class IRoleUnitOfWork(Protocol):
    """Unit of Work interface for role operations."""

    def __enter__(self) -> "IRoleUnitOfWork":
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the transaction."""
        ...

    def begin(self) -> None:
        """Begin a new transaction."""
        ...

    def close(self) -> None:
        """Close the unit of work."""
        ...

    @property
    def roles(self) -> IRoleRepository:
        """Get the role repository."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class IApplicationUnitOfWork(Protocol):
    """Complete Unit of Work interface for the application."""

    def __enter__(self) -> "IApplicationUnitOfWork":
        """Enter the unit of work context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the unit of work context."""
        ...

    def commit(self) -> None:
        """Commit the transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the transaction."""
        ...

    def begin(self) -> None:
        """Begin a new transaction."""
        ...

    def close(self) -> None:
        """Close the unit of work."""
        ...

    @property
    def users(self) -> IUserRepository:
        """Get the user repository."""
        ...

    @property
    def tasks(self) -> ITaskRepository:
        """Get the task repository."""
        ...

    @property
    def roles(self) -> IRoleRepository:
        """Get the role repository."""
        ...

    @property
    def session(self) -> Session:
        """Get the database session."""
        ...


class UnitOfWorkConfig:
    """Configuration for Unit of Work operations."""

    # Transaction isolation levels
    READ_UNCOMMITTED = "READ UNCOMMITTED"
    READ_COMMITTED = "READ COMMITTED"
    REPEATABLE_READ = "REPEATABLE READ"
    SERIALIZABLE = "SERIALIZABLE"

    # Default settings
    DEFAULT_ISOLATION_LEVEL = READ_COMMITTED
    DEFAULT_AUTOCOMMIT = False
    DEFAULT_AUTOFLUSH = True

    # Timeout settings
    DEFAULT_TIMEOUT = 30  # seconds
    DEFAULT_QUERY_TIMEOUT = 10  # seconds

    # Retry settings
    DEFAULT_RETRY_ATTEMPTS = 3
    DEFAULT_RETRY_DELAY = 1  # seconds

    @classmethod
    def get_isolation_level_for_operation(cls, operation_type: str) -> str:
        """Get appropriate isolation level for operation type."""
        isolation_mapping = {
            "read": cls.READ_COMMITTED,
            "write": cls.REPEATABLE_READ,
            "critical": cls.SERIALIZABLE,
            "bulk": cls.READ_UNCOMMITTED,
        }
        return isolation_mapping.get(operation_type, cls.DEFAULT_ISOLATION_LEVEL)


class UnitOfWorkDecorator:
    """Decorator for adding Unit of Work to service methods."""

    def __init__(self, unit_of_work_factory: IUnitOfWorkFactory) -> None:
        self.unit_of_work_factory = unit_of_work_factory

    def transactional(
        self, isolation_level: str | None = None
    ) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator to make method transactional."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                with self.unit_of_work_factory.create() as uow:
                    if isolation_level:
                        # Set isolation level if specified
                        uow.session.execute(
                            text(f"SET TRANSACTION ISOLATION LEVEL {isolation_level}")
                        )

                    try:
                        result = func(uow, *args, **kwargs)
                        uow.commit()
                        return result
                    except Exception as e:
                        uow.rollback()
                        raise e

            return wrapper

        return decorator

    def read_only(self) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        """Decorator for read-only operations."""

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            def wrapper(*args: Any, **kwargs: Any) -> Any:
                with self.unit_of_work_factory.create() as uow:
                    try:
                        result = func(uow, *args, **kwargs)
                        # No commit needed for read-only operations
                        return result
                    except Exception as e:
                        uow.rollback()
                        raise e

            return wrapper

        return decorator


class UnitOfWorkResult[T]:
    """Result wrapper for Unit of Work operations."""

    def __init__(
        self,
        success: bool,
        data: T | None = None,
        error: str | None = None,
        transaction_committed: bool = False,
    ):
        self.success = success
        self.data = data
        self.error = error
        self.transaction_committed = transaction_committed

    @classmethod
    def success_with_commit(cls, data: T) -> "UnitOfWorkResult[T]":
        """Create a successful result with committed transaction."""
        return cls(success=True, data=data, error=None, transaction_committed=True)

    @classmethod
    def success_without_commit(cls, data: T) -> "UnitOfWorkResult[T]":
        """Create a successful result without committed transaction."""
        return cls(success=True, data=data, error=None, transaction_committed=False)

    @classmethod
    def failure_with_rollback(cls, error: str) -> "UnitOfWorkResult[Any]":
        """Create a failed result with rolled back transaction."""
        return cls(success=False, data=None, error=error, transaction_committed=False)

    def is_success(self) -> bool:
        """Check if the operation was successful."""
        return self.success

    def is_failure(self) -> bool:
        """Check if the operation failed."""
        return not self.success

    def is_transaction_committed(self) -> bool:
        """Check if the transaction was committed."""
        return self.transaction_committed

    def get_data(self) -> T:
        """Get the data if successful, raise ValueError otherwise."""
        if self.is_failure():
            raise ValueError(f"Cannot get data from failed result: {self.error}")
        return self.data  # type: ignore

    def get_error(self) -> str | None:
        """Get the error message."""
        return self.error
