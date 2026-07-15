"""Redis-backed cart store (docs/02-architecture.md §4.2: Redis, TTL 30 days).

Placed in the `orders` bounded context — "orders bounded context owns pre-order state and coupons"
per the task scope — even though it's the only piece of `orders` infrastructure that talks to Redis
instead of Postgres.
"""
from __future__ import annotations

import json
from uuid import UUID

from redis.asyncio import Redis

from app.modules.orders.domain.entities import Cart, CartItem

CART_TTL_SECONDS = 30 * 24 * 60 * 60  # 30 days


def _key(cart_id: str) -> str:
    return f"cart:{cart_id}"


class RedisCartStore:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def get(self, cart_id: str) -> Cart:
        raw = await self.redis.get(_key(cart_id))
        if not raw:
            return Cart(cart_id=cart_id, items=[], coupon_code=None)
        data = json.loads(raw)
        items = [CartItem(product_id=UUID(i["product_id"]), quantity=i["quantity"]) for i in data.get("items", [])]
        return Cart(cart_id=cart_id, items=items, coupon_code=data.get("coupon_code"))

    async def save(self, cart: Cart) -> None:
        data = {
            "items": [{"product_id": str(i.product_id), "quantity": i.quantity} for i in cart.items],
            "coupon_code": cart.coupon_code,
        }
        await self.redis.set(_key(cart.cart_id), json.dumps(data), ex=CART_TTL_SECONDS)

    async def delete(self, cart_id: str) -> None:
        await self.redis.delete(_key(cart_id))
