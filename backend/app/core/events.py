"""A simple in-process domain event bus (docs/02-architecture.md §6, docs/09-security.md §7).

Business-relevant mutations publish a `DomainEvent`; the `audit` module subscribes and writes
`audit_logs` rows. Kept deliberately simple (sync, in-process, no external broker) for Phase 1 —
swapping to a real message bus later only touches this file's implementation, not publishers.
"""
from __future__ import annotations

import asyncio
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable

EventHandler = Callable[["DomainEvent"], Awaitable[None] | None]


@dataclass(frozen=True)
class DomainEvent:
    name: str
    payload: dict[str, Any] = field(default_factory=dict)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class EventBus:
    """Pub/sub keyed by event name. Handlers may be sync or async."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        self._subscribers[event_name].append(handler)

    async def publish(self, event: DomainEvent) -> None:
        for handler in self._subscribers.get(event.name, []):
            result = handler(event)
            if asyncio.iscoroutine(result):
                await result


_event_bus = EventBus()


def get_event_bus() -> EventBus:
    return _event_bus
