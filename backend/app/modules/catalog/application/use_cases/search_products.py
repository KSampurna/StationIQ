from __future__ import annotations

from dataclasses import dataclass

from app.modules.catalog.application.dto import ProductSummary
from app.modules.catalog.application.mappers import to_product_summary
from app.modules.catalog.domain.repositories import ProductRepository, ProductSearchFilters
from app.modules.inventory.domain.repositories import StockRepository
from app.shared_kernel.pagination import Page


@dataclass(slots=True)
class SearchProductsUseCase:
    product_repository: ProductRepository
    stock_repository: StockRepository

    async def execute(self, filters: ProductSearchFilters) -> Page[ProductSummary]:
        products, total = await self.product_repository.search(filters)
        stock_by_product = await self.stock_repository.get_bulk_by_product_ids([p.id for p in products])

        items = [to_product_summary(p, stock_by_product.get(p.id)) for p in products]

        if filters.in_stock:
            items = [i for i in items if i.available_quantity > 0]

        return Page.create(items=items, page=filters.page, page_size=filters.page_size, total=total)
