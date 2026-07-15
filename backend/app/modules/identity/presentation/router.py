"""Identity/auth routes (docs/04-api-specification.md §1). Stubbed for Phase 1 — route paths,
methods, and request/response shapes are real (so Swagger reflects the true contract and the
frontend can be built against it); handlers return 501 until the module is implemented.
"""
from __future__ import annotations

from fastapi import APIRouter

from app.core.stubs import not_implemented
from app.modules.identity.application.dto import (
    LoginRequest,
    LoginResponse,
    PasswordResetConfirmRequest,
    PasswordResetRequestRequest,
    RefreshRequest,
    RegisterRequest,
    UserOut,
)

router = APIRouter(prefix="/auth", tags=["auth"])

_SEE_ALSO = "docs/04-api-specification.md#1-authentication-auth"


@router.post("/register", response_model=UserOut, status_code=501)
async def register(body: RegisterRequest):
    raise not_implemented("Customer self-registration is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/login", response_model=LoginResponse, status_code=501)
async def login(body: LoginRequest):
    raise not_implemented("Login is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/refresh", response_model=LoginResponse, status_code=501)
async def refresh(body: RefreshRequest):
    raise not_implemented("Token refresh is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/logout", status_code=501)
async def logout():
    raise not_implemented("Logout is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/password-reset/request", status_code=501)
async def password_reset_request(body: PasswordResetRequestRequest):
    raise not_implemented("Password reset is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/password-reset/confirm", status_code=501)
async def password_reset_confirm(body: PasswordResetConfirmRequest):
    raise not_implemented("Password reset is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/me", response_model=UserOut, status_code=501)
async def me():
    raise not_implemented("Authenticated profile lookup is not implemented in this Phase 1 demo.", _SEE_ALSO)
