from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.modules.orders.domain.entities import Cart, Coupon, DiscountType


@dataclass
class FakeCartRepository:
    carts: dict[str, Cart] = field(default_factory=dict)

    async def get(self, cart_id: str) -> Cart:
        if cart_id not in self.carts:
            return Cart(cart_id=cart_id, items=[], coupon_code=None)
        stored = self.carts[cart_id]
        return Cart(cart_id=stored.cart_id, items=list(stored.items), coupon_code=stored.coupon_code)

    async def save(self, cart: Cart) -> None:
        self.carts[cart.cart_id] = Cart(cart_id=cart.cart_id, items=list(cart.items), coupon_code=cart.coupon_code)

    async def delete(self, cart_id: str) -> None:
        self.carts.pop(cart_id, None)


@dataclass
class FakeCouponRepository:
    coupons: dict[str, Coupon] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.coupons:
            now = datetime.now(timezone.utc)
            self.coupons["WELCOME10"] = Coupon(
                id=1, code="WELCOME10", description="10% off", discount_type=DiscountType.PERCENT,
                discount_value=Decimal("10"), min_order_value=Decimal("50"),
                max_discount_amount=Decimal("100"),
                valid_from=now - timedelta(days=30), valid_to=now + timedelta(days=30),
                usage_limit=None, times_used=0, is_active=True,
            )
            self.coupons["EXPIRED5"] = Coupon(
                id=2, code="EXPIRED5", description="expired", discount_type=DiscountType.FLAT,
                discount_value=Decimal("5"), min_order_value=Decimal("0"),
                max_discount_amount=None,
                valid_from=now - timedelta(days=60), valid_to=now - timedelta(days=1),
                usage_limit=None, times_used=0, is_active=True,
            )

    async def get_by_code(self, code: str) -> Coupon | None:
        return self.coupons.get(code.upper())

    async def increment_usage(self, code: str) -> None:
        coupon = self.coupons.get(code.upper())
        if coupon:
            coupon.times_used += 1
