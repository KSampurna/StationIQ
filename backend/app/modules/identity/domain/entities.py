"""Pure domain entities for identity. Module is stubbed in this Phase-1 slice (see docs/11-roadmap.md
scope) but the shape must exist so `orders`/`chatbot`/`customers` can reference a `User`/`Customer`
type without the module being functional.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class Role:
    id: int
    name: str  # customer | employee | manager | administrator
    description: str | None = None


@dataclass(slots=True)
class User:
    id: UUID
    email: str
    password_hash: str
    role_id: int
    role_name: str
    is_active: bool
    last_login_at: datetime | None
    created_at: datetime
    updated_at: datetime
