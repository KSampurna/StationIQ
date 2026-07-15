"""Customer profile/address/wishlist + admin customer routes (docs/04-api-specification.md §8).
Stubbed for Phase 1.
"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role
from app.shared_kernel.camel_model import CamelModel

router = APIRouter(prefix="/customers", tags=["customers"])

_SEE_ALSO = "docs/04-api-specification.md#8-customers-customers"
_STAFF_ROLES = ("employee", "manager", "administrator")


class AddressRequest(CamelModel):
    label: str | None = None
    line1: str
    line2: str | None = None
    city: str
    state: str
    postal_code: str
    country: str = "India"
    is_default_shipping: bool = False
    is_default_billing: bool = False


class WishlistAddRequest(CamelModel):
    product_id: UUID


@router.get("/me", status_code=501)
async def get_my_profile():
    raise not_implemented("Customer profile retrieval is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.put("/me", status_code=501)
async def update_my_profile():
    raise not_implemented("Customer profile update is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/me/addresses", status_code=501)
async def list_my_addresses():
    raise not_implemented("Address listing is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/me/addresses", status_code=501)
async def add_my_address(body: AddressRequest):
    raise not_implemented("Address creation is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.put("/me/addresses/{address_id}", status_code=501)
async def update_my_address(address_id: UUID, body: AddressRequest):
    raise not_implemented("Address update is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.delete("/me/addresses/{address_id}", status_code=501)
async def delete_my_address(address_id: UUID):
    raise not_implemented("Address deletion is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/me/wishlist", status_code=501)
async def list_my_wishlist():
    raise not_implemented("Wishlist listing is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post("/me/wishlist", status_code=501)
async def add_to_wishlist(body: WishlistAddRequest):
    raise not_implemented("Adding to wishlist is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.delete("/me/wishlist/{product_id}", status_code=501)
async def remove_from_wishlist(product_id: UUID):
    raise not_implemented("Removing from wishlist is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("", status_code=501, dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def list_customers():
    raise not_implemented("Customer listing (staff) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/{customer_id}", status_code=501, dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def get_customer(customer_id: UUID):
    raise not_implemented("Customer detail (staff) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/{customer_id}/orders", status_code=501, dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def get_customer_orders(customer_id: UUID):
    raise not_implemented("Customer purchase history (staff) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.patch("/{customer_id}/deactivate", status_code=501, dependencies=[Depends(require_role("administrator"))])
async def deactivate_customer(customer_id: UUID):
    raise not_implemented("Customer deactivation is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.patch("/{customer_id}/reactivate", status_code=501, dependencies=[Depends(require_role("administrator"))])
async def reactivate_customer(customer_id: UUID):
    raise not_implemented("Customer reactivation is not implemented in this Phase 1 demo.", _SEE_ALSO)
