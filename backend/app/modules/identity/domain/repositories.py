"""Repository ports for identity. Stubbed module — Protocols defined for shape/parity only."""
from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.modules.identity.domain.entities import User


class UserRepository(Protocol):
    async def get_by_id(self, user_id: UUID) -> User | None: ...

    async def get_by_email(self, email: str) -> User | None: ...

    async def create(self, email: str, password_hash: str, role_id: int) -> User: ...
