from __future__ import annotations

from app.modules.orders.domain.entities import Coupon, DiscountType
from app.modules.orders.infrastructure.models import CouponModel


def coupon_to_domain(model: CouponModel) -> Coupon:
    return Coupon(
        id=model.id,
        code=model.code,
        description=model.description,
        discount_type=DiscountType(model.discount_type),
        discount_value=model.discount_value,
        min_order_value=model.min_order_value,
        max_discount_amount=model.max_discount_amount,
        valid_from=model.valid_from,
        valid_to=model.valid_to,
        usage_limit=model.usage_limit,
        times_used=model.times_used,
        is_active=model.is_active,
    )
