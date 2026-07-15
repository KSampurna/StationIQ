"""SQLAlchemy implementation of `StockRepository`.

Read paths (`get_by_product_id`, `get_bulk_by_product_ids`, `list_all`, `list_low_stock`) are fully
implemented — this is the "read-only for this slice" part of `inventory` per the task scope.
`adjust_stock`/`record_purchase_entry`/`list_adjustments` are intentionally left unimplemented: the
corresponding router endpoints are stubbed (501) and never call them.
"""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalog.infrastructure.models import ProductModel
from app.modules.inventory.domain.entities import PurchaseEntry, StockAdjustment, StockLevel
from app.modules.inventory.infrastructure.mappers import stock_to_domain
from app.modules.inventory.infrastructure.models import InventoryModel


class StockRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_product_id(self, product_id: UUID) -> StockLevel | None:
        stmt = (
            select(InventoryModel, ProductModel.name, ProductModel.sku)
            .join(ProductModel, ProductModel.id == InventoryModel.product_id)
            .where(InventoryModel.product_id == product_id)
        )
        row = (await self.session.execute(stmt)).first()
        if row is None:
            return None
        model, name, sku = row
        return stock_to_domain(model, product_name=name, sku=sku)

    async def get_bulk_by_product_ids(self, product_ids: list[UUID]) -> dict[UUID, StockLevel]:
        if not product_ids:
            return {}
        stmt = select(InventoryModel).where(InventoryModel.product_id.in_(product_ids))
        rows = (await self.session.execute(stmt)).scalars().all()
        return {m.product_id: stock_to_domain(m) for m in rows}

    async def list_all(self, page: int = 1, page_size: int = 20) -> tuple[list[StockLevel], int]:
        from sqlalchemy import func

        count_stmt = select(func.count(InventoryModel.id))
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = (
            select(InventoryModel, ProductModel.name, ProductModel.sku)
            .join(ProductModel, ProductModel.id == InventoryModel.product_id)
            .order_by(ProductModel.name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        rows = (await self.session.execute(stmt)).all()
        return [stock_to_domain(m, product_name=name, sku=sku) for m, name, sku in rows], total

    async def list_low_stock(self, page: int = 1, page_size: int = 20) -> tuple[list[StockLevel], int]:
        from sqlalchemy import func

        condition = InventoryModel.quantity_available <= InventoryModel.reorder_threshold

        count_stmt = select(func.count(InventoryModel.id)).where(condition)
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = (
            select(InventoryModel, ProductModel.name, ProductModel.sku)
            .join(ProductModel, ProductModel.id == InventoryModel.product_id)
            .where(condition)
            .order_by(InventoryModel.quantity_available.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        rows = (await self.session.execute(stmt)).all()
        return [stock_to_domain(m, product_name=name, sku=sku) for m, name, sku in rows], total

    async def adjust_stock(
        self, product_id: UUID, quantity_delta: int, reason: str, note: str | None, adjusted_by: UUID | None
    ) -> StockLevel:
        raise NotImplementedError("Stock adjustment write path is stubbed in this Phase 1 slice.")

    async def list_adjustments(self, product_id: UUID) -> list[StockAdjustment]:
        raise NotImplementedError("Stock adjustment history is stubbed in this Phase 1 slice.")

    async def record_purchase_entry(
        self, product_id: UUID, supplier_name: str, quantity: int, unit_cost, received_by: UUID | None
    ) -> PurchaseEntry:
        raise NotImplementedError("Purchase entry recording is stubbed in this Phase 1 slice.")
