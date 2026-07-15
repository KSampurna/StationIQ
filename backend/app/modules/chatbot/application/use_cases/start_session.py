from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.modules.chatbot.domain.entities import ChatSession
from app.modules.chatbot.domain.repositories import ChatSessionRepository


@dataclass(slots=True)
class StartSessionUseCase:
    chat_session_repository: ChatSessionRepository

    async def execute(self, customer_id: UUID | None) -> ChatSession:
        return await self.chat_session_repository.create(customer_id)
