"""`EscalationHandler` (docs/05-ai-chatbot-architecture.md §2, §5). Escalation is a first-class
outcome, not an error path: it always still returns a reply to the user, sets
`chat_sessions.escalated_to_human`, and the session then shows up in the admin support queue
(`GET /chat/sessions?escalated=true`).
"""
from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.core.config import get_settings
from app.modules.chatbot.domain.entities import ConversationContext, Intent, IntentResult
from app.modules.chatbot.domain.repositories import ChatSessionRepository

_DEFAULT_ESCALATION_MESSAGE = (
    "I'm not sure about that — I've flagged this conversation for our support team and they'll "
    "follow up shortly. Is there anything else I can help with in the meantime?"
)


@dataclass(slots=True)
class EscalationHandler:
    chat_session_repository: ChatSessionRepository

    def should_escalate(self, intent_result: IntentResult, context: ConversationContext) -> tuple[bool, str | None]:
        settings = get_settings()
        if intent_result.entities.get("explicit_escalation_request"):
            return True, "Customer explicitly requested human support"
        if intent_result.intent == Intent.UNKNOWN:
            return True, "Unrecognized query (UNKNOWN intent)"
        if intent_result.confidence < 0.5:
            return True, "Low-confidence intent classification"
        if context.unresolved_turns >= settings.CHAT_UNRESOLVED_TURN_ESCALATION_THRESHOLD:
            return True, "Multiple consecutive unresolved turns"
        return False, None

    async def handle_escalation(
        self, session_id: UUID, reason: str, custom_message: str | None = None
    ) -> str:
        await self.chat_session_repository.set_escalated(session_id, reason)
        return custom_message or _DEFAULT_ESCALATION_MESSAGE
