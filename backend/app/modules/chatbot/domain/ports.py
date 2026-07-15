"""Chatbot pipeline ports (docs/05-ai-chatbot-architecture.md §6).

Phase 1 (implemented): `IntentEngine`, `ResponseGenerator` — rule-based / templated.
Phase 2 (NOT implemented, defined here only as unused Protocols so the extension point exists):
`AIProvider`, `VectorRetriever`. Nothing in this codebase constructs them; they document the seam
a future LLM/RAG provider would plug into without changing `KnowledgeQueryService`, the repository
layer, or the `POST /chat/sessions/{id}/messages` API contract.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Protocol
from uuid import UUID

if TYPE_CHECKING:
    from app.modules.chatbot.domain.entities import ConversationContext, IntentResult, KnowledgeResult


class IntentEngine(Protocol):
    def detect_intent(self, text: str, context: "ConversationContext") -> "IntentResult": ...


class ResponseGenerator(Protocol):
    def generate(
        self, intent_result: "IntentResult", data: "KnowledgeResult", context: "ConversationContext"
    ) -> str: ...


# --------------------------------------------------------------------------------------------
# Phase 2 extension points — unused in Phase 1, kept here per docs/05-ai-chatbot-architecture.md §6
# --------------------------------------------------------------------------------------------
class AIProvider(Protocol):
    """Wraps an LLM (OpenAI / Claude / Gemini / Llama) for intent + generation. Phase 2."""

    def classify(self, text: str, context: "ConversationContext") -> "IntentResult": ...

    def generate_grounded_reply(
        self, text: str, retrieved: "KnowledgeResult", context: "ConversationContext"
    ) -> str: ...


class VectorRetriever(Protocol):
    """RAG: semantic search over product catalog embeddings. Phase 2."""

    def similar_products(self, query_embedding: list[float], k: int) -> list[UUID]: ...
