"""Unit test: catalog `SearchProductsUseCase` applies filters, with fake repositories (no DB)."""
from __future__ import annotations

from decimal import Decimal

import pytest

from app.modules.catalog.application.use_cases.search_products import SearchProductsUseCase
from app.modules.catalog.domain.repositories import ProductSearchFilters
from tests.fakes.catalog_fakes import FakeProductRepository, default_catalog
from tests.fakes.inventory_fakes import FakeStockRepository


def _build_use_case():
    categories, brands, products = default_catalog()
    product_repo = FakeProductRepository(products=products)
    stock_repo = FakeStockRepository()
    for p in products:
        stock_repo.set_stock(p.id, available=25)
    return SearchProductsUseCase(product_repository=product_repo, stock_repository=stock_repo), products


@pytest.mark.asyncio
async def test_search_products_applies_price_filter():
    use_case, products = _build_use_case()
    result = await use_case.execute(ProductSearchFilters(max_price=Decimal("50"), page=1, page_size=20))
    assert all(item.price <= Decimal("50") for item in result.items)
    assert len(result.items) >= 1


@pytest.mark.asyncio
async def test_search_products_excludes_inactive():
    use_case, products = _build_use_case()
    result = await use_case.execute(ProductSearchFilters(page=1, page_size=20))
    names = [item.name for item in result.items]
    assert "Inactive Product" not in names


@pytest.mark.asyncio
async def test_search_products_pagination_envelope():
    use_case, products = _build_use_case()
    result = await use_case.execute(ProductSearchFilters(page=1, page_size=2))
    assert result.page == 1
    assert result.page_size == 2
    assert len(result.items) == 2
    assert result.total_pages == (result.total + 1) // 2


@pytest.mark.asyncio
async def test_search_products_computes_effective_price():
    use_case, products = _build_use_case()
    result = await use_case.execute(ProductSearchFilters(q="Camlin A4 Notebook", page=1, page_size=20))
    assert len(result.items) == 1
    item = result.items[0]
    # price 95.00, discount 10% -> 85.50
    assert item.effective_price == Decimal("85.50")
    assert item.availability_status == "in_stock"
