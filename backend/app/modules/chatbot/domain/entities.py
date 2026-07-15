"""Pure domain entities for the chatbot bounded context (docs/05-ai-chatbot-architecture.md)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from app.modules.catalog.domain.entities import Product


class Intent(str, Enum):
    PRODUCT_SEARCH = "PRODUCT_SEARCH"
    PRODUCT_PRICE = "PRODUCT_PRICE"
    PRODUCT_PRICE_RANGE = "PRODUCT_PRICE_RANGE"
    STOCK_CHECK = "STOCK_CHECK"
    CATEGORY_BROWSE = "CATEGORY_BROWSE"
    ORDER_STATUS = "ORDER_STATUS"
    STORE_INFO = "STORE_INFO"
    PAYMENT_INFO = "PAYMENT_INFO"
    GREETING = "GREETING"
    SMALL_TALK = "SMALL_TALK"
    UNKNOWN = "UNKNOWN"


@dataclass(slots=True)
class IntentResult:
    intent: Intent
    entities: dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0


class ChatSender(str, Enum):
    CUSTOMER = "customer"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    HUMAN_AGENT = "human_agent"


@dataclass(slots=True)
class ChatSession:
    id: UUID
    customer_id: UUID | None
    started_at: datetime
    ended_at: datetime | None
    escalated_to_human: bool
    escalation_reason: str | None


@dataclass(slots=True)
class ChatMessage:
    id: UUID
    session_id: UUID
    sender: ChatSender
    message_text: str
    intent: str | None
    entities: dict[str, Any]
    created_at: datetime


@dataclass(slots=True)
class ConversationContext:
    """Short-term memory, Redis-backed, TTL 30 min idle (docs/05-ai-chatbot-architecture.md §4)."""

    session_id: str
    last_intent: Intent | None = None
    last_entities: dict[str, Any] = field(default_factory=dict)
    last_result_product_ids: list[str] = field(default_factory=list)
    turn_count: int = 0
    unresolved_turns: int = 0


@dataclass(slots=True)
class KnowledgeResult:
    """Structured result of `KnowledgeQueryService` — the grounded data `ResponseGenerator` renders
    into a reply. Only fields relevant to the resolved intent are populated.
    """

    products: list[Product] = field(default_factory=list)
    categories: list[str] = field(default_factory=list)
    stock_available_quantity: int | None = None
    store_timings: Any = None
    accepted_payment_methods: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)
