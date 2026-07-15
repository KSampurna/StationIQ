"""Payment routes (docs/04-api-specification.md §7). Stubbed for Phase 1."""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Request

from app.core.stubs import not_implemented
from app.shared_kernel.camel_model import CamelModel

router = APIRouter(prefix="/payments", tags=["payments"])

_SEE_ALSO = "docs/04-api-specification.md#7-payments-payments"


class CreatePaymentIntentRequest(CamelModel):
    pass


class ConfirmPaymentRequest(CamelModel):
    provider_reference: str | None = None


@router.post("/{order_id}/intent", status_code=501)
async def create_payment_intent(order_id: UUID, body: CreatePaymentIntentRequest | None = None):
    raise not_implemented("Payment intent creation is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/{order_id}/confirm", status_code=501)
async def confirm_payment(order_id: UUID, body: ConfirmPaymentRequest):
    raise not_implemented("Payment confirmation is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/{order_id}", status_code=501)
async def get_payment(order_id: UUID):
    raise not_implemented("Payment status lookup is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/webhook", status_code=501)
async def payment_webhook(request: Request):
    raise not_implemented("Payment gateway webhook handling is not implemented in this Phase 1 demo.", _SEE_ALSO)
