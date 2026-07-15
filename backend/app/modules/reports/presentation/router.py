"""Reports routes (docs/04-api-specification.md §9). Stubbed for Phase 1."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role

router = APIRouter(prefix="/reports", tags=["reports"])

_SEE_ALSO = "docs/04-api-specification.md#9-reports-reports"
_MA_ROLES = ("manager", "administrator")


@router.get("/sales", status_code=501, dependencies=[Depends(require_role(*_MA_ROLES))])
async def sales_report(from_: str | None = None, to: str | None = None, group_by: str | None = None):
    raise not_implemented("Sales report is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/inventory", status_code=501, dependencies=[Depends(require_role(*_MA_ROLES))])
async def inventory_report():
    raise not_implemented("Inventory report is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/revenue", status_code=501, dependencies=[Depends(require_role(*_MA_ROLES))])
async def revenue_report(from_: str | None = None, to: str | None = None):
    raise not_implemented("Revenue report is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/customers", status_code=501, dependencies=[Depends(require_role("administrator"))])
async def customer_report():
    raise not_implemented("Customer report is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get(
    "/orders", status_code=501, dependencies=[Depends(require_role("employee", "manager", "administrator"))]
)
async def orders_report(from_: str | None = None, to: str | None = None, status: str | None = None):
    raise not_implemented("Orders report is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/{report_type}/export", status_code=501, dependencies=[Depends(require_role(*_MA_ROLES))])
async def export_report(report_type: str, format: str = "csv"):
    raise not_implemented("Report CSV export is not implemented in this Phase 1 demo.", _SEE_ALSO)
