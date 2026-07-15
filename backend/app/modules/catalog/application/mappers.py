"""Domain entity -> API DTO mapping helpers for the catalog module.

Kept in `application/` (not `infrastructure/mappers.py`, which is ORM<->domain) because these
combine a `catalog.Product` domain entity with an `inventory.StockLevel` domain entity (fetched via
the inventory repository interface) to build the read-model DTOs the API returns.
"""
from __future__ import annotations

from app.modules.catalog.application.dto import ProductDetail, ProductImageOut, ProductSummary
from app.modules.catalog.domain.entities import Product
from app.modules.inventory.domain.entities import AvailabilityStatus, StockLevel

_ZERO_STOCK = None  # sentinel handled inline below


def _availability(stock: StockLevel | None) -> tuple[int, AvailabilityStatus]:
    if stock is None:
        return 0, AvailabilityStatus.OUT_OF_STOCK
    return stock.quantity_available, stock.availability_status


def to_product_summary(product: Product, stock: StockLevel | None) -> ProductSummary:
    available_quantity, availability_status = _availability(stock)
    primary_image = next((img.url for img in product.images if img.is_primary), None)
    if primary_image is None and product.images:
        primary_image = product.images[0].url
    return ProductSummary(
        id=product.id,
        sku=product.sku,
        name=product.name,
        brand=product.brand_name,
        category=product.category_name,
        price=product.price,
        discount_percent=product.discount_percent,
        effective_price=product.effective_price,
        rating=product.rating_avg,
        review_count=product.review_count,
        available_quantity=available_quantity,
        availability_status=availability_status,
        primary_image_url=primary_image,
    )


def to_product_detail(product: Product, stock: StockLevel | None) -> ProductDetail:
    available_quantity, availability_status = _availability(stock)
    return ProductDetail(
        id=product.id,
        sku=product.sku,
        barcode=product.barcode,
        name=product.name,
        slug=product.slug,
        description=product.description,
        specifications=product.specifications,
        category=product.category_name,
        category_id=product.category_id,
        brand=product.brand_name,
        brand_id=product.brand_id,
        price=product.price,
        discount_percent=product.discount_percent,
        effective_price=product.effective_price,
        tax_rate=product.tax_rate,
        rating=product.rating_avg,
        review_count=product.review_count,
        is_active=product.is_active,
        is_best_seller=product.is_best_seller,
        is_new_arrival=product.is_new_arrival,
        available_quantity=available_quantity,
        availability_status=availability_status,
        images=[
            ProductImageOut(
                id=img.id, url=img.url, alt_text=img.alt_text, sort_order=img.sort_order, is_primary=img.is_primary
            )
            for img in product.images
        ],
    )
