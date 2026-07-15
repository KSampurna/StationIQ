"""Pydantic request/response schemas for the catalog module (docs/04-api-specification.md §2-3)."""
from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import Field

from app.modules.inventory.domain.entities import AvailabilityStatus
from app.shared_kernel.camel_model import CamelModel, DecimalAsNumber


class ProductImageOut(CamelModel):
    id: UUID
    url: str
    alt_text: str | None
    sort_order: int
    is_primary: bool


class ProductSummary(CamelModel):
    id: UUID
    sku: str
    name: str
    brand: str | None
    category: str | None
    price: DecimalAsNumber
    discount_percent: DecimalAsNumber
    effective_price: DecimalAsNumber
    rating: DecimalAsNumber
    review_count: int
    available_quantity: int
    availability_status: AvailabilityStatus
    primary_image_url: str | None


class ProductDetail(CamelModel):
    id: UUID
    sku: str
    barcode: str | None
    name: str
    slug: str
    description: str | None
    specifications: dict[str, Any]
    category: str | None
    category_id: int
    brand: str | None
    brand_id: int | None
    price: DecimalAsNumber
    discount_percent: DecimalAsNumber
    effective_price: DecimalAsNumber
    tax_rate: DecimalAsNumber
    rating: DecimalAsNumber
    review_count: int
    is_active: bool
    is_best_seller: bool
    is_new_arrival: bool
    available_quantity: int
    availability_status: AvailabilityStatus
    images: list[ProductImageOut] = Field(default_factory=list)


class CategoryOut(CamelModel):
    id: int
    name: str
    slug: str
    parent_id: int | None
    description: str | None
    image_url: str | None


class BrandOut(CamelModel):
    id: int
    name: str
    slug: str
    logo_url: str | None
