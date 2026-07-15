from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.exceptions import NotFoundError
from app.modules.chatbot.domain.entities import ChatMessage
from app.modules.chatbot.domain.repositories import ChatMessageRepository, ChatSessionRepository


@dataclass(slots=True)
class GetMessagesUseCase:
    chat_session_repository: ChatSessionRepository
    chat_message_repository: ChatMessageRepository

    async def execute(self, session_id: UUID) -> list[ChatMessage]:
        session = await self.chat_session_repository.get_by_id(session_id)
        if session is None:
            raise NotFoundError("Chat session not found", code="CHAT_SESSION_NOT_FOUND")
        return await self.chat_message_repository.list_for_session(session_id)
