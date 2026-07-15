"""JWT encode/decode + password hashing utilities.

Per docs/09-security.md: bcrypt (cost >= 12) for passwords, HS256 JWT access tokens (15 min) with
`sub`/`role`/`exp`/`iat`/`jti` claims, refresh tokens (7 day) stored hashed.

The `identity` module is stubbed in this Phase-1 slice (see docs), so nothing calls these yet, but
they are implemented for real so wiring up `identity` later is additive, not a rewrite.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

TOKEN_TYPE_ACCESS = "access"
TOKEN_TYPE_REFRESH = "refresh"


def hash_password(plain_password: str) -> str:
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return _pwd_context.verify(plain_password, password_hash)


def _create_token(subject: str, role: str, expires_delta: timedelta, token_type: str) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": now + expires_delta,
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: str, role: str) -> str:
    settings = get_settings()
    return _create_token(
        user_id, role, timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES), TOKEN_TYPE_ACCESS
    )


def create_refresh_token(user_id: str, role: str) -> str:
    settings = get_settings()
    return _create_token(
        user_id, role, timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS), TOKEN_TYPE_REFRESH
    )


def decode_token(token: str) -> dict[str, Any] | None:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return None


def hash_token(raw_token: str) -> str:
    """Refresh tokens are stored hashed (never raw) per docs/09-security.md."""
    return _pwd_context.hash(raw_token)
