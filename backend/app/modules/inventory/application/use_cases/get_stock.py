from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.exceptions import NotFoundError
from app.modules.inventory.application.dto import StockOut
from app.modules.inventory.domain.repositories import StockRepository


def _to_out(level) -> StockOut:
    return StockOut(
        product_id=level.product_id,
        sku=level.sku,
        product_name=level.product_name,
        quantity_available=level.quantity_available,
        quantity_reserved=level.quantity_reserved,
        reorder_threshold=level.reorder_threshold,
        availability_status=level.availability_status,
        updated_at=level.updated_at,
    )


@dataclass(slots=True)
class GetStockUseCase:
    stock_repository: StockRepository

    async def execute(self, product_id: UUID) -> StockOut:
        level = await self.stock_repository.get_by_product_id(product_id)
        if level is None:
            raise NotFoundError("No inventory record for this product", code="STOCK_NOT_FOUND")
        return _to_out(level)


@dataclass(slots=True)
class ListStockUseCase:
    stock_repository: StockRepository

    async def execute(self, page: int, page_size: int):
        from app.shared_kernel.pagination import Page

        levels, total = await self.stock_repository.list_all(page=page, page_size=page_size)
        return Page.create(items=[_to_out(l) for l in levels], page=page, page_size=page_size, total=total)


@dataclass(slots=True)
class ListLowStockUseCase:
    stock_repository: StockRepository

    async def execute(self, page: int, page_size: int):
        from app.shared_kernel.pagination import Page

        levels, total = await self.stock_repository.list_low_stock(page=page, page_size=page_size)
        return Page.create(items=[_to_out(l) for l in levels], page=page, page_size=page_size, total=total)
