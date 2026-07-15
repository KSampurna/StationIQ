"""Subscribes to the in-process domain event bus (`app.core.events`) and would write `audit_logs`
rows for security/business-relevant mutations (docs/09-security.md §7). No publishers exist yet in
this Phase-1 slice (all mutating endpoints are stubbed), so this consumer is registered but is
currently a no-op — wiring it up is additive once write endpoints go live.
"""
from __future__ import annotations

from app.core.events import DomainEvent, EventBus
from app.core.logging import get_logger

logger = get_logger(__name__)

AUDITED_EVENT_NAMES = (
    "ProductPriceChanged",
    "OrderStatusChanged",
    "UserRoleChanged",
    "StockAdjusted",
    "CustomerDeactivated",
    "SettingsUpdated",
)


async def _handle_audited_event(event: DomainEvent) -> None:
    # No-op stub: real implementation would open a DB session and INSERT into audit_logs.
    logger.debug("audit_event_received", event_name=event.name, payload=event.payload)


def register_audit_consumers(bus: EventBus) -> None:
    for name in AUDITED_EVENT_NAMES:
        bus.subscribe(name, _handle_audited_event)
