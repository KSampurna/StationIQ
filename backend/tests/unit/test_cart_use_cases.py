"""Unit tests for cart use cases (the fully-working part of `orders`), with fake repositories."""
from __future__ import annotations

import pytest

from app.core.exceptions import ConflictError, ValidationError
from app.modules.orders.application.use_cases.cart_use_cases import (
    AddCartItemUseCase,
    ApplyCouponUseCase,
    GetCartUseCase,
    RemoveCartItemUseCase,
)
from tests.fakes.catalog_fakes import FakeProductRepository, default_catalog
from tests.fakes.inventory_fakes import FakeStockRepository
from tests.fakes.orders_fakes import FakeCartRepository, FakeCouponRepository


def _deps():
    categories, brands, products = default_catalog()
    product_repo = FakeProductRepository(products=products)
    stock_repo = FakeStockRepository()
    for p in products:
        stock_repo.set_stock(p.id, available=5)  # deliberately low, for OUT_OF_STOCK tests
    cart_repo = FakeCartRepository()
    coupon_repo = FakeCouponRepository()
    return cart_repo, product_repo, stock_repo, coupon_repo, products


@pytest.mark.asyncio
async def test_add_item_rejects_when_quantity_exceeds_stock():
    cart_repo, product_repo, stock_repo, coupon_repo, products = _deps()
    product = products[0]  # stock is 5
    use_case = AddCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    with pytest.raises(ConflictError) as exc_info:
        await use_case.execute("guest:abc", product.id, quantity=10)
    assert exc_info.value.code == "OUT_OF_STOCK"


@pytest.mark.asyncio
async def test_add_item_then_get_cart_computes_subtotal():
    cart_repo, product_repo, stock_repo, coupon_repo, products = _deps()
    product = products[0]  # Camlin A4 Notebook: price 95, discount 10% -> effective 85.50
    add_use_case = AddCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    await add_use_case.execute("guest:abc", product.id, quantity=2)

    get_use_case = GetCartUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    cart = await get_use_case.execute("guest:abc")
    assert cart.item_count == 2
    assert cart.subtotal == product.effective_price * 2


@pytest.mark.asyncio
async def test_apply_coupon_rejects_below_min_order_value():
    cart_repo, product_repo, stock_repo, coupon_repo, products = _deps()
    # WELCOME10 requires min_order_value=50; add a single low-stock item priced under that.
    cheap_product = next(p for p in products if p.effective_price < 50)
    add_use_case = AddCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    await add_use_case.execute("guest:xyz", cheap_product.id, quantity=1)

    apply_use_case = ApplyCouponUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    with pytest.raises(ValidationError) as exc_info:
        await apply_use_case.execute("guest:xyz", "WELCOME10")
    assert exc_info.value.code == "INVALID_COUPON"


@pytest.mark.asyncio
async def test_apply_coupon_rejects_expired_coupon():
    cart_repo, product_repo, stock_repo, coupon_repo, products = _deps()
    product = max(products, key=lambda p: p.effective_price)
    add_use_case = AddCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    await add_use_case.execute("guest:exp", product.id, quantity=1)

    apply_use_case = ApplyCouponUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    with pytest.raises(ValidationError):
        await apply_use_case.execute("guest:exp", "EXPIRED5")


@pytest.mark.asyncio
async def test_apply_coupon_succeeds_and_computes_discount():
    cart_repo, product_repo, stock_repo, coupon_repo, products = _deps()
    product = max(products, key=lambda p: p.effective_price)  # geometry box, effective 120
    add_use_case = AddCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    await add_use_case.execute("guest:ok", product.id, quantity=1)

    apply_use_case = ApplyCouponUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    cart = await apply_use_case.execute("guest:ok", "welcome10")  # lowercase input should normalize
    assert cart.coupon_code == "WELCOME10"
    assert cart.discount_amount > 0
    assert cart.total_amount == cart.subtotal - cart.discount_amount


@pytest.mark.asyncio
async def test_remove_item_empties_cart():
    cart_repo, product_repo, stock_repo, coupon_repo, products = _deps()
    product = products[0]
    add_use_case = AddCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    await add_use_case.execute("guest:rm", product.id, quantity=1)

    remove_use_case = RemoveCartItemUseCase(cart_repo, product_repo, stock_repo, coupon_repo)
    cart = await remove_use_case.execute("guest:rm", product.id)
    assert cart.item_count == 0
    assert cart.items == []
