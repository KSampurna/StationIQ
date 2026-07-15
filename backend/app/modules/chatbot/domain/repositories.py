"""Repository ports for the chatbot module's own tables (`chat_sessions`, `chat_messages`).

Per docs/07-folder-structures.md §3: chatbot has no `infrastructure/models.py` for catalog/inventory/
order data — it only owns these two tables; product/stock/settings data comes through the other
modules' repository Protocols (see `application/knowledge_query.py`).
"""
from __future__ import annotations

from typing import Protocol
from uuid import UUID

from app.modules.chatbot.domain.entities import ChatMessage, ChatSession


class ChatSessionRepository(Protocol):
    async def create(self, customer_id: UUID | None) -> ChatSession: ...

    async def get_by_id(self, session_id: UUID) -> ChatSession | None: ...

    async def set_escalated(self, session_id: UUID, reason: str) -> ChatSession: ...

    async def list_sessions(
        self, escalated: bool | None, page: int, page_size: int
    ) -> tuple[list[ChatSession], int]: ...


class ChatMessageRepository(Protocol):
    async def add(
        self, session_id: UUID, sender: str, message_text: str, intent: str | None, entities: dict
    ) -> ChatMessage: ...

    async def list_for_session(self, session_id: UUID) -> list[ChatMessage]: ...
