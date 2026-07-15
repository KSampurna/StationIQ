"""Settings routes (docs/04-api-specification.md §12). `GET /settings/store-info` is fully working
(public read from the `settings` key/value table). `PUT /settings/store-info` (Admin-only write) is
stubbed.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.container import SettingsRepositoryDep
from app.core.stubs import not_implemented
from app.modules.identity.presentation.deps import require_role
from app.modules.settings.application.dto import StoreInfoOut, StoreInfoUpdateRequest
from app.modules.settings.application.use_cases.get_store_info import GetStoreInfoUseCase

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/store-info", response_model=StoreInfoOut)
async def get_store_info(settings_repository: SettingsRepositoryDep) -> StoreInfoOut:
    use_case = GetStoreInfoUseCase(settings_repository=settings_repository)
    return await use_case.execute()


@router.put("/store-info", status_code=501, dependencies=[Depends(require_role("administrator"))])
async def update_store_info(body: StoreInfoUpdateRequest):
    raise not_implemented(
        "Updating store info is not implemented in this Phase 1 demo.",
        "docs/04-api-specification.md#12-settings-settings--used-by-both-storefront-public-read-and-chatbot",
    )
