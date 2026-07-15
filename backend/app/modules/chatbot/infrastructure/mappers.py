from __future__ import annotations

from app.modules.chatbot.domain.entities import ChatMessage, ChatSender, ChatSession
from app.modules.chatbot.infrastructure.models import ChatMessageModel, ChatSessionModel


def session_to_domain(model: ChatSessionModel) -> ChatSession:
    return ChatSession(
        id=model.id,
        customer_id=model.customer_id,
        started_at=model.started_at,
        ended_at=model.ended_at,
        escalated_to_human=model.escalated_to_human,
        escalation_reason=model.escalation_reason,
    )


def message_to_domain(model: ChatMessageModel) -> ChatMessage:
    return ChatMessage(
        id=model.id,
        session_id=model.session_id,
        sender=ChatSender(model.sender),
        message_text=model.message_text,
        intent=model.intent,
        entities=model.entities or {},
        created_at=model.created_at,
    )
