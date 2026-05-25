"""FastAPI dependencies for async request-scoped injection."""

from __future__ import annotations

from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.core.database import get_database_session
from src.app.core.security import verify_token
from src.app.models.user import User
from src.app.repositories.user import UserRepository
from src.app.services.auth import AuthService
from src.app.services.user import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def _resolve_current_user(
    token: str,
    db: AsyncSession,
) -> User:
    """Decode a JWT access token and load the corresponding User row.

    Raises HTTPException(401) if the token is missing / invalid / expired
    or if the user no longer exists in the database.  This is a low-level
    helper; endpoints should depend on ``get_current_user`` instead.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not token:
        raise credentials_exception

    payload = verify_token(token)
    if not payload:
        raise credentials_exception

    token_type = payload.get("type")
    if token_type != "access":  # nosec B105 — JWT type discriminator, not a password
        raise credentials_exception

    user_id_str: str | None = payload.get("sub")
    if user_id_str is None:
        raise credentials_exception

    try:
        user_id = UUID(user_id_str)
    except ValueError:
        raise credentials_exception from None

    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if user is None or not user.is_active:
        raise credentials_exception

    return user


async def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_database_session),
) -> User:
    """FastAPI dependency: extract + validate JWT -> return the active User."""
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return await _resolve_current_user(token=token, db=db)


async def get_user_repository(
    db: AsyncSession = Depends(get_database_session),
) -> UserRepository:
    return UserRepository(db)


async def get_auth_service(
    repo: UserRepository = Depends(get_user_repository),
) -> AuthService:
    return AuthService(repo)


async def get_user_service(
    repo: UserRepository = Depends(get_user_repository),
) -> UserService:
    return UserService(repo)


get_database_session_dep = Depends(get_database_session)
get_auth_service_dep = Depends(get_auth_service)
get_user_service_dep = Depends(get_user_service)
