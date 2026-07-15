from __future__ import annotations

from typing import Protocol

from app.modules.audit.domain.entities import AuditLogEntry


class AuditLogRepository(Protocol):
    async def append(self, entry: AuditLogEntry) -> None: ...

    async def query(
        self, entity_type: str | None, entity_id: str | None, page: int, page_size: int
    ) -> tuple[list[AuditLogEntry], int]: ...
