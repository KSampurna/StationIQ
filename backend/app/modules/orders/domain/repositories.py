"""Repository/store ports for the orders bounded context.

`CartRepository` and `CouponRepository` are real (implemented in `infrastructure/`).
`OrderRepository` is a Protocol only — the order-placement flow is stubbed in this Phase 1 slice.
"""
from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.modules.orders.domain.entities import Cart, Coupon, Order, OrderStatus


class CartRepository(Protocol):
    async def get(self, cart_id: str) -> Cart: ...

    async def save(self, cart: Cart) -> None: ...

    async def delete(self, cart_id: str) -> None: ...


class CouponRepository(Protocol):
    async def get_by_code(self, code: str) -> Coupon | None: ...

    async def increment_usage(self, code: str) -> None: ...


class OrderRepository(Protocol):
    """Stubbed — no implementation backs this in Phase 1 (see presentation/router.py)."""

    async def create(self, order: Order) -> Order: ...

    async def get_by_id(self, order_id: UUID) -> Order | None: ...

    async def list_for_customer(self, customer_id: UUID, page: int, page_size: int) -> tuple[list[Order], int]: ...

    async def update_status(self, order_id: UUID, status: OrderStatus, note: str | None, changed_by: UUID | None) -> Order: ...
