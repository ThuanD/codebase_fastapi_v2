"""Unit tests for JWT/token security helpers."""

from datetime import timedelta

from src.app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_password_reset_token,
    get_password_hash,
    verify_password,
    verify_password_reset_token,
    verify_token,
)


def test_password_hash_roundtrip() -> None:
    hashed = get_password_hash("s3cret!")
    assert hashed != "s3cret!"
    assert verify_password("s3cret!", hashed)
    assert not verify_password("wrong", hashed)


def test_access_token_roundtrip() -> None:
    token = create_access_token({"sub": "user-1"})
    payload = verify_token(token)
    assert payload["sub"] == "user-1"
    assert payload["type"] == "access"


def test_access_token_custom_expiry() -> None:
    token = create_access_token({"sub": "u"}, expires_delta=timedelta(minutes=5))
    assert verify_token(token)["sub"] == "u"


def test_refresh_token_roundtrip() -> None:
    token = create_refresh_token({"sub": "user-2"})
    payload = verify_token(token)
    assert payload["type"] == "refresh"


def test_verify_token_invalid_returns_empty() -> None:
    assert verify_token("not-a-jwt") == {}


def test_password_reset_token_roundtrip() -> None:
    token = generate_password_reset_token("user@example.com")
    payload = verify_password_reset_token(token)
    assert payload is not None
    assert payload["email"] == "user@example.com"


def test_password_reset_token_rejects_wrong_type() -> None:
    # An access token is not a valid password-reset token.
    access = create_access_token({"sub": "u"})
    assert verify_password_reset_token(access) is None


def test_password_reset_token_invalid_returns_none() -> None:
    assert verify_password_reset_token("garbage") is None
