"""Dashboard routes (docs/04-api-specification.md §10). Stubbed for Phase 1."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

_SEE_ALSO = "docs/04-api-specification.md#10-dashboard-dashboard"
_STAFF_ROLES = ("employee", "manager", "administrator")


@router.get("/summary", status_code=501, dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def dashboard_summary():
    raise not_implemented("Dashboard summary is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/recent-orders", status_code=501, dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def recent_orders(limit: int = 10):
    raise not_implemented("Recent orders widget is not implemented in this Phase 1 demo.", _SEE_ALSO)


@router.get("/low-stock-alerts", status_code=501, dependencies=[Depends(require_role(*_STAFF_ROLES))])
async def low_stock_alerts():
    raise not_implemented("Low-stock alerts widget is not implemented in this Phase 1 demo.", _SEE_ALSO)
