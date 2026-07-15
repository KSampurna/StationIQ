"""Pure domain entities for the catalog bounded context — no ORM, no framework imports.

Per docs/02-architecture.md §4.1. Read-oriented entities carry a few denormalized fields
(`category_name`, `brand_name`) populated by the repository join — a pragmatic read-model choice,
not a coupling to another module's schema (catalog owns `products.category_id`/`brand_id` FKs).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID


@dataclass(slots=True)
class Brand:
    id: int
    name: str
    slug: str
    logo_url: str | None = None
    created_at: datetime | None = None


@dataclass(slots=True)
class Category:
    id: int
    name: str
    slug: str
    parent_category_id: int | None = None
    description: str | None = None
    image_url: str | None = None
    created_at: datetime | None = None


@dataclass(slots=True)
class ProductImage:
    id: UUID
    url: str
    alt_text: str | None
    sort_order: int
    is_primary: bool


@dataclass(slots=True)
class Product:
    id: UUID
    sku: str
    barcode: str | None
    name: str
    slug: str
    description: str | None
    specifications: dict[str, Any]
    category_id: int
    brand_id: int | None
    price: Decimal
    discount_percent: Decimal
    tax_rate: Decimal
    rating_avg: Decimal
    review_count: int
    is_active: bool
    is_best_seller: bool
    is_new_arrival: bool
    created_at: datetime
    updated_at: datetime
    category_name: str | None = None
    brand_name: str | None = None
    images: list[ProductImage] = field(default_factory=list)

    @property
    def effective_price(self) -> Decimal:
        discount = (self.price * self.discount_percent / Decimal(100)).quantize(Decimal("0.01"))
        return (self.price - discount).quantize(Decimal("0.01"))
