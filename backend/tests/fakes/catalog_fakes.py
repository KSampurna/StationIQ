"""In-memory fakes implementing `app.modules.catalog.domain.repositories` Protocols.

Used by unit tests (use cases) and API tests (`app.dependency_overrides`) so nothing here touches a
real Postgres/Redis — this sandbox has neither (docs/10-testing-strategy.md §2/§4).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID, uuid4

from app.modules.catalog.domain.entities import Brand, Category, Product, ProductImage
from app.modules.catalog.domain.repositories import ProductSearchFilters


def make_product(
    name: str,
    *,
    sku: str,
    category_id: int,
    category_name: str,
    brand_id: int | None = None,
    brand_name: str | None = None,
    price: str = "100.00",
    discount_percent: str = "0",
    is_active: bool = True,
    specifications: dict | None = None,
) -> Product:
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc)
    return Product(
        id=uuid4(),
        sku=sku,
        barcode=None,
        name=name,
        slug=name.lower().replace(" ", "-"),
        description=f"{name} description",
        specifications=specifications or {},
        category_id=category_id,
        brand_id=brand_id,
        price=Decimal(price),
        discount_percent=Decimal(discount_percent),
        tax_rate=Decimal("5"),
        rating_avg=Decimal("4.0"),
        review_count=10,
        is_active=is_active,
        is_best_seller=False,
        is_new_arrival=False,
        created_at=now,
        updated_at=now,
        category_name=category_name,
        brand_name=brand_name,
        images=[ProductImage(id=uuid4(), url=f"https://cdn.example/{sku}.jpg", alt_text=name, sort_order=0, is_primary=True)],
    )


def default_catalog() -> tuple[list[Category], list[Brand], list[Product]]:
    categories = [
        Category(id=1, name="Notebooks", slug="notebooks"),
        Category(id=2, name="Pens & Pencils", slug="pens-pencils"),
        Category(id=3, name="Geometry Boxes", slug="geometry-boxes"),
    ]
    brands = [
        Brand(id=1, name="Camlin", slug="camlin"),
        Brand(id=2, name="Classmate", slug="classmate"),
    ]
    products = [
        make_product(
            "Camlin A4 Notebook 200pg", sku="CAM-NB-A4-200", category_id=1, category_name="Notebooks",
            brand_id=1, brand_name="Camlin", price="95.00", discount_percent="10",
            specifications={"size": "A4", "pages": 200},
        ),
        make_product(
            "Classmate A4 Notebook 172pg", sku="CLM-NB-A4-172", category_id=1, category_name="Notebooks",
            brand_id=2, brand_name="Classmate", price="60.00", specifications={"size": "A4", "pages": 172},
        ),
        make_product(
            "Camlin HB Pencil (Pack of 10)", sku="CAM-PN-HB-10", category_id=2, category_name="Pens & Pencils",
            brand_id=1, brand_name="Camlin", price="40.00",
        ),
        make_product(
            "Camlin Sketch Pen Set 12 Shades", sku="CAM-SK-12", category_id=2, category_name="Pens & Pencils",
            brand_id=1, brand_name="Camlin", price="85.00",
        ),
        make_product(
            "Camlin Geometry Box Set", sku="CAM-GEO-STD", category_id=3, category_name="Geometry Boxes",
            brand_id=1, brand_name="Camlin", price="120.00",
        ),
        make_product(
            "Inactive Product", sku="OLD-001", category_id=1, category_name="Notebooks",
            brand_id=1, brand_name="Camlin", price="10.00", is_active=False,
        ),
    ]
    return categories, brands, products


@dataclass
class FakeProductRepository:
    products: list[Product] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.products:
            _, _, self.products = default_catalog()

    async def search(self, filters: ProductSearchFilters) -> tuple[list[Product], int]:
        results = [p for p in self.products if p.is_active]
        if filters.q:
            q = filters.q.lower()
            results = [p for p in results if q in p.name.lower() or (p.description and q in p.description.lower())]
        if filters.category_slug:
            results = [p for p in results if _slugify(p.category_name) == filters.category_slug]
        if filters.brand_slug:
            results = [p for p in results if p.brand_name and _slugify(p.brand_name) == filters.brand_slug]
        if filters.min_price is not None:
            results = [p for p in results if p.price >= filters.min_price]
        if filters.max_price is not None:
            results = [p for p in results if p.price <= filters.max_price]

        if filters.sort == "price_asc":
            results.sort(key=lambda p: p.price)
        elif filters.sort == "price_desc":
            results.sort(key=lambda p: p.price, reverse=True)
        elif filters.sort == "rating":
            results.sort(key=lambda p: p.rating_avg, reverse=True)

        total = len(results)
        start = (filters.page - 1) * filters.page_size
        return results[start : start + filters.page_size], total

    async def get_by_id(self, product_id: UUID) -> Product | None:
        return next((p for p in self.products if p.id == product_id), None)

    async def get_by_slug(self, slug: str) -> Product | None:
        return next((p for p in self.products if p.slug == slug), None)

    async def get_by_ids(self, product_ids: list[UUID]) -> list[Product]:
        return [p for p in self.products if p.id in product_ids]

    async def list_related(self, product: Product, limit: int = 8) -> list[Product]:
        return [
            p for p in self.products
            if p.id != product.id and p.is_active and p.category_id == product.category_id
        ][:limit]

    async def search_by_keyword(self, keyword: str, limit: int = 10) -> list[Product]:
        kw = keyword.lower()
        return [p for p in self.products if p.is_active and kw in p.name.lower()][:limit]


def _slugify(text: str | None) -> str:
    if not text:
        return ""
    import re

    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


@dataclass
class FakeCategoryRepository:
    categories: list[Category] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.categories:
            self.categories, _, _ = default_catalog()

    async def list_all(self) -> list[Category]:
        return list(self.categories)

    async def get_by_slug(self, slug: str) -> Category | None:
        return next((c for c in self.categories if c.slug == slug), None)

    async def get_by_id(self, category_id: int) -> Category | None:
        return next((c for c in self.categories if c.id == category_id), None)


@dataclass
class FakeBrandRepository:
    brands: list[Brand] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.brands:
            _, self.brands, _ = default_catalog()

    async def list_all(self) -> list[Brand]:
        return list(self.brands)

    async def get_by_slug(self, slug: str) -> Brand | None:
        return next((b for b in self.brands if b.slug == slug), None)

    async def get_by_id(self, brand_id: int) -> Brand | None:
        return next((b for b in self.brands if b.id == brand_id), None)
