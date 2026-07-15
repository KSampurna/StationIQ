"""Pure domain entities for the inventory bounded context."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID


class AvailabilityStatus(str, Enum):
    IN_STOCK = "in_stock"
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"


@dataclass(slots=True)
class StockLevel:
    id: UUID
    product_id: UUID
    quantity_available: int
    quantity_reserved: int
    reorder_threshold: int
    updated_at: datetime
    product_name: str | None = None
    sku: str | None = None

    @property
    def availability_status(self) -> AvailabilityStatus:
        if self.quantity_available <= 0:
            return AvailabilityStatus.OUT_OF_STOCK
        if self.quantity_available <= self.reorder_threshold:
            return AvailabilityStatus.LOW_STOCK
        return AvailabilityStatus.IN_STOCK


class AdjustmentReason(str, Enum):
    RECOUNT = "recount"
    DAMAGE = "damage"
    RETURN_TO_STOCK = "return_to_stock"
    CORRECTION = "correction"
    OTHER = "other"


@dataclass(slots=True)
class StockAdjustment:
    id: UUID
    product_id: UUID
    adjusted_by: UUID | None
    quantity_delta: int
    reason: AdjustmentReason
    note: str | None
    created_at: datetime


@dataclass(slots=True)
class PurchaseEntry:
    id: UUID
    product_id: UUID
    supplier_name: str
    quantity: int
    unit_cost: Decimal
    received_by: UUID | None
    received_at: datetime
