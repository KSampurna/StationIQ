"""Order placement/status/cancel/invoice routes (docs/04-api-specification.md §5). Stubbed for
Phase 1 — cart + coupon (the real parts of `orders`) live in `cart_router.py`.
"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role
from app.shared_kernel.camel_model import CamelModel

router = APIRouter(prefix="/orders", tags=["orders"])

_SEE_ALSO = "docs/04-api-specification.md#5-orders-orders"


class PlaceOrderRequest(CamelModel):
    shipping_address_id: UUID
    billing_address_id: UUID
    delivery_option: str = "standard"
    payment_method: str
    coupon_code: str | None = None


class UpdateOrderStatusRequest(CamelModel):
    status: str
    note: str | None = None


@router.get("", status_code=501)
async def list_orders(status: str | None = None, customer_id: UUID | None = Query(default=None, alias="customerId")):
    raise not_implemented("Order listing is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("", status_code=501)
async def place_order(body: PlaceOrderRequest):
    raise not_implemented("Order placement is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/{order_id}", status_code=501)
async def get_order(order_id: UUID):
    raise not_implemented("Order detail is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.patch(
    "/{order_id}/status", status_code=501, dependencies=[Depends(require_role("employee", "manager", "administrator"))]
)
async def update_order_status(order_id: UUID, body: UpdateOrderStatusRequest):
    raise not_implemented("Order status update is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/{order_id}/cancel", status_code=501)
async def cancel_order(order_id: UUID):
    raise not_implemented("Order cancellation is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/{order_id}/invoice", status_code=501)
async def get_order_invoice(order_id: UUID):
    raise not_implemented("Invoice generation is not implemented in this Phase 1 demo.", _SEE_ALSO)
