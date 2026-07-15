"""Repository ports for the inventory bounded context.

`StockRepository` is consumed cross-module (read-only) by `catalog` (to compute
`availableQuantity`/`availabilityStatus` on product listings) and by `chatbot.KnowledgeQueryService`
— always through this interface, never by reaching into `inventory`'s ORM models directly
(docs/02-architecture.md §1.1 / §4.1).
"""
from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.modules.inventory.domain.entities import PurchaseEntry, StockAdjustment, StockLevel


class StockRepository(Protocol):
    async def get_by_product_id(self, product_id: UUID) -> StockLevel | None: ...

    async def get_bulk_by_product_ids(self, product_ids: list[UUID]) -> dict[UUID, StockLevel]: ...

    async def list_all(self, page: int = 1, page_size: int = 20) -> tuple[list[StockLevel], int]: ...

    async def list_low_stock(self, page: int = 1, page_size: int = 20) -> tuple[list[StockLevel], int]: ...

    async def adjust_stock(
        self, product_id: UUID, quantity_delta: int, reason: str, note: str | None, adjusted_by: UUID | None
    ) -> StockLevel:
        """Phase-1 slice: read-only inventory. Real implementation is a stub (see presentation/router.py)."""
        ...

    async def list_adjustments(self, product_id: UUID) -> list[StockAdjustment]: ...

    async def record_purchase_entry(
        self, product_id: UUID, supplier_name: str, quantity: int, unit_cost, received_by: UUID | None
    ) -> PurchaseEntry: ...
