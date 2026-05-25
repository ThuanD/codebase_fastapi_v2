"""
Authentication Pydantic schemas.
"""

from pydantic import BaseModel, EmailStr, Field

from src.app.schemas.base import ResponseSchema


class LoginRequest(BaseModel):
    """Schema for user login."""

    email: EmailStr = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class LoginResponse(ResponseSchema):
    """Schema for login response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefreshRequest(BaseModel):
    """Schema for token refresh."""

    refresh_token: str = Field(..., min_length=1)


class TokenRefreshResponse(ResponseSchema):
    """Schema for token refresh response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RegisterRequest(BaseModel):
    """Schema for user registration."""

    email: EmailStr = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)


class RegisterResponse(ResponseSchema):
    """Schema for registration response."""

    message: str = "User registered successfully"
    user_id: str


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""

    email: EmailStr = Field(..., min_length=1, max_length=255)


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""

    token: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8, max_length=128)


class PasswordResetResponse(ResponseSchema):
    """Schema for password reset response."""

    message: str = "Password reset successfully"
