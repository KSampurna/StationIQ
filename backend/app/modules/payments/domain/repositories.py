"""Repository ports for payments. Stubbed module — Protocol defined for shape parity only."""
from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.modules.payments.domain.entities import Payment


class PaymentRepository(Protocol):
    async def get_by_order_id(self, order_id: UUID) -> Payment | None: ...

    async def create(self, payment: Payment) -> Payment: ...
