from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.modules.chatbot.domain.entities import ChatMessage, ChatSender, ChatSession, ConversationContext


@dataclass
class FakeChatSessionRepository:
    sessions: dict[UUID, ChatSession] = field(default_factory=dict)

    async def create(self, customer_id: UUID | None) -> ChatSession:
        session = ChatSession(
            id=uuid4(), customer_id=customer_id, started_at=datetime.now(timezone.utc),
            ended_at=None, escalated_to_human=False, escalation_reason=None,
        )
        self.sessions[session.id] = session
        return session

    async def get_by_id(self, session_id: UUID) -> ChatSession | None:
        return self.sessions.get(session_id)

    async def set_escalated(self, session_id: UUID, reason: str) -> ChatSession:
        session = self.sessions[session_id]
        session.escalated_to_human = True
        session.escalation_reason = reason
        return session

    async def list_sessions(self, escalated, page, page_size):
        items = list(self.sessions.values())
        if escalated is not None:
            items = [s for s in items if s.escalated_to_human == escalated]
        return items, len(items)


@dataclass
class FakeChatMessageRepository:
    messages: list[ChatMessage] = field(default_factory=list)

    async def add(self, session_id: UUID, sender: str, message_text: str, intent, entities) -> ChatMessage:
        msg = ChatMessage(
            id=uuid4(), session_id=session_id, sender=ChatSender(sender), message_text=message_text,
            intent=intent, entities=entities or {}, created_at=datetime.now(timezone.utc),
        )
        self.messages.append(msg)
        return msg

    async def list_for_session(self, session_id: UUID) -> list[ChatMessage]:
        return [m for m in self.messages if m.session_id == session_id]


@dataclass
class FakeConversationContextStore:
    contexts: dict[str, ConversationContext] = field(default_factory=dict)

    async def get(self, session_id: str) -> ConversationContext:
        return self.contexts.get(session_id, ConversationContext(session_id=session_id))

    async def save(self, context: ConversationContext) -> None:
        self.contexts[context.session_id] = context
