"""Repository ports (interfaces) for the catalog bounded context.

`infrastructure/repository_impl.py` implements these against SQLAlchemy; `application/use_cases`
and other modules (e.g. `chatbot.KnowledgeQueryService`) depend only on these Protocols, never on
the ORM models directly (docs/02-architecture.md §4.1).
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
from uuid import UUID

from app.modules.catalog.domain.entities import Brand, Category, Product


@dataclass(slots=True)
class ProductSearchFilters:
    q: str | None = None
    category_slug: str | None = None
    brand_slug: str | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    in_stock: bool | None = None
    sort: str | None = None  # price_asc | price_desc | newest | rating
    page: int = 1
    page_size: int = 20


class ProductRepository(Protocol):
    async def search(self, filters: ProductSearchFilters) -> tuple[list[Product], int]:
        """Returns (page of products, total count)."""
        ...

    async def get_by_id(self, product_id: UUID) -> Product | None: ...

    async def get_by_slug(self, slug: str) -> Product | None: ...

    async def get_by_ids(self, product_ids: list[UUID]) -> list[Product]: ...

    async def list_related(self, product: Product, limit: int = 8) -> list[Product]: ...

    async def search_by_keyword(self, keyword: str, limit: int = 10) -> list[Product]:
        """Fuzzy/trigram ILIKE match on products.name — used by catalog search and the chatbot."""
        ...


class CategoryRepository(Protocol):
    async def list_all(self) -> list[Category]: ...

    async def get_by_slug(self, slug: str) -> Category | None: ...

    async def get_by_id(self, category_id: int) -> Category | None: ...


class BrandRepository(Protocol):
    async def list_all(self) -> list[Brand]: ...

    async def get_by_slug(self, slug: str) -> Brand | None: ...

    async def get_by_id(self, brand_id: int) -> Brand | None: ...
