"""Unit tests for `SendMessageUseCase` — the chatbot pipeline orchestrator — wired entirely with
in-memory fakes (no Postgres/Redis). Covers: grounded PRODUCT_SEARCH reply, STORE_INFO/PAYMENT_INFO
from settings, escalation on UNKNOWN, and the ORDER_STATUS -> EscalationHandler special case
required by the task scope (orders module is stubbed).
"""
from __future__ import annotations

import pytest

from app.modules.chatbot.application.knowledge_query import KnowledgeQueryService
from app.modules.chatbot.application.use_cases.send_message import SendMessageUseCase
from tests.fakes.catalog_fakes import FakeBrandRepository, FakeCategoryRepository, FakeProductRepository, default_catalog
from tests.fakes.chatbot_fakes import FakeChatMessageRepository, FakeChatSessionRepository, FakeConversationContextStore
from tests.fakes.inventory_fakes import FakeStockRepository
from tests.fakes.settings_fakes import FakeSettingsRepository


async def _build_use_case():
    categories, brands, products = default_catalog()
    product_repo = FakeProductRepository(products=products)
    category_repo = FakeCategoryRepository(categories=categories)
    brand_repo = FakeBrandRepository(brands=brands)
    stock_repo = FakeStockRepository()
    for p in products:
        stock_repo.set_stock(p.id, available=30)
    settings_repo = FakeSettingsRepository()

    session_repo = FakeChatSessionRepository()
    message_repo = FakeChatMessageRepository()
    context_store = FakeConversationContextStore()
    session = await session_repo.create(customer_id=None)

    kq = KnowledgeQueryService(
        product_repository=product_repo, stock_repository=stock_repo,
        category_repository=category_repo, settings_repository=settings_repo,
        brand_repository=brand_repo,
    )
    use_case = SendMessageUseCase(
        chat_session_repository=session_repo,
        chat_message_repository=message_repo,
        context_store=context_store,
        category_repository=category_repo,
        brand_repository=brand_repo,
        knowledge_query_service=kq,
    )
    return use_case, session, message_repo, session_repo


@pytest.mark.asyncio
async def test_product_search_returns_grounded_products():
    use_case, session, message_repo, session_repo = await _build_use_case()
    response = await use_case.execute(session.id, "Do you have A4 notebooks?")
    assert response.intent == "PRODUCT_SEARCH"
    assert response.escalated is False
    assert len(response.products) >= 1
    assert all(p.availability_status == "in_stock" for p in response.products)


@pytest.mark.asyncio
async def test_store_info_intent_returns_timings():
    use_case, session, message_repo, session_repo = await _build_use_case()
    response = await use_case.execute(session.id, "What are your store timings?")
    assert response.intent == "STORE_INFO"
    assert "9:00 AM" in response.reply


@pytest.mark.asyncio
async def test_payment_info_intent_returns_methods():
    use_case, session, message_repo, session_repo = await _build_use_case()
    response = await use_case.execute(session.id, "What payment methods do you accept?")
    assert response.intent == "PAYMENT_INFO"
    assert "UPI" in response.reply


@pytest.mark.asyncio
async def test_unknown_intent_escalates_and_still_replies():
    use_case, session, message_repo, session_repo = await _build_use_case()
    response = await use_case.execute(session.id, "Do you sell laptops for gaming?")
    assert response.intent == "UNKNOWN"
    assert response.escalated is True
    assert response.reply  # never dead-ends silently
    stored_session = await session_repo.get_by_id(session.id)
    assert stored_session.escalated_to_human is True


@pytest.mark.asyncio
async def test_order_status_routes_through_escalation_gracefully():
    use_case, session, message_repo, session_repo = await _build_use_case()
    response = await use_case.execute(session.id, "Where is my order SIQ-2026-000123?")
    assert response.intent == "ORDER_STATUS"
    assert response.escalated is True
    assert "logged in" in response.reply
    stored_session = await session_repo.get_by_id(session.id)
    assert stored_session.escalated_to_human is True


@pytest.mark.asyncio
async def test_every_turn_is_persisted_to_chat_messages():
    use_case, session, message_repo, session_repo = await _build_use_case()
    await use_case.execute(session.id, "Hi")
    messages = await message_repo.list_for_session(session.id)
    assert len(messages) == 2  # customer turn + assistant turn
    assert messages[0].sender.value == "customer"
    assert messages[1].sender.value == "assistant"


@pytest.mark.asyncio
async def test_price_range_under_100_returns_matches():
    use_case, session, message_repo, session_repo = await _build_use_case()
    response = await use_case.execute(session.id, "Do you have products under ₹100?")
    assert response.intent == "PRODUCT_PRICE_RANGE"
    assert len(response.products) >= 1
    assert all(p.effective_price <= 100 for p in response.products)
