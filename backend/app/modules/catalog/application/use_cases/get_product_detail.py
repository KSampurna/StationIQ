from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.exceptions import NotFoundError
from app.modules.catalog.application.dto import ProductDetail
from app.modules.catalog.application.mappers import to_product_detail
from app.modules.catalog.domain.repositories import ProductRepository
from app.modules.inventory.domain.repositories import StockRepository


@dataclass(slots=True)
class GetProductDetailUseCase:
    product_repository: ProductRepository
    stock_repository: StockRepository

    async def execute(self, product_id: UUID) -> ProductDetail:
        product = await self.product_repository.get_by_id(product_id)
        if product is None or not product.is_active:
            raise NotFoundError("Product not found", code="PRODUCT_NOT_FOUND")
        stock = await self.stock_repository.get_by_product_id(product_id)
        return to_product_detail(product, stock)
