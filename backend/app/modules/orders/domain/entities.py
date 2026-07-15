"""Pure domain entities for the orders bounded context.

`Cart`/`CartItem` back the fully-working Redis-backed cart (docs/02-architecture.md §4.2).
`Order`/`OrderItem`/`OrderStatusHistory`/`Coupon` exist for shape parity with docs/schema.sql —
`Order*` are part of the stubbed order-placement flow; `Coupon` is real (used by cart coupon apply).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID


@dataclass(slots=True)
class CartItem:
    product_id: UUID
    quantity: int


@dataclass(slots=True)
class Cart:
    cart_id: str
    items: list[CartItem] = field(default_factory=list)
    coupon_code: str | None = None


class DiscountType(str, Enum):
    PERCENT = "percent"
    FLAT = "flat"


@dataclass(slots=True)
class Coupon:
    id: int
    code: str
    description: str | None
    discount_type: DiscountType
    discount_value: Decimal
    min_order_value: Decimal
    max_discount_amount: Decimal | None
    valid_from: datetime
    valid_to: datetime
    usage_limit: int | None
    times_used: int
    is_active: bool


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PACKED = "packed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# Legal forward transitions per docs/schema.sql `order_status` enum + FR-1.7 state machine.
ORDER_STATUS_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
    OrderStatus.CONFIRMED: {OrderStatus.PACKED, OrderStatus.CANCELLED},
    OrderStatus.PACKED: {OrderStatus.SHIPPED, OrderStatus.CANCELLED},
    OrderStatus.SHIPPED: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


@dataclass(slots=True)
class OrderItem:
    id: UUID
    order_id: UUID
    product_id: UUID
    product_name_snapshot: str
    sku_snapshot: str
    unit_price: Decimal
    quantity: int
    discount_amount: Decimal
    line_total: Decimal


@dataclass(slots=True)
class Order:
    id: UUID
    order_number: str
    customer_id: UUID
    status: OrderStatus
    shipping_address_id: UUID
    billing_address_id: UUID
    delivery_option: str
    payment_method: str
    coupon_id: int | None
    subtotal: Decimal
    discount_amount: Decimal
    tax_amount: Decimal
    shipping_fee: Decimal
    total_amount: Decimal
    placed_at: datetime
    updated_at: datetime
    items: list[OrderItem] = field(default_factory=list)


@dataclass(slots=True)
class OrderStatusHistoryEntry:
    id: UUID
    order_id: UUID
    status: OrderStatus
    changed_by: UUID | None
    note: str | None
    changed_at: datetime
