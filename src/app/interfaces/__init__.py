"""
Repository and service interfaces for the application.
"""

from .cache import (
    CacheConfig,
    CacheKeyBuilder,
    CacheServiceDecorator,
    ICacheService,
    ICacheServiceAsync,
)
from .repositories import IRoleRepository, ITaskRepository, IUserRepository
from .result import Failure, Result, Success
from .unit_of_work import (
    IApplicationUnitOfWork,
    IRoleUnitOfWork,
    ITaskUnitOfWork,
    IUnitOfWork,
    IUnitOfWorkAsync,
    IUnitOfWorkFactory,
    IUnitOfWorkFactoryAsync,
    IUserUnitOfWork,
    UnitOfWorkConfig,
    UnitOfWorkDecorator,
    UnitOfWorkResult,
)
from .validation import ITaskValidator, IUserValidator, TaskValidator, UserValidator

__all__ = [
    # Repository interfaces
    "IUserRepository",
    "ITaskRepository",
    "IRoleRepository",
    # Result pattern
    "Result",
    "Success",
    "Failure",
    # Validation interfaces
    "IUserValidator",
    "ITaskValidator",
    "UserValidator",
    "TaskValidator",
    # Cache interfaces
    "ICacheService",
    "ICacheServiceAsync",
    "CacheServiceDecorator",
    "CacheKeyBuilder",
    "CacheConfig",
    # Unit of Work interfaces
    "IUnitOfWork",
    "IUnitOfWorkAsync",
    "IUnitOfWorkFactory",
    "IUnitOfWorkFactoryAsync",
    "IUserUnitOfWork",
    "ITaskUnitOfWork",
    "IRoleUnitOfWork",
    "IApplicationUnitOfWork",
    "UnitOfWorkConfig",
    "UnitOfWorkDecorator",
    "UnitOfWorkResult",
]
