"""Request/response schemas for the chatbot module (docs/04-api-specification.md §11)."""
from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.modules.inventory.domain.entities import AvailabilityStatus
from app.shared_kernel.camel_model import CamelModel, DecimalAsNumber


class StartSessionResponse(CamelModel):
    id: UUID
    started_at: datetime


class SendMessageRequest(CamelModel):
    text: str = Field(min_length=1, max_length=2000)


class ChatProductOut(CamelModel):
    id: UUID
    name: str
    effective_price: DecimalAsNumber
    availability_status: AvailabilityStatus


class SendMessageResponse(CamelModel):
    reply: str
    intent: str
    products: list[ChatProductOut] = Field(default_factory=list)
    suggested_actions: list[str] = Field(default_factory=list)
    escalated: bool = False


class MessageOut(CamelModel):
    id: UUID
    sender: str
    message_text: str
    intent: str | None
    entities: dict[str, Any]
    created_at: datetime


class EscalateRequest(CamelModel):
    reason: str | None = None


class EscalateResponse(CamelModel):
    escalated: bool
    reply: str
