"""API test fixtures: real FastAPI app, fake repositories swapped in via
`app.dependency_overrides` (docs/10-testing-strategy.md §4) — no real Postgres/Redis touched.
"""
from __future__ import annotations

import httpx
import pytest
import pytest_asyncio

from app.core.container import (
    get_brand_repository,
    get_cart_store,
    get_category_repository,
    get_chat_message_repository,
    get_chat_session_repository,
    get_conversation_context_store,
    get_coupon_repository,
    get_product_repository,
    get_settings_repository,
    get_stock_repository,
)
from app.main import app
from tests.fakes.catalog_fakes import FakeBrandRepository, FakeCategoryRepository, FakeProductRepository, default_catalog
from tests.fakes.chatbot_fakes import FakeChatMessageRepository, FakeChatSessionRepository, FakeConversationContextStore
from tests.fakes.inventory_fakes import FakeStockRepository
from tests.fakes.orders_fakes import FakeCartRepository, FakeCouponRepository
from tests.fakes.settings_fakes import FakeSettingsRepository


class Fakes:
    def __init__(self) -> None:
        categories, brands, products = default_catalog()
        self.product_repository = FakeProductRepository(products=products)
        self.category_repository = FakeCategoryRepository(categories=categories)
        self.brand_repository = FakeBrandRepository(brands=brands)
        self.stock_repository = FakeStockRepository()
        for p in products:
            self.stock_repository.set_stock(p.id, available=30)
        self.settings_repository = FakeSettingsRepository()
        self.coupon_repository = FakeCouponRepository()
        self.cart_store = FakeCartRepository()
        self.chat_session_repository = FakeChatSessionRepository()
        self.chat_message_repository = FakeChatMessageRepository()
        self.conversation_context_store = FakeConversationContextStore()
        self.categories = categories
        self.brands = brands
        self.products = products


@pytest.fixture()
def fakes() -> Fakes:
    return Fakes()


@pytest_asyncio.fixture()
async def client(fakes: Fakes):
    app.dependency_overrides[get_product_repository] = lambda: fakes.product_repository
    app.dependency_overrides[get_category_repository] = lambda: fakes.category_repository
    app.dependency_overrides[get_brand_repository] = lambda: fakes.brand_repository
    app.dependency_overrides[get_stock_repository] = lambda: fakes.stock_repository
    app.dependency_overrides[get_settings_repository] = lambda: fakes.settings_repository
    app.dependency_overrides[get_coupon_repository] = lambda: fakes.coupon_repository
    app.dependency_overrides[get_cart_store] = lambda: fakes.cart_store
    app.dependency_overrides[get_chat_session_repository] = lambda: fakes.chat_session_repository
    app.dependency_overrides[get_chat_message_repository] = lambda: fakes.chat_message_repository
    app.dependency_overrides[get_conversation_context_store] = lambda: fakes.conversation_context_store

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
