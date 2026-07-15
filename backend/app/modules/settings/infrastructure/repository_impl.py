from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.settings.domain.entities import SettingEntry
from app.modules.settings.infrastructure.models import SettingModel


def _to_domain(model: SettingModel) -> SettingEntry:
    return SettingEntry(key=model.key, value=model.value, updated_at=model.updated_at)


class SettingsRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, key: str) -> SettingEntry | None:
        model = await self.session.get(SettingModel, key)
        return _to_domain(model) if model else None

    async def get_many(self, keys: list[str]) -> dict[str, SettingEntry]:
        stmt = select(SettingModel).where(SettingModel.key.in_(keys))
        rows = (await self.session.execute(stmt)).scalars().all()
        return {m.key: _to_domain(m) for m in rows}

    async def set(self, key: str, value) -> SettingEntry:
        stmt = (
            pg_insert(SettingModel)
            .values(key=key, value=value)
            .on_conflict_do_update(index_elements=[SettingModel.key], set_={"value": value})
            .returning(SettingModel)
        )
        result = await self.session.execute(stmt)
        await self.session.commit()
        return _to_domain(result.scalar_one())
