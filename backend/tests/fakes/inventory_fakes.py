from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.modules.inventory.domain.entities import StockLevel


@dataclass
class FakeStockRepository:
    stock_by_product: dict[UUID, StockLevel] = field(default_factory=dict)

    def set_stock(self, product_id: UUID, available: int, reorder_threshold: int = 10) -> None:
        self.stock_by_product[product_id] = StockLevel(
            id=uuid4(),
            product_id=product_id,
            quantity_available=available,
            quantity_reserved=0,
            reorder_threshold=reorder_threshold,
            updated_at=datetime.now(timezone.utc),
        )

    async def get_by_product_id(self, product_id: UUID) -> StockLevel | None:
        return self.stock_by_product.get(product_id)

    async def get_bulk_by_product_ids(self, product_ids: list[UUID]) -> dict[UUID, StockLevel]:
        return {pid: self.stock_by_product[pid] for pid in product_ids if pid in self.stock_by_product}

    async def list_all(self, page: int = 1, page_size: int = 20) -> tuple[list[StockLevel], int]:
        items = list(self.stock_by_product.values())
        total = len(items)
        start = (page - 1) * page_size
        return items[start : start + page_size], total

    async def list_low_stock(self, page: int = 1, page_size: int = 20) -> tuple[list[StockLevel], int]:
        items = [s for s in self.stock_by_product.values() if s.quantity_available <= s.reorder_threshold]
        total = len(items)
        start = (page - 1) * page_size
        return items[start : start + page_size], total

    async def adjust_stock(self, product_id, quantity_delta, reason, note, adjusted_by):
        raise NotImplementedError

    async def list_adjustments(self, product_id):
        raise NotImplementedError

    async def record_purchase_entry(self, product_id, supplier_name, quantity, unit_cost, received_by):
        raise NotImplementedError
