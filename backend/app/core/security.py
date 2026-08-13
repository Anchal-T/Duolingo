"""Password hashing and JWT utilities.

Passwords use Argon2 via ``argon2-cffi``. Access tokens are short-lived HS256
JWTs; refresh tokens are opaque random values stored only as SHA-256 hashes.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import secrets
from typing import Any, Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import settings
from app.core.errors import AuthenticationError

_hasher = PasswordHasher()

TokenType = Literal["access"]


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password, absorbing Argon2's mismatch exception.

    Argon2 verification already runs in constant time relative to the hash;
    this wrapper keeps the calling code exception-free.
    """
    try:
        return _hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def constant_time_equal(a: str, b: str) -> bool:
    """Constant-time string comparison for credential-like values."""
    return hmac.compare_digest(a.encode(), b.encode())


def create_access_token(user_id: int) -> tuple[str, dt.datetime]:
    """Return a signed access JWT and its expiry timestamp."""
    now = dt.datetime.now(dt.UTC)
    expires_at = now + dt.timedelta(minutes=settings.access_token_minutes)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "type": "access",
        "iat": now,
        "exp": expires_at,
    }
    token = jwt.encode(payload, settings.secret_key, algorithm="HS256")
    return token, expires_at


def decode_access_token(token: str) -> int:
    """Decode and validate an access JWT, returning the user id."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise AuthenticationError("Invalid or expired access token") from exc
    if payload.get("type") != "access":
        raise AuthenticationError("Token is not an access token")
    try:
        return int(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise AuthenticationError("Malformed token subject") from exc


def generate_refresh_token() -> str:
    """Generate a raw refresh token (shown to the client exactly once)."""
    return secrets.token_urlsafe(48)


def hash_refresh_token(raw_token: str) -> str:
    """Hash a refresh token for storage. Raw tokens are never persisted."""
    return hashlib.sha256(raw_token.encode()).hexdigest()
