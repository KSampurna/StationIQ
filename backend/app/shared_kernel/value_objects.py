"""Value objects shared across module boundaries WITHOUT creating coupling.

Per docs/07-folder-structures.md §3: only value objects with no identity of their own live here
(Money, Sku, Slug) — never entities, so modules can't accidentally couple through a "shared" domain
model.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True, slots=True)
class Money:
    amount: Decimal
    currency: str = "INR"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("Money amount cannot be negative")

    def quantized(self) -> Decimal:
        return self.amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def __add__(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount - other.amount, self.currency)


_SKU_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-]{2,63}$")


@dataclass(frozen=True, slots=True)
class Sku:
    value: str

    def __post_init__(self) -> None:
        if not _SKU_RE.match(self.value):
            raise ValueError(f"Invalid SKU format: {self.value!r}")


@dataclass(frozen=True, slots=True)
class Slug:
    value: str

    def __post_init__(self) -> None:
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", self.value):
            raise ValueError(f"Invalid slug format: {self.value!r}")

    @staticmethod
    def from_text(text: str) -> "Slug":
        slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
        return Slug(slug)
