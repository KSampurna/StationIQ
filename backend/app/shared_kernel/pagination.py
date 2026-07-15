"""Shared pagination envelope: {items, page, page_size, total, total_pages} (docs/04-api-specification.md)."""
from __future__ import annotations

import math
from typing import Generic, Sequence, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    model_config = ConfigDict(populate_by_name=True)

    items: Sequence[T]
    page: int
    page_size: int
    total: int
    total_pages: int

    @classmethod
    def create(cls, items: Sequence[T], page: int, page_size: int, total: int) -> "Page[T]":
        total_pages = math.ceil(total / page_size) if page_size > 0 else 0
        return cls(items=items, page=page, page_size=page_size, total=total, total_pages=max(total_pages, 0))


class PageParams(BaseModel):
    page: int = 1
    page_size: int = 20

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size
