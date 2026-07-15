"""Inventory routes (docs/04-api-specification.md §4).

Fully working (read-only, per task scope): `GET /inventory`, `GET /inventory/{productId}`,
`GET /inventory/low-stock`. Write endpoints (adjustments, purchase entries) are stubbed (501).
All endpoints require Employee/Manager/Administrator per docs/09-security.md's RBAC matrix — the
`identity` module is stubbed, but `app.core.security` JWT verification is real, so a validly signed
token with one of these roles (however issued) is honored.
"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.container import StockRepositoryDep
from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role
from app.modules.inventory.application.dto import StockOut
from app.modules.inventory.application.use_cases.get_stock import (
    GetStockUseCase,
    ListLowStockUseCase,
    ListStockUseCase,
)
from app.shared_kernel.pagination import Page

router = APIRouter(prefix="/inventory", tags=["inventory"])

_STAFF_ROLES = ("employee", "manager", "administrator")
_SEE_ALSO = "docs/04-api-specification.md#4-inventory-inventory"


@router.get("", response_model=Page[StockOut], dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def list_inventory(
    stock_repository: StockRepositoryDep,
    low_stock: bool = False,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> Page[StockOut]:
    if low_stock:
        use_case = ListLowStockUseCase(stock_repository=stock_repository)
    else:
        use_case = ListStockUseCase(stock_repository=stock_repository)
    return await use_case.execute(page=page, page_size=page_size)


@router.get("/low-stock", response_model=Page[StockOut], dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def low_stock(
    stock_repository: StockRepositoryDep,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> Page[StockOut]:
    use_case = ListLowStockUseCase(stock_repository=stock_repository)
    return await use_case.execute(page=page, page_size=page_size)


@router.get(
    "/{product_id}", response_model=StockOut, dependencies=[Depends(require_role(*_STAFF_ROLES))]
)
async def get_stock(product_id: UUID, stock_repository: StockRepositoryDep) -> StockOut:
    use_case = GetStockUseCase(stock_repository=stock_repository)
    return await use_case.execute(product_id)


@router.post(
    "/{product_id}/adjustments", status_code=501, dependencies=[Depends(require_role("manager", "administrator"))]
)
async def create_adjustment(product_id: UUID):
    raise not_implemented("Stock adjustments are not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get(
    "/{product_id}/adjustments", status_code=501, dependencies=[Depends(require_role("manager", "administrator"))]
)
async def list_adjustments(product_id: UUID):
    raise not_implemented("Stock adjustment history is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.post(
    "/purchase-entries", status_code=501, dependencies=[Depends(require_role("manager", "administrator"))]
)
async def create_purchase_entry():
    raise not_implemented("Purchase entry recording is not implemented in this Phase 1 demo.", _SEE_ALSO)
