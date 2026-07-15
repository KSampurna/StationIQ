"""ORM <-> domain entity mapping for the catalog module."""
from __future__ import annotations

from app.modules.catalog.domain.entities import Brand, Category, Product, ProductImage
from app.modules.catalog.infrastructure.models import BrandModel, CategoryModel, ProductImageModel, ProductModel


def brand_to_domain(model: BrandModel) -> Brand:
    return Brand(id=model.id, name=model.name, slug=model.slug, logo_url=model.logo_url, created_at=model.created_at)


def category_to_domain(model: CategoryModel) -> Category:
    return Category(
        id=model.id,
        name=model.name,
        slug=model.slug,
        parent_category_id=model.parent_category_id,
        description=model.description,
        image_url=model.image_url,
        created_at=model.created_at,
    )


def product_image_to_domain(model: ProductImageModel) -> ProductImage:
    return ProductImage(
        id=model.id, url=model.url, alt_text=model.alt_text, sort_order=model.sort_order, is_primary=model.is_primary
    )


def product_to_domain(model: ProductModel) -> Product:
    return Product(
        id=model.id,
        sku=model.sku,
        barcode=model.barcode,
        name=model.name,
        slug=model.slug,
        description=model.description,
        specifications=model.specifications or {},
        category_id=model.category_id,
        brand_id=model.brand_id,
        price=model.price,
        discount_percent=model.discount_percent,
        tax_rate=model.tax_rate,
        rating_avg=model.rating_avg,
        review_count=model.review_count,
        is_active=model.is_active,
        is_best_seller=model.is_best_seller,
        is_new_arrival=model.is_new_arrival,
        created_at=model.created_at,
        updated_at=model.updated_at,
        category_name=model.category.name if model.category is not None else None,
        brand_name=model.brand.name if model.brand is not None else None,
        images=[product_image_to_domain(img) for img in model.images] if model.images else [],
    )
