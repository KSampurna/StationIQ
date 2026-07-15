from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.exceptions import NotFoundError
from app.modules.chatbot.application.escalation_handler import EscalationHandler
from app.modules.chatbot.domain.repositories import ChatMessageRepository, ChatSessionRepository


@dataclass(slots=True)
class EscalateSessionUseCase:
    chat_session_repository: ChatSessionRepository
    chat_message_repository: ChatMessageRepository
    escalation_handler: EscalationHandler

    async def execute(self, session_id: UUID, reason: str | None) -> str:
        session = await self.chat_session_repository.get_by_id(session_id)
        if session is None:
            raise NotFoundError("Chat session not found", code="CHAT_SESSION_NOT_FOUND")
        reply = await self.escalation_handler.handle_escalation(
            session_id, reason or "Customer explicitly requested human support"
        )
        await self.chat_message_repository.add(
            session_id, sender="system", message_text=reply, intent=None, entities={}
        )
        return reply
