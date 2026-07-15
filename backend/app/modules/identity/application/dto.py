"""Request/response schemas for identity (docs/04-api-specification.md §1). Module is stubbed —
schemas exist so `/api/docs` shows the real contract even though handlers currently return 501.
"""
from __future__ import annotations

from app.shared_kernel.camel_model import CamelModel


class RegisterRequest(CamelModel):
    email: str
    password: str
    first_name: str
    last_name: str
    phone: str | None = None


class LoginRequest(CamelModel):
    email: str
    password: str


class UserOut(CamelModel):
    id: str
    email: str
    role: str


class LoginResponse(CamelModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class RefreshRequest(CamelModel):
    refresh_token: str


class PasswordResetRequestRequest(CamelModel):
    email: str


class PasswordResetConfirmRequest(CamelModel):
    token: str
    new_password: str
