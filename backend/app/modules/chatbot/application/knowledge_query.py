"""`KnowledgeQueryService` — turns `(intent, entities)` into DB queries against the *existing*
catalog/inventory/settings repository interfaces (docs/05-ai-chatbot-architecture.md §2). No
duplicate query logic: this is the same `ProductRepository`/`StockRepository` used by the REST
catalog/inventory endpoints, so the chatbot and storefront can never disagree on stock/price.

`ORDER_STATUS` is intentionally NOT resolved here: the `orders` module is stubbed in this Phase 1
slice, so `send_message.py` routes that intent straight to `EscalationHandler` instead of calling
this service (see docs task scope).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.modules.catalog.domain.repositories import (
    BrandRepository,
    CategoryRepository,
    ProductRepository,
    ProductSearchFilters,
)
from app.modules.chatbot.domain.entities import KnowledgeResult
from app.modules.inventory.domain.repositories import StockRepository
from app.modules.settings.domain.repositories import SettingsRepository

_CHAT_RESULT_LIMIT = 5


@dataclass(slots=True)
class KnowledgeQueryService:
    product_repository: ProductRepository
    stock_repository: StockRepository
    category_repository: CategoryRepository
    settings_repository: SettingsRepository
    brand_repository: BrandRepository

    async def _category_slug_by_name(self, name: str | None) -> str | None:
        if not name:
            return None
        for c in await self.category_repository.list_all():
            if c.name.lower() == name.lower():
                return c.slug
        return None

    async def _brand_slug_by_name(self, name: str | None) -> str | None:
        if not name:
            return None
        for b in await self.brand_repository.list_all():
            if b.name.lower() == name.lower():
                return b.slug
        return None

    async def search_products(self, entities: dict[str, Any], limit: int = _CHAT_RESULT_LIMIT) -> KnowledgeResult:
        category_slug = await self._category_slug_by_name(entities.get("category"))
        brand_slug = await self._brand_slug_by_name(entities.get("brand"))
        filters = ProductSearchFilters(
            q=entities.get("keyword"),
            category_slug=category_slug,
            brand_slug=brand_slug,
            max_price=entities.get("max_price"),
            page=1,
            page_size=limit,
        )
        products, total = await self.product_repository.search(filters)
        if not products and entities.get("keyword"):
            # Fall back to fuzzy trigram match on the raw keyword (catches things the structured
            # filter missed, e.g. "sketch pens" which isn't a category/brand name).
            products = await self.product_repository.search_by_keyword(entities["keyword"], limit=limit)
            total = len(products)
        stock_by_product = await self.stock_repository.get_bulk_by_product_ids([p.id for p in products])
        return KnowledgeResult(products=products, extra={"stock": stock_by_product, "total": total})

    async def price_lookup(self, entities: dict[str, Any]) -> KnowledgeResult:
        result = await self.search_products(entities, limit=3)
        return result

    async def stock_check(self, entities: dict[str, Any]) -> KnowledgeResult:
        result = await self.search_products(entities, limit=1)
        if result.products:
            stock = result.extra["stock"].get(result.products[0].id)
            result.stock_available_quantity = stock.quantity_available if stock else 0
        return result

    async def category_browse(self, entities: dict[str, Any]) -> KnowledgeResult:
        if entities.get("category"):
            return await self.search_products(entities, limit=_CHAT_RESULT_LIMIT)
        categories = await self.category_repository.list_all()
        return KnowledgeResult(categories=[c.name for c in categories])

    async def store_info(self) -> KnowledgeResult:
        entry = await self.settings_repository.get("store_timings")
        return KnowledgeResult(store_timings=entry.value if entry else None)

    async def payment_info(self) -> KnowledgeResult:
        entry = await self.settings_repository.get("accepted_payment_methods")
        return KnowledgeResult(accepted_payment_methods=(entry.value if entry else []))
