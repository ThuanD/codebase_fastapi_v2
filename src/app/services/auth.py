"""Async authentication service with JWT token management."""

from __future__ import annotations

from typing import Any

from src.app.core.config import settings
from src.app.core.logging import get_logger
from src.app.core.security import (
    create_access_token,
    create_refresh_token,
    get_password_hash,
    verify_token,
)
from src.app.interfaces import Failure, Result, Success, UserValidator
from src.app.repositories.user import UserRepository
from src.app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    TokenRefreshRequest,
    TokenRefreshResponse,
)

logger = get_logger(__name__)


class AuthService:
    """Authentication service.

    All public methods are async — the underlying `UserRepository` is async.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        user_validator: UserValidator | None = None,
    ) -> None:
        self.user_repo = user_repository
        self.user_validator = user_validator or UserValidator()

    async def register_user(self, user_data: RegisterRequest) -> Result[RegisterResponse]:
        try:
            validation = self.user_validator.validate_registration(user_data)
            if validation.is_failure():
                return validation.propagate()

            existing = await self.user_repo.get_by_email(user_data.email)
            if existing is not None:
                return Failure("Email already registered")

            payload = user_data.model_dump()
            payload["password_hash"] = get_password_hash(payload.pop("password"))
            user = await self.user_repo.create(payload)
            if user is None:
                return Failure("Failed to create user")

            logger.info(f"User registered: {user.email}")
            return Success(
                RegisterResponse(
                    success=True,
                    message="User registered successfully",
                    user_id=str(user.id),
                )
            )
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            return Failure("Registration failed")

    async def authenticate_user(self, login_data: LoginRequest) -> Result[LoginResponse]:
        try:
            validation = self.user_validator.validate_login(login_data)
            if validation.is_failure():
                return validation.propagate()

            user = await self.user_repo.get_by_email(login_data.email)
            if user is None:
                return Failure("Invalid credentials")
            if not await self.user_repo.verify_password(user, login_data.password):
                return Failure("Invalid credentials")
            if not user.is_active:
                return Failure("Account is inactive")

            await self.user_repo.update_last_login(user.id)

            access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
            refresh_token = create_refresh_token(data={"sub": str(user.id), "email": user.email})
            logger.info(f"User authenticated: {user.email}")
            return Success(
                LoginResponse(
                    success=True,
                    message="Login successful",
                    access_token=access_token,
                    refresh_token=refresh_token,
                    token_type="bearer",  # nosec B106 — OAuth2 token type literal
                    expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                )
            )
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return Failure("Authentication failed")

    async def refresh_token(self, token_data: TokenRefreshRequest) -> Result[TokenRefreshResponse]:
        try:
            payload = verify_token(token_data.refresh_token)
            if not payload or payload.get("type") != "refresh":
                return Failure("Invalid refresh token")
            user_id = payload.get("sub")
            email = payload.get("email")
            access_token = create_access_token(data={"sub": user_id, "email": email})
            refresh_token = create_refresh_token(data={"sub": user_id, "email": email})
            return Success(
                TokenRefreshResponse(
                    success=True,
                    message="Token refreshed successfully",
                    access_token=access_token,
                    refresh_token=refresh_token,
                    token_type="bearer",  # nosec B106 — OAuth2 token type literal
                    expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                )
            )
        except Exception as e:
            logger.error(f"Error refreshing token: {e}")
            return Failure("Token refresh failed")

    async def get_current_user(self, token: str) -> Result[dict[str, Any]]:
        try:
            payload = verify_token(token)
            if payload and payload.get("type") == "access":
                return Success(
                    {
                        "id": payload.get("sub"),
                        "email": payload.get("email"),
                    }
                )
            return Failure("Invalid token")
        except Exception as e:
            logger.error(f"Error validating token: {e}")
            return Failure("Token validation failed")
