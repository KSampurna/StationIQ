"""Repository ports for customers. Stubbed module — Protocol defined for shape parity only."""
from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.modules.customers.domain.entities import Address, Customer


class CustomerRepository(Protocol):
    async def get_by_id(self, customer_id: UUID) -> Customer | None: ...

    async def get_by_user_id(self, user_id: UUID) -> Customer | None: ...

    async def list_addresses(self, customer_id: UUID) -> list[Address]: ...
