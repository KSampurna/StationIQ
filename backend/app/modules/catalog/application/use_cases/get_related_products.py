from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.exceptions import NotFoundError
from app.modules.catalog.application.dto import ProductSummary
from app.modules.catalog.application.mappers import to_product_summary
from app.modules.catalog.domain.repositories import ProductRepository
from app.modules.inventory.domain.repositories import StockRepository


@dataclass(slots=True)
class GetRelatedProductsUseCase:
    product_repository: ProductRepository
    stock_repository: StockRepository

    async def execute(self, product_id: UUID, limit: int = 8) -> list[ProductSummary]:
        product = await self.product_repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError("Product not found", code="PRODUCT_NOT_FOUND")
        related = await self.product_repository.list_related(product, limit=limit)
        stock_by_product = await self.stock_repository.get_bulk_by_product_ids([p.id for p in related])
        return [to_product_summary(p, stock_by_product.get(p.id)) for p in related]
