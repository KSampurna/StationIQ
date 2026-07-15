from __future__ import annotations

from typing import Protocol

from app.modules.settings.domain.entities import SettingEntry


class SettingsRepository(Protocol):
    async def get(self, key: str) -> SettingEntry | None: ...

    async def get_many(self, keys: list[str]) -> dict[str, SettingEntry]: ...

    async def set(self, key: str, value) -> SettingEntry: ...
