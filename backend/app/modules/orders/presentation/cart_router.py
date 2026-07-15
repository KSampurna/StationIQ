"""Cart routes (docs/04-api-specification.md §6). Fully working — Redis-backed cart, real coupon
lookup against the `coupons` table. Placed under the `orders` bounded context per
docs/02-architecture.md §4.2 ("orders bounded context owns pre-order state and coupons").

Guests are identified by `X-Guest-Cart-Id` (client-generated UUID); logged-in customers would use
their JWT `sub` claim — since `identity` is stubbed, `get_current_user_optional` currently always
resolves to `None` unless a validly-signed token is presented, so guest carts are the primary path
exercised in this Phase 1 demo, but the customer-cart code path is real and ready.
"""
from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header

from app.core.container import CartStoreDep, CouponRepositoryDep, ProductRepositoryDep, StockRepositoryDep
from app.core.exceptions import ValidationError
from app.modules.identity.presentation.deps import CurrentUser, get_current_user_optional
from app.modules.orders.application.dto import AddCartItemRequest, ApplyCouponRequest, CartOut, UpdateCartItemRequest
from app.modules.orders.application.use_cases.cart_use_cases import (
    AddCartItemUseCase,
    ApplyCouponUseCase,
    GetCartUseCase,
    RemoveCartItemUseCase,
    RemoveCouponUseCase,
    UpdateCartItemUseCase,
)

router = APIRouter(prefix="/cart", tags=["cart"])


async def resolve_cart_id(
    current_user: Annotated[CurrentUser | None, Depends(get_current_user_optional)],
    x_guest_cart_id: Annotated[str | None, Header(alias="X-Guest-Cart-Id")] = None,
) -> str:
    if current_user is not None:
        return f"customer:{current_user.id}"
    if x_guest_cart_id:
        return f"guest:{x_guest_cart_id}"
    raise ValidationError(
        "X-Guest-Cart-Id header is required for guest cart access", code="GUEST_CART_ID_REQUIRED"
    )


CartIdDep = Annotated[str, Depends(resolve_cart_id)]


@router.get("", response_model=CartOut)
async def get_cart(
    cart_id: CartIdDep,
    cart_store: CartStoreDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    coupon_repository: CouponRepositoryDep,
) -> CartOut:
    use_case = GetCartUseCase(cart_store, product_repository, stock_repository, coupon_repository)
    return await use_case.execute(cart_id)


@router.post("/items", response_model=CartOut)
async def add_item(
    body: AddCartItemRequest,
    cart_id: CartIdDep,
    cart_store: CartStoreDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    coupon_repository: CouponRepositoryDep,
) -> CartOut:
    use_case = AddCartItemUseCase(cart_store, product_repository, stock_repository, coupon_repository)
    return await use_case.execute(cart_id, body.product_id, body.quantity)


@router.put("/items/{product_id}", response_model=CartOut)
async def update_item(
    product_id: UUID,
    body: UpdateCartItemRequest,
    cart_id: CartIdDep,
    cart_store: CartStoreDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    coupon_repository: CouponRepositoryDep,
) -> CartOut:
    use_case = UpdateCartItemUseCase(cart_store, product_repository, stock_repository, coupon_repository)
    return await use_case.execute(cart_id, product_id, body.quantity)


@router.delete("/items/{product_id}", response_model=CartOut)
async def remove_item(
    product_id: UUID,
    cart_id: CartIdDep,
    cart_store: CartStoreDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    coupon_repository: CouponRepositoryDep,
) -> CartOut:
    use_case = RemoveCartItemUseCase(cart_store, product_repository, stock_repository, coupon_repository)
    return await use_case.execute(cart_id, product_id)


@router.post("/coupon", response_model=CartOut)
async def apply_coupon(
    body: ApplyCouponRequest,
    cart_id: CartIdDep,
    cart_store: CartStoreDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    coupon_repository: CouponRepositoryDep,
) -> CartOut:
    use_case = ApplyCouponUseCase(cart_store, product_repository, stock_repository, coupon_repository)
    return await use_case.execute(cart_id, body.code)


@router.delete("/coupon", response_model=CartOut)
async def remove_coupon(
    cart_id: CartIdDep,
    cart_store: CartStoreDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    coupon_repository: CouponRepositoryDep,
) -> CartOut:
    use_case = RemoveCouponUseCase(cart_store, product_repository, stock_repository, coupon_repository)
    return await use_case.execute(cart_id)
