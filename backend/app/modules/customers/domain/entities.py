"""Pure domain entities for customers. Module is stubbed in this Phase-1 slice, but `Customer` is
referenced by type from `orders`/`chatbot` (docs task scope allows this without the module being
functional).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID


@dataclass(slots=True)
class Customer:
    id: UUID
    user_id: UUID
    first_name: str
    last_name: str
    phone: str | None
    date_of_birth: date | None
    is_deactivated: bool
    created_at: datetime
    updated_at: datetime


@dataclass(slots=True)
class Address:
    id: UUID
    customer_id: UUID
    label: str | None
    line1: str
    line2: str | None
    city: str
    state: str
    postal_code: str
    country: str
    is_default_shipping: bool
    is_default_billing: bool
