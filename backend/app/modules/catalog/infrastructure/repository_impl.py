"""SQLAlchemy implementations of the catalog domain repository Protocols."""
from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.modules.catalog.domain.entities import Brand, Category, Product
from app.modules.catalog.domain.repositories import ProductSearchFilters
from app.modules.catalog.infrastructure.mappers import brand_to_domain, category_to_domain, product_to_domain
from app.modules.catalog.infrastructure.models import BrandModel, CategoryModel, ProductModel

_EAGER_LOAD = (joinedload(ProductModel.category), joinedload(ProductModel.brand), selectinload(ProductModel.images))

_SORT_MAP = {
    "price_asc": ProductModel.price.asc(),
    "price_desc": ProductModel.price.desc(),
    "newest": ProductModel.created_at.desc(),
    "rating": ProductModel.rating_avg.desc(),
}


class ProductRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def search(self, filters: ProductSearchFilters) -> tuple[list[Product], int]:
        conditions = [ProductModel.is_active.is_(True)]

        if filters.category_slug:
            category_id_subq = select(CategoryModel.id).where(CategoryModel.slug == filters.category_slug).scalar_subquery()
            conditions.append(ProductModel.category_id == category_id_subq)
        if filters.brand_slug:
            brand_id_subq = select(BrandModel.id).where(BrandModel.slug == filters.brand_slug).scalar_subquery()
            conditions.append(ProductModel.brand_id == brand_id_subq)
        if filters.min_price is not None:
            conditions.append(ProductModel.price >= filters.min_price)
        if filters.max_price is not None:
            conditions.append(ProductModel.price <= filters.max_price)
        if filters.q:
            like = f"%{filters.q}%"
            conditions.append(or_(ProductModel.name.ilike(like), ProductModel.description.ilike(like)))

        count_stmt = select(func.count(ProductModel.id)).where(*conditions)
        total = (await self.session.execute(count_stmt)).scalar_one()

        stmt = (
            select(ProductModel)
            .where(*conditions)
            .options(*_EAGER_LOAD)
            .order_by(_SORT_MAP.get(filters.sort or "", ProductModel.name.asc()))
            .offset((filters.page - 1) * filters.page_size)
            .limit(filters.page_size)
        )
        rows = (await self.session.execute(stmt)).unique().scalars().all()
        return [product_to_domain(m) for m in rows], total

    async def get_by_id(self, product_id: UUID) -> Product | None:
        stmt = select(ProductModel).where(ProductModel.id == product_id).options(*_EAGER_LOAD)
        model = (await self.session.execute(stmt)).unique().scalar_one_or_none()
        return product_to_domain(model) if model else None

    async def get_by_slug(self, slug: str) -> Product | None:
        stmt = select(ProductModel).where(ProductModel.slug == slug).options(*_EAGER_LOAD)
        model = (await self.session.execute(stmt)).unique().scalar_one_or_none()
        return product_to_domain(model) if model else None

    async def get_by_ids(self, product_ids: list[UUID]) -> list[Product]:
        if not product_ids:
            return []
        stmt = select(ProductModel).where(ProductModel.id.in_(product_ids)).options(*_EAGER_LOAD)
        rows = (await self.session.execute(stmt)).unique().scalars().all()
        return [product_to_domain(m) for m in rows]

    async def list_related(self, product: Product, limit: int = 8) -> list[Product]:
        stmt = (
            select(ProductModel)
            .where(
                ProductModel.is_active.is_(True),
                ProductModel.id != product.id,
                or_(ProductModel.category_id == product.category_id, ProductModel.brand_id == product.brand_id),
            )
            .options(*_EAGER_LOAD)
            .order_by(ProductModel.rating_avg.desc())
            .limit(limit)
        )
        rows = (await self.session.execute(stmt)).unique().scalars().all()
        return [product_to_domain(m) for m in rows]

    async def search_by_keyword(self, keyword: str, limit: int = 10) -> list[Product]:
        """Fuzzy/trigram ILIKE match on products.name (uses the GIN trigram index from schema.sql)."""
        like = f"%{keyword}%"
        stmt = (
            select(ProductModel)
            .where(ProductModel.is_active.is_(True), ProductModel.name.ilike(like))
            .options(*_EAGER_LOAD)
            .order_by(ProductModel.name.asc())
            .limit(limit)
        )
        rows = (await self.session.execute(stmt)).unique().scalars().all()
        return [product_to_domain(m) for m in rows]


class CategoryRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[Category]:
        stmt = select(CategoryModel).order_by(CategoryModel.name.asc())
        rows = (await self.session.execute(stmt)).scalars().all()
        return [category_to_domain(m) for m in rows]

    async def get_by_slug(self, slug: str) -> Category | None:
        stmt = select(CategoryModel).where(CategoryModel.slug == slug)
        model = (await self.session.execute(stmt)).scalar_one_or_none()
        return category_to_domain(model) if model else None

    async def get_by_id(self, category_id: int) -> Category | None:
        stmt = select(CategoryModel).where(CategoryModel.id == category_id)
        model = (await self.session.execute(stmt)).scalar_one_or_none()
        return category_to_domain(model) if model else None


class BrandRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_all(self) -> list[Brand]:
        stmt = select(BrandModel).order_by(BrandModel.name.asc())
        rows = (await self.session.execute(stmt)).scalars().all()
        return [brand_to_domain(m) for m in rows]

    async def get_by_slug(self, slug: str) -> Brand | None:
        stmt = select(BrandModel).where(BrandModel.slug == slug)
        model = (await self.session.execute(stmt)).scalar_one_or_none()
        return brand_to_domain(model) if model else None

    async def get_by_id(self, brand_id: int) -> Brand | None:
        stmt = select(BrandModel).where(BrandModel.id == brand_id)
        model = (await self.session.execute(stmt)).scalar_one_or_none()
        return brand_to_domain(model) if model else None
