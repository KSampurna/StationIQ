"""Cart + coupon request/response schemas (docs/04-api-specification.md §6)."""
from __future__ import annotations

from uuid import UUID

from pydantic import Field

from app.modules.inventory.domain.entities import AvailabilityStatus
from app.shared_kernel.camel_model import CamelModel, DecimalAsNumber


class AddCartItemRequest(CamelModel):
    product_id: UUID
    quantity: int = Field(gt=0)


class UpdateCartItemRequest(CamelModel):
    quantity: int = Field(gt=0)


class ApplyCouponRequest(CamelModel):
    code: str


class CartItemOut(CamelModel):
    product_id: UUID
    sku: str
    name: str
    quantity: int
    unit_price: DecimalAsNumber
    line_total: DecimalAsNumber
    availability_status: AvailabilityStatus
    available_quantity: int
    primary_image_url: str | None


class CartOut(CamelModel):
    cart_id: str
    items: list[CartItemOut] = Field(default_factory=list)
    item_count: int
    subtotal: DecimalAsNumber
    coupon_code: str | None
    discount_amount: DecimalAsNumber
    total_amount: DecimalAsNumber
