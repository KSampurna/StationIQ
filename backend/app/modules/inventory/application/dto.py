from __future__ import annotations

from datetime import datetime
from uuid import UUID

from app.modules.inventory.domain.entities import AvailabilityStatus
from app.shared_kernel.camel_model import CamelModel


class StockOut(CamelModel):
    product_id: UUID
    sku: str | None
    product_name: str | None
    quantity_available: int
    quantity_reserved: int
    reorder_threshold: int
    availability_status: AvailabilityStatus
    updated_at: datetime
