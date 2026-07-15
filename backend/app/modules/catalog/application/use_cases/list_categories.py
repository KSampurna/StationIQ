from __future__ import annotations

from dataclasses import dataclass

from app.modules.catalog.application.dto import CategoryOut
from app.modules.catalog.domain.repositories import CategoryRepository


@dataclass(slots=True)
class ListCategoriesUseCase:
    category_repository: CategoryRepository

    async def execute(self) -> list[CategoryOut]:
        categories = await self.category_repository.list_all()
        return [
            CategoryOut(
                id=c.id,
                name=c.name,
                slug=c.slug,
                parent_id=c.parent_category_id,
                description=c.description,
                image_url=c.image_url,
            )
            for c in categories
        ]
