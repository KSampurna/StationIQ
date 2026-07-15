"""Cart use cases — the one fully-working piece of the `orders` module in this Phase 1 slice.

Depends only on interfaces: `catalog.domain.repositories.ProductRepository` (product name/price),
`inventory.domain.repositories.StockRepository` (availability), and this module's own
`CartRepository`/`CouponRepository` ports — never another module's ORM models directly
(docs/02-architecture.md §1.1).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.modules.catalog.domain.repositories import ProductRepository
from app.modules.inventory.domain.repositories import StockRepository
from app.modules.orders.application.dto import CartItemOut, CartOut
from app.modules.orders.domain.entities import Cart, CartItem, Coupon, DiscountType
from app.modules.orders.domain.repositories import CartRepository, CouponRepository


def _calculate_discount(coupon: Coupon, subtotal: Decimal) -> Decimal:
    if coupon.discount_type == DiscountType.PERCENT:
        raw = subtotal * coupon.discount_value / Decimal(100)
    else:
        raw = coupon.discount_value
    if coupon.max_discount_amount is not None:
        raw = min(raw, coupon.max_discount_amount)
    raw = min(raw, subtotal)
    return raw.quantize(Decimal("0.01"))


def _coupon_is_valid_now(coupon: Coupon, subtotal: Decimal) -> bool:
    now = datetime.now(timezone.utc)
    if not coupon.is_active:
        return False
    if not (coupon.valid_from <= now <= coupon.valid_to):
        return False
    if coupon.usage_limit is not None and coupon.times_used >= coupon.usage_limit:
        return False
    if subtotal < coupon.min_order_value:
        return False
    return True


@dataclass(slots=True)
class _CartAssembler:
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def build(self, cart: Cart) -> tuple[CartOut, Cart]:
        """Builds the response DTO; also returns a `Cart` pruned of items whose product no longer
        exists/active (self-healing read — the stored cart is re-saved by the caller if it changed).
        """
        product_ids = [i.product_id for i in cart.items]
        products = {p.id: p for p in await self.product_repository.get_by_ids(product_ids)}
        stock_by_product = await self.stock_repository.get_bulk_by_product_ids(product_ids)

        item_outs: list[CartItemOut] = []
        kept_items: list[CartItem] = []
        subtotal = Decimal("0")
        for item in cart.items:
            product = products.get(item.product_id)
            if product is None or not product.is_active:
                continue  # product deleted/deactivated since being added — drop silently
            kept_items.append(item)
            stock = stock_by_product.get(item.product_id)
            unit_price = product.effective_price
            line_total = (unit_price * item.quantity).quantize(Decimal("0.01"))
            subtotal += line_total
            primary_image = next((img.url for img in product.images if img.is_primary), None)
            item_outs.append(
                CartItemOut(
                    product_id=product.id,
                    sku=product.sku,
                    name=product.name,
                    quantity=item.quantity,
                    unit_price=unit_price,
                    line_total=line_total,
                    availability_status=(stock.availability_status if stock else "out_of_stock"),
                    available_quantity=(stock.quantity_available if stock else 0),
                    primary_image_url=primary_image,
                )
            )

        discount_amount = Decimal("0")
        coupon_code = cart.coupon_code
        if coupon_code:
            coupon = await self.coupon_repository.get_by_code(coupon_code)
            if coupon and _coupon_is_valid_now(coupon, subtotal):
                discount_amount = _calculate_discount(coupon, subtotal)

        total_amount = (subtotal - discount_amount).quantize(Decimal("0.01"))

        pruned_cart = Cart(cart_id=cart.cart_id, items=kept_items, coupon_code=cart.coupon_code)
        cart_out = CartOut(
            cart_id=cart.cart_id,
            items=item_outs,
            item_count=sum(i.quantity for i in item_outs),
            subtotal=subtotal,
            coupon_code=coupon_code,
            discount_amount=discount_amount,
            total_amount=total_amount,
        )
        return cart_out, pruned_cart


@dataclass(slots=True)
class GetCartUseCase:
    cart_repository: CartRepository
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def execute(self, cart_id: str) -> CartOut:
        cart = await self.cart_repository.get(cart_id)
        assembler = _CartAssembler(self.product_repository, self.stock_repository, self.coupon_repository)
        cart_out, pruned = await assembler.build(cart)
        if len(pruned.items) != len(cart.items):
            await self.cart_repository.save(pruned)
        return cart_out


@dataclass(slots=True)
class AddCartItemUseCase:
    cart_repository: CartRepository
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def execute(self, cart_id: str, product_id: UUID, quantity: int) -> CartOut:
        product = await self.product_repository.get_by_id(product_id)
        if product is None or not product.is_active:
            raise NotFoundError("Product not found", code="PRODUCT_NOT_FOUND")

        cart = await self.cart_repository.get(cart_id)
        existing = next((i for i in cart.items if i.product_id == product_id), None)
        new_quantity = quantity + (existing.quantity if existing else 0)

        stock = await self.stock_repository.get_by_product_id(product_id)
        available = stock.quantity_available if stock else 0
        if new_quantity > available:
            raise ConflictError(
                "Requested quantity exceeds available stock", code="OUT_OF_STOCK",
                details={"productId": str(product_id), "availableQuantity": available},
            )

        if existing:
            existing.quantity = new_quantity
        else:
            cart.items.append(CartItem(product_id=product_id, quantity=new_quantity))

        await self.cart_repository.save(cart)
        assembler = _CartAssembler(self.product_repository, self.stock_repository, self.coupon_repository)
        cart_out, _ = await assembler.build(cart)
        return cart_out


@dataclass(slots=True)
class UpdateCartItemUseCase:
    cart_repository: CartRepository
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def execute(self, cart_id: str, product_id: UUID, quantity: int) -> CartOut:
        cart = await self.cart_repository.get(cart_id)
        item = next((i for i in cart.items if i.product_id == product_id), None)
        if item is None:
            raise NotFoundError("Item not in cart", code="CART_ITEM_NOT_FOUND")

        stock = await self.stock_repository.get_by_product_id(product_id)
        available = stock.quantity_available if stock else 0
        if quantity > available:
            raise ConflictError(
                "Requested quantity exceeds available stock", code="OUT_OF_STOCK",
                details={"productId": str(product_id), "availableQuantity": available},
            )
        item.quantity = quantity
        await self.cart_repository.save(cart)
        assembler = _CartAssembler(self.product_repository, self.stock_repository, self.coupon_repository)
        cart_out, _ = await assembler.build(cart)
        return cart_out


@dataclass(slots=True)
class RemoveCartItemUseCase:
    cart_repository: CartRepository
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def execute(self, cart_id: str, product_id: UUID) -> CartOut:
        cart = await self.cart_repository.get(cart_id)
        cart.items = [i for i in cart.items if i.product_id != product_id]
        await self.cart_repository.save(cart)
        assembler = _CartAssembler(self.product_repository, self.stock_repository, self.coupon_repository)
        cart_out, _ = await assembler.build(cart)
        return cart_out


@dataclass(slots=True)
class ApplyCouponUseCase:
    cart_repository: CartRepository
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def execute(self, cart_id: str, code: str) -> CartOut:
        cart = await self.cart_repository.get(cart_id)
        assembler = _CartAssembler(self.product_repository, self.stock_repository, self.coupon_repository)
        # subtotal without any coupon applied yet, to validate min_order_value
        probe_cart = Cart(cart_id=cart.cart_id, items=cart.items, coupon_code=None)
        probe_out, _ = await assembler.build(probe_cart)

        coupon = await self.coupon_repository.get_by_code(code.strip().upper())
        if coupon is None or not _coupon_is_valid_now(coupon, probe_out.subtotal):
            raise ValidationError(
                "Coupon code is invalid, expired, or the order does not meet its minimum value",
                code="INVALID_COUPON",
            )

        cart.coupon_code = coupon.code
        await self.cart_repository.save(cart)
        cart_out, _ = await assembler.build(cart)
        return cart_out


@dataclass(slots=True)
class RemoveCouponUseCase:
    cart_repository: CartRepository
    product_repository: ProductRepository
    stock_repository: StockRepository
    coupon_repository: CouponRepository

    async def execute(self, cart_id: str) -> CartOut:
        cart = await self.cart_repository.get(cart_id)
        cart.coupon_code = None
        await self.cart_repository.save(cart)
        assembler = _CartAssembler(self.product_repository, self.stock_repository, self.coupon_repository)
        cart_out, _ = await assembler.build(cart)
        return cart_out
