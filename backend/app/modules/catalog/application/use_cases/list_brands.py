from __future__ import annotations

from dataclasses import dataclass

from app.modules.catalog.application.dto import BrandOut
from app.modules.catalog.domain.repositories import BrandRepository


@dataclass(slots=True)
class ListBrandsUseCase:
    brand_repository: BrandRepository

    async def execute(self) -> list[BrandOut]:
        brands = await self.brand_repository.list_all()
        return [BrandOut(id=b.id, name=b.name, slug=b.slug, logo_url=b.logo_url) for b in brands]
