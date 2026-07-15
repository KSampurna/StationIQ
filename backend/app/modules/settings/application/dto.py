from __future__ import annotations

from typing import Any

from app.shared_kernel.camel_model import CamelModel


class StoreInfoOut(CamelModel):
    store_name: str
    store_timings: Any
    accepted_payment_methods: list[str]
    support_contact: Any


class StoreInfoUpdateRequest(CamelModel):
    store_name: str | None = None
    store_timings: Any | None = None
    accepted_payment_methods: list[str] | None = None
    support_contact: Any | None = None
