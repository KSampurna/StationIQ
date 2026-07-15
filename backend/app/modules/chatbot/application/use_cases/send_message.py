"""`SendMessageUseCase` — the chatbot pipeline orchestrator
(docs/05-ai-chatbot-architecture.md §1 diagram): pre-process -> IntentEngine -> KnowledgeQueryService
-> ResponseGenerator, with EscalationHandler as the fallback path. Every turn is persisted to
`chat_messages` regardless of outcome.

`ORDER_STATUS` is special-cased: the `orders` module is stubbed in this Phase 1 slice, so instead of
querying (nonexistent) order data, this intent is detected correctly and then routed through
`EscalationHandler` with a message explaining that order tracking needs a logged-in session and
isn't available in this demo yet — a graceful, tested outcome rather than a crash (per task scope).
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any
from uuid import UUID

from app.core.exceptions import NotFoundError
from app.modules.catalog.domain.repositories import BrandRepository, CategoryRepository
from app.modules.chatbot.application.dto import ChatProductOut, SendMessageResponse
from app.modules.chatbot.application.escalation_handler import EscalationHandler
from app.modules.chatbot.application.intent_engine import RuleBasedIntentEngine
from app.modules.chatbot.application.knowledge_query import KnowledgeQueryService
from app.modules.chatbot.application.response_templates import TemplatedResponseGenerator
from app.modules.chatbot.domain.entities import ConversationContext, Intent, IntentResult, KnowledgeResult
from app.modules.chatbot.domain.ports import IntentEngine, ResponseGenerator
from app.modules.chatbot.domain.repositories import ChatMessageRepository, ChatSessionRepository
from app.modules.inventory.domain.entities import AvailabilityStatus

ORDER_STATUS_ESCALATION_MESSAGE = (
    "Order tracking needs you to be logged in, and account login isn't available in this demo yet. "
    "I've flagged this conversation for our support team who can help — thanks for your patience!"
)

_SUGGESTED_ACTIONS: dict[Intent, list[str]] = {
    Intent.PRODUCT_SEARCH: ["View all products", "Filter by brand"],
    Intent.PRODUCT_PRICE: ["View product details", "See similar products"],
    Intent.PRODUCT_PRICE_RANGE: ["View all products", "Adjust price range"],
    Intent.STOCK_CHECK: ["View product details", "Browse similar products"],
    Intent.CATEGORY_BROWSE: ["Browse all categories"],
    Intent.STORE_INFO: ["View store location"],
    Intent.PAYMENT_INFO: ["Proceed to checkout"],
    Intent.GREETING: ["Search products", "View categories"],
    Intent.SMALL_TALK: [],
}


def _json_safe(entities: dict[str, Any]) -> dict[str, Any]:
    return {k: (float(v) if isinstance(v, Decimal) else v) for k, v in entities.items()}


def _to_chat_products(data: KnowledgeResult) -> list[ChatProductOut]:
    stock_map = data.extra.get("stock", {})
    out = []
    for p in data.products:
        stock = stock_map.get(p.id)
        status = stock.availability_status if stock else AvailabilityStatus.OUT_OF_STOCK
        out.append(ChatProductOut(id=p.id, name=p.name, effective_price=p.effective_price, availability_status=status))
    return out


@dataclass(slots=True)
class SendMessageUseCase:
    chat_session_repository: ChatSessionRepository
    chat_message_repository: ChatMessageRepository
    context_store: Any  # ConversationContextStore Protocol
    category_repository: CategoryRepository
    brand_repository: BrandRepository
    knowledge_query_service: KnowledgeQueryService
    response_generator: ResponseGenerator = None  # type: ignore[assignment]
    escalation_handler: EscalationHandler = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.response_generator is None:
            self.response_generator = TemplatedResponseGenerator()
        if self.escalation_handler is None:
            self.escalation_handler = EscalationHandler(self.chat_session_repository)

    async def _resolve_knowledge(self, intent_result: IntentResult) -> KnowledgeResult:
        kq = self.knowledge_query_service
        intent = intent_result.intent
        entities = intent_result.entities
        if intent == Intent.PRODUCT_SEARCH:
            return await kq.search_products(entities)
        if intent == Intent.PRODUCT_PRICE:
            return await kq.price_lookup(entities)
        if intent == Intent.PRODUCT_PRICE_RANGE:
            return await kq.search_products(entities)
        if intent == Intent.STOCK_CHECK:
            return await kq.stock_check(entities)
        if intent == Intent.CATEGORY_BROWSE:
            return await kq.category_browse(entities)
        if intent == Intent.STORE_INFO:
            return await kq.store_info()
        if intent == Intent.PAYMENT_INFO:
            return await kq.payment_info()
        return KnowledgeResult()

    async def execute(self, session_id: UUID, text: str) -> SendMessageResponse:
        session = await self.chat_session_repository.get_by_id(session_id)
        if session is None:
            raise NotFoundError("Chat session not found", code="CHAT_SESSION_NOT_FOUND")

        context = await self.context_store.get(str(session_id))

        categories = [c.name for c in await self.category_repository.list_all()]
        brands = [b.name for b in await self.brand_repository.list_all()]
        intent_engine: IntentEngine = RuleBasedIntentEngine(categories=categories, brands=brands)

        intent_result = intent_engine.detect_intent(text, context)

        await self.chat_message_repository.add(
            session_id,
            sender="customer",
            message_text=text,
            intent=intent_result.intent.value,
            entities=_json_safe(intent_result.entities),
        )

        knowledge_result = KnowledgeResult()
        if intent_result.intent == Intent.ORDER_STATUS:
            reply = await self.escalation_handler.handle_escalation(
                session_id,
                "Order tracking requested — requires an authenticated session, not available in "
                "this Phase 1 demo",
                custom_message=ORDER_STATUS_ESCALATION_MESSAGE,
            )
            escalated = True
        else:
            should_escalate, reason = self.escalation_handler.should_escalate(intent_result, context)
            if should_escalate:
                reply = await self.escalation_handler.handle_escalation(session_id, reason or "Unresolved query")
                escalated = True
            else:
                knowledge_result = await self._resolve_knowledge(intent_result)
                reply = self.response_generator.generate(intent_result, knowledge_result, context)
                escalated = False

        await self.chat_message_repository.add(
            session_id, sender="assistant", message_text=reply, intent=intent_result.intent.value, entities={}
        )

        new_context = ConversationContext(
            session_id=str(session_id),
            last_intent=intent_result.intent,
            last_entities=intent_result.entities,
            last_result_product_ids=[str(p.id) for p in knowledge_result.products],
            turn_count=context.turn_count + 1,
            unresolved_turns=(context.unresolved_turns + 1) if escalated else 0,
        )
        await self.context_store.save(new_context)

        return SendMessageResponse(
            reply=reply,
            intent=intent_result.intent.value,
            products=_to_chat_products(knowledge_result),
            suggested_actions=[] if escalated else _SUGGESTED_ACTIONS.get(intent_result.intent, []),
            escalated=escalated,
        )
