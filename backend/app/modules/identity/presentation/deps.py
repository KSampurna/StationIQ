"""Auth dependencies shared across every module's presentation layer.

`identity` is stubbed in this Phase-1 slice, so `get_current_user_optional` always resolves to
`None` (cart/chat work unauthenticated/guest, per the task scope). It decodes a bearer token via
`app.core.security` when present so the shape is real and swapping in a live `users` lookup later
is additive. `require_role` is defined for parity with docs/09-security.md's RBAC dependency
pattern; since no endpoint has real auth yet, it currently always denies (403) rather than silently
allowing access — safer default for when write endpoints go live.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header

from app.core.exceptions import ForbiddenError
from app.core.security import decode_token


@dataclass(slots=True)
class CurrentUser:
    id: str
    role: str


async def get_current_user_optional(
    authorization: Annotated[str | None, Header()] = None,
) -> CurrentUser | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1]
    claims = decode_token(token)
    if not claims:
        return None
    return CurrentUser(id=claims["sub"], role=claims.get("role", "customer"))


def require_role(*allowed_roles: str):
    async def _dependency(
        current_user: Annotated[CurrentUser | None, Depends(get_current_user_optional)],
    ) -> CurrentUser:
        if current_user is None or current_user.role not in allowed_roles:
            raise ForbiddenError(
                "This endpoint requires a role that is not available in the Phase 1 demo "
                "(identity/auth module is stubbed).",
                code="FORBIDDEN",
            )
        return current_user

    return _dependency
