"""Catalog routes (docs/04-api-specification.md §2-3).

Fully working: all `GET` endpoints (list/search products, product detail, related products, list
categories, list brands) — real Postgres reads via SQLAlchemy async. Write endpoints (create/update/
delete product, images, reviews) are Manager/Admin/Customer-only and out of scope for this thin
slice; they're stubbed (501) but keep their real path/method/request shape.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.core.container import (
    BrandRepositoryDep,
    CategoryRepositoryDep,
    ProductRepositoryDep,
    StockRepositoryDep,
)
from app.core.stubs import not_implemented
from app.modules.catalog.application.dto import BrandOut, CategoryOut, ProductDetail, ProductSummary
from app.modules.catalog.application.use_cases.get_product_detail import GetProductDetailUseCase
from app.modules.catalog.application.use_cases.get_related_products import GetRelatedProductsUseCase
from app.modules.catalog.application.use_cases.list_brands import ListBrandsUseCase
from app.modules.catalog.application.use_cases.list_categories import ListCategoriesUseCase
from app.modules.catalog.application.use_cases.search_products import SearchProductsUseCase
from app.modules.catalog.domain.repositories import ProductSearchFilters
from app.shared_kernel.pagination import Page

products_router = APIRouter(prefix="/products", tags=["products"])
categories_router = APIRouter(prefix="/categories", tags=["categories"])
brands_router = APIRouter(prefix="/brands", tags=["brands"])

_SEE_ALSO = "docs/04-api-specification.md#2-products-products"


@products_router.get("", response_model=Page[ProductSummary])
async def list_products(
    product_repository: ProductRepositoryDep,
    stock_repository: StockRepositoryDep,
    q: str | None = None,
    category: str | None = None,
    brand: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool | None = None,
    sort: str | None = Query(default=None, pattern="^(price_asc|price_desc|newest|rating)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> Page[ProductSummary]:
    filters = ProductSearchFilters(
        q=q,
        category_slug=category,
        brand_slug=brand,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    use_case = SearchProductsUseCase(product_repository=product_repository, stock_repository=stock_repository)
    return await use_case.execute(filters)


@products_router.get("/{product_id}", response_model=ProductDetail)
async def get_product_detail(
    product_id: UUID, product_repository: ProductRepositoryDep, stock_repository: StockRepositoryDep
) -> ProductDetail:
    use_case = GetProductDetailUseCase(product_repository=product_repository, stock_repository=stock_repository)
    return await use_case.execute(product_id)


@products_router.get("/{product_id}/related", response_model=list[ProductSummary])
async def get_related_products(
    product_id: UUID, product_repository: ProductRepositoryDep, stock_repository: StockRepositoryDep
) -> list[ProductSummary]:
    use_case = GetRelatedProductsUseCase(product_repository=product_repository, stock_repository=stock_repository)
    return await use_case.execute(product_id)


@products_router.get("/{product_id}/reviews", status_code=501)
async def list_product_reviews(product_id: UUID):
    raise not_implemented("Product reviews are not implemented in this Phase 1 demo.", _SEE_ALSO)


@products_router.post("/{product_id}/reviews", status_code=501)
async def add_product_review(product_id: UUID):
    raise not_implemented("Adding product reviews is not implemented in this Phase 1 demo.", _SEE_ALSO)


@products_router.post("", status_code=501)
async def create_product():
    raise not_implemented("Product creation (Manager/Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@products_router.put("/{product_id}", status_code=501)
async def update_product(product_id: UUID):
    raise not_implemented("Product update (Manager/Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@products_router.delete("/{product_id}", status_code=501)
async def delete_product(product_id: UUID):
    raise not_implemented("Product soft-delete (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@products_router.post("/{product_id}/images", status_code=501)
async def upload_product_images(product_id: UUID):
    raise not_implemented("Product image upload (Manager/Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@products_router.delete("/{product_id}/images/{image_id}", status_code=501)
async def delete_product_image(product_id: UUID, image_id: UUID):
    raise not_implemented("Product image removal (Manager/Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@categories_router.get("", response_model=list[CategoryOut])
async def list_categories(category_repository: CategoryRepositoryDep) -> list[CategoryOut]:
    use_case = ListCategoriesUseCase(category_repository=category_repository)
    return await use_case.execute()


@categories_router.post("", status_code=501)
async def create_category():
    raise not_implemented("Category creation (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@categories_router.put("/{category_id}", status_code=501)
async def update_category(category_id: int):
    raise not_implemented("Category update (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@categories_router.delete("/{category_id}", status_code=501)
async def delete_category(category_id: int):
    raise not_implemented("Category deletion (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@brands_router.get("", response_model=list[BrandOut])
async def list_brands(brand_repository: BrandRepositoryDep) -> list[BrandOut]:
    use_case = ListBrandsUseCase(brand_repository=brand_repository)
    return await use_case.execute()


@brands_router.post("", status_code=501)
async def create_brand():
    raise not_implemented("Brand creation (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@brands_router.put("/{brand_id}", status_code=501)
async def update_brand(brand_id: int):
    raise not_implemented("Brand update (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)


@brands_router.delete("/{brand_id}", status_code=501)
async def delete_brand(brand_id: int):
    raise not_implemented("Brand deletion (Admin) is not implemented in this Phase 1 demo.", _SEE_ALSO)
