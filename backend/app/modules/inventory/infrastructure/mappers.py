from __future__ import annotations

from app.modules.inventory.domain.entities import StockLevel
from app.modules.inventory.infrastructure.models import InventoryModel


def stock_to_domain(model: InventoryModel, product_name: str | None = None, sku: str | None = None) -> StockLevel:
    return StockLevel(
        id=model.id,
        product_id=model.product_id,
        quantity_available=model.quantity_available,
        quantity_reserved=model.quantity_reserved,
        reorder_threshold=model.reorder_threshold,
        updated_at=model.updated_at,
        product_name=product_name,
        sku=sku,
    )
