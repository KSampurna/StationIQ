from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chatbot.domain.entities import ChatMessage, ChatSession
from app.modules.chatbot.infrastructure.mappers import message_to_domain, session_to_domain
from app.modules.chatbot.infrastructure.models import ChatMessageModel, ChatSessionModel


class ChatSessionRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, customer_id: UUID | None) -> ChatSession:
        model = ChatSessionModel(customer_id=customer_id)
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return session_to_domain(model)

    async def get_by_id(self, session_id: UUID) -> ChatSession | None:
        model = await self.session.get(ChatSessionModel, session_id)
        return session_to_domain(model) if model else None

    async def set_escalated(self, session_id: UUID, reason: str) -> ChatSession:
        model = await self.session.get(ChatSessionModel, session_id)
        if model is None:
            raise ValueError(f"Chat session {session_id} not found")
        model.escalated_to_human = True
        model.escalation_reason = reason
        await self.session.commit()
        await self.session.refresh(model)
        return session_to_domain(model)

    async def list_sessions(
        self, escalated: bool | None, page: int, page_size: int
    ) -> tuple[list[ChatSession], int]:
        stmt = select(ChatSessionModel)
        count_stmt = select(func.count(ChatSessionModel.id))
        if escalated is not None:
            stmt = stmt.where(ChatSessionModel.escalated_to_human.is_(escalated))
            count_stmt = count_stmt.where(ChatSessionModel.escalated_to_human.is_(escalated))
        total = (await self.session.execute(count_stmt)).scalar_one()
        stmt = stmt.order_by(ChatSessionModel.started_at.desc()).offset((page - 1) * page_size).limit(page_size)
        rows = (await self.session.execute(stmt)).scalars().all()
        return [session_to_domain(m) for m in rows], total


class ChatMessageRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self, session_id: UUID, sender: str, message_text: str, intent: str | None, entities: dict
    ) -> ChatMessage:
        model = ChatMessageModel(
            session_id=session_id, sender=sender, message_text=message_text, intent=intent, entities=entities or {}
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return message_to_domain(model)

    async def list_for_session(self, session_id: UUID) -> list[ChatMessage]:
        stmt = (
            select(ChatMessageModel)
            .where(ChatMessageModel.session_id == session_id)
            .order_by(ChatMessageModel.created_at.asc())
        )
        rows = (await self.session.execute(stmt)).scalars().all()
        return [message_to_domain(m) for m in rows]
