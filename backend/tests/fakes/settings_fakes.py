from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.modules.settings.domain.entities import SettingEntry


@dataclass
class FakeSettingsRepository:
    values: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.values:
            self.values = {
                "store_name": "StationIQ",
                "store_timings": {"mon_sat": "9:00 AM - 8:00 PM", "sun": "10:00 AM - 6:00 PM"},
                "accepted_payment_methods": ["upi", "credit_card", "debit_card", "cod"],
                "support_contact": {"phone": "+91-98765-43210", "email": "support@stationiq.example"},
            }

    async def get(self, key: str) -> SettingEntry | None:
        if key not in self.values:
            return None
        return SettingEntry(key=key, value=self.values[key], updated_at=datetime.now(timezone.utc))

    async def get_many(self, keys: list[str]) -> dict[str, SettingEntry]:
        out = {}
        for k in keys:
            entry = await self.get(k)
            if entry:
                out[k] = entry
        return out

    async def set(self, key: str, value) -> SettingEntry:
        self.values[key] = value
        return SettingEntry(key=key, value=value, updated_at=datetime.now(timezone.utc))
