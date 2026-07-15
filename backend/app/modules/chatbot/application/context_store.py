"""`ConversationContext` store — Redis, key `chat:ctx:{session_id}`, TTL 30 min idle
(docs/05-ai-chatbot-architecture.md §4).

Degrades gracefully per docs §7 ("if Redis is unavailable, fall back to stateless per-message intent
detection... rather than failing the request"): any Redis error is caught and treated as "no context"
on read, and silently dropped on write — the chat endpoint keeps working, it just loses slot
carry-over for that turn.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from redis.asyncio import Redis

from app.core.config import get_settings
from app.core.logging import get_logger
from app.modules.chatbot.domain.entities import ConversationContext, Intent

logger = get_logger(__name__)


class ConversationContextStore(Protocol):
    async def get(self, session_id: str) -> ConversationContext: ...

    async def save(self, context: ConversationContext) -> None: ...


def _key(session_id: str) -> str:
    return f"chat:ctx:{session_id}"


def _serialize_entities(entities: dict) -> dict:
    return {k: (str(v) if isinstance(v, Decimal) else v) for k, v in entities.items()}


def _deserialize_entities(entities: dict) -> dict:
    out = dict(entities)
    if "max_price" in out and out["max_price"] is not None:
        out["max_price"] = Decimal(str(out["max_price"]))
    return out


@dataclass(slots=True)
class RedisConversationContextStore:
    redis: Redis

    async def get(self, session_id: str) -> ConversationContext:
        try:
            raw = await self.redis.get(_key(session_id))
        except Exception:  # noqa: BLE001 - degrade gracefully, never fail the chat request on Redis outage
            logger.warning("chat_context_redis_unavailable_on_get", session_id=session_id)
            return ConversationContext(session_id=session_id)

        if not raw:
            return ConversationContext(session_id=session_id)

        data = json.loads(raw)
        return ConversationContext(
            session_id=session_id,
            last_intent=Intent(data["last_intent"]) if data.get("last_intent") else None,
            last_entities=_deserialize_entities(data.get("last_entities", {})),
            last_result_product_ids=data.get("last_result_product_ids", []),
            turn_count=data.get("turn_count", 0),
            unresolved_turns=data.get("unresolved_turns", 0),
        )

    async def save(self, context: ConversationContext) -> None:
        data = {
            "last_intent": context.last_intent.value if context.last_intent else None,
            "last_entities": _serialize_entities(context.last_entities),
            "last_result_product_ids": context.last_result_product_ids,
            "turn_count": context.turn_count,
            "unresolved_turns": context.unresolved_turns,
        }
        try:
            settings = get_settings()
            await self.redis.set(_key(context.session_id), json.dumps(data), ex=settings.CHAT_CONTEXT_TTL_SECONDS)
        except Exception:  # noqa: BLE001
            logger.warning("chat_context_redis_unavailable_on_save", session_id=context.session_id)
