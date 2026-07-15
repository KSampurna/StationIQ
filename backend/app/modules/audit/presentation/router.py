"""Audit routes (docs/04-api-specification.md §13). Stubbed for Phase 1."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role

router = APIRouter(tags=["audit"])


@router.get("/audit-logs", status_code=501, dependencies=[Depends(require_role("administrator"))])
async def query_audit_logs(entity_type: str | None = None, entity_id: str | None = None, from_: str | None = None, to: str | None = None):
    raise not_implemented(
        "Audit log querying is not implemented in this Phase 1 demo.",
        "docs/04-api-specification.md#13-audit-audit",
    )
