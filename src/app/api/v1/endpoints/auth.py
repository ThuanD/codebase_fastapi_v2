"""Authentication endpoints: register / login / refresh / me."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from src.app.api.deps import get_auth_service, get_current_user
from src.app.core.logging import get_logger
from src.app.models.user import User
from src.app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    TokenRefreshRequest,
    TokenRefreshResponse,
)
from src.app.schemas.user import UserResponse
from src.app.services.auth import AuthService

logger = get_logger(__name__)
router = APIRouter()


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_data: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> RegisterResponse:
    """Register a new user."""
    result = await auth_service.register_user(user_data)
    if result.is_success():
        return result.get_data()
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=result.get_error(),
    )


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> LoginResponse:
    """Authenticate user and return JWT tokens."""
    result = await auth_service.authenticate_user(login_data)
    if result.is_success():
        return result.get_data()
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=result.get_error(),
    )


@router.post("/refresh", response_model=TokenRefreshResponse)
async def refresh_token(
    token_data: TokenRefreshRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenRefreshResponse:
    """Refresh JWT access token."""
    result = await auth_service.refresh_token(token_data)
    if result.is_success():
        return result.get_data()
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=result.get_error(),
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Return the authenticated user's profile."""
    return UserResponse.model_validate(current_user, from_attributes=True)
