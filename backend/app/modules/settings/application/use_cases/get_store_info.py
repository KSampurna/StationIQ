from __future__ import annotations

from dataclasses import dataclass

from app.modules.settings.application.dto import StoreInfoOut
from app.modules.settings.domain.repositories import SettingsRepository

STORE_INFO_KEYS = ["store_name", "store_timings", "accepted_payment_methods", "support_contact"]


@dataclass(slots=True)
class GetStoreInfoUseCase:
    settings_repository: SettingsRepository

    async def execute(self) -> StoreInfoOut:
        entries = await self.settings_repository.get_many(STORE_INFO_KEYS)
        return StoreInfoOut(
            store_name=(entries.get("store_name").value if "store_name" in entries else "StationIQ"),
            store_timings=(entries.get("store_timings").value if "store_timings" in entries else None),
            accepted_payment_methods=(
                entries.get("accepted_payment_methods").value if "accepted_payment_methods" in entries else []
            ),
            support_contact=(entries.get("support_contact").value if "support_contact" in entries else None),
        )
