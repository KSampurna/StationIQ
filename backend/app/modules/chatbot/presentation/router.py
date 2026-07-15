"""Chatbot routes (docs/04-api-specification.md §11). Fully working: `POST /chat/sessions`,
`POST /chat/sessions/{id}/messages`, `GET /chat/sessions/{id}/messages`,
`POST /chat/sessions/{id}/escalate`. `GET /chat/sessions` (staff support queue) is stubbed — not in
this Phase 1 slice's working scope.
"""
from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.core.container import (
    BrandRepositoryDep,
    CategoryRepositoryDep,
    ChatMessageRepositoryDep,
    ChatSessionRepositoryDep,
    ConversationContextStoreDep,
    ProductRepositoryDep,
    SettingsRepositoryDep,
    StockRepositoryDep,
)
from app.core.stubs import not_implemented
from app.modules.chatbot.application.dto import (
    EscalateRequest,
    EscalateResponse,
    MessageOut,
    SendMessageRequest,
    SendMessageResponse,
    StartSessionResponse,
)
from app.modules.chatbot.application.escalation_handler import EscalationHandler
from app.modules.chatbot.application.knowledge_query import KnowledgeQueryService
from app.modules.chatbot.application.use_cases.escalate_session import EscalateSessionUseCase
from app.modules.chatbot.application.use_cases.get_messages import GetMessagesUseCase
from app.modules.chatbot.application.use_cases.send_message import SendMessageUseCase
from app.modules.chatbot.application.use_cases.start_session import StartSessionUseCase
from app.modules.identity.presentation.deps import CurrentUser, get_current_user_optional, require_role
from app.shared_kernel.pagination import Page

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/sessions", response_model=StartSessionResponse)
async def start_session(
    chat_session_repository: ChatSessionRepositoryDep,
    current_user: Annotated[CurrentUser | None, Depends(get_current_user_optional)],
) -> StartSessionResponse:
    # `identity`/`customers` are stubbed, so we never have a real `customers.id` to attach even when
    # a JWT is present — chat_sessions.customer_id stays NULL (anonymous/guest), same as the docs'
    # "chat_sessions.customer_id is nullable to support anonymous/guest chatbot usage" note.
    use_case = StartSessionUseCase(chat_session_repository)
    session = await use_case.execute(customer_id=None)
    return StartSessionResponse(id=session.id, started_at=session.started_at)


@router.post("/sessions/{session_id}/messages", response_model=SendMessageResponse)
async def send_message(
    session_id: UUID,
    body: SendMessageRequest,
    chat_session_repository: ChatSessionRepositoryDep,
    chat_message_repository: ChatMessageRepositoryDep,
    context_store: ConversationContextStoreDep,
    category_repository: CategoryRepositoryDep,
    brand_repository: BrandRepositoryDep,
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    settings_repository: SettingsRepositoryDep,
) -> SendMessageResponse:
    knowledge_query_service = KnowledgeQueryService(
        product_repository=product_repository,
        stock_repository=stock_repository,
        category_repository=category_repository,
        settings_repository=settings_repository,
        brand_repository=brand_repository,
    )
    use_case = SendMessageUseCase(
        chat_session_repository=chat_session_repository,
        chat_message_repository=chat_message_repository,
        context_store=context_store,
        category_repository=category_repository,
        brand_repository=brand_repository,
        knowledge_query_service=knowledge_query_service,
    )
    return await use_case.execute(session_id, body.text)


@router.get("/sessions/{session_id}/messages", response_model=Page[MessageOut])
async def get_messages(
    session_id: UUID,
    chat_session_repository: ChatSessionRepositoryDep,
    chat_message_repository: ChatMessageRepositoryDep,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
) -> Page[MessageOut]:
    use_case = GetMessagesUseCase(chat_session_repository, chat_message_repository)
    messages = await use_case.execute(session_id)
    items = [
        MessageOut(
            id=m.id, sender=m.sender.value, message_text=m.message_text, intent=m.intent,
            entities=m.entities, created_at=m.created_at,
        )
        for m in messages
    ]
    start = (page - 1) * page_size
    page_items = items[start : start + page_size]
    return Page.create(items=page_items, page=page, page_size=page_size, total=len(items))


@router.post("/sessions/{session_id}/escalate", response_model=EscalateResponse)
async def escalate_session(
    session_id: UUID,
    body: EscalateRequest,
    chat_session_repository: ChatSessionRepositoryDep,
    chat_message_repository: ChatMessageRepositoryDep,
) -> EscalateResponse:
    escalation_handler = EscalationHandler(chat_session_repository)
    use_case = EscalateSessionUseCase(chat_session_repository, chat_message_repository, escalation_handler)
    reply = await use_case.execute(session_id, body.reason)
    return EscalateResponse(escalated=True, reply=reply)


@router.get("/sessions", status_code=501, dependencies=[Depends(require_role("employee", "manager", "administrator"))])
async def list_sessions(escalated: bool | None = None, page: int = 1, page_size: int = 20):
    raise not_implemented(
        "The staff support queue view is not implemented in this Phase 1 demo.",
        "docs/04-api-specification.md#11-chatbot-chat",
    )
