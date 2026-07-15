"""Unit tests for `RuleBasedIntentEngine` — entity extraction (price-range regex, category/brand
matching), per docs/10-testing-strategy.md §2 examples. No DB/Redis involved.
"""
from __future__ import annotations

from decimal import Decimal

from app.modules.chatbot.application.intent_engine import RuleBasedIntentEngine
from app.modules.chatbot.domain.entities import ConversationContext, Intent

CATEGORIES = ["Notebooks", "Pens & Pencils", "Geometry Boxes", "Art Supplies", "Files & Folders", "Office Supplies"]
BRANDS = ["Camlin", "Classmate", "Natraj", "Faber-Castell", "Apsara"]


def _engine() -> RuleBasedIntentEngine:
    return RuleBasedIntentEngine(categories=CATEGORIES, brands=BRANDS)


def _ctx() -> ConversationContext:
    return ConversationContext(session_id="s1")


def test_extracts_price_range_from_under_100():
    result = _engine().detect_intent("Do you have products under ₹100?", _ctx())
    assert result.intent == Intent.PRODUCT_PRICE_RANGE
    assert result.entities["max_price"] == Decimal("100")


def test_extracts_price_range_below_keyword():
    result = _engine().detect_intent("Show notebooks below 150 rupees", _ctx())
    assert result.intent == Intent.PRODUCT_PRICE_RANGE
    assert result.entities["max_price"] == Decimal("150")
    assert result.entities.get("category") == "Notebooks"


def test_product_search_matches_category():
    result = _engine().detect_intent("Do you have A4 notebooks?", _ctx())
    assert result.intent == Intent.PRODUCT_SEARCH
    assert result.entities["category"] == "Notebooks"


def test_product_price_matches_brand():
    result = _engine().detect_intent("How much is a Camlin pencil?", _ctx())
    assert result.intent == Intent.PRODUCT_PRICE
    assert result.entities["brand"] == "Camlin"


def test_category_browse_show_all():
    result = _engine().detect_intent("Show all geometry boxes.", _ctx())
    assert result.intent == Intent.CATEGORY_BROWSE
    assert result.entities.get("category") == "Geometry Boxes"


def test_category_browse_list_categories():
    result = _engine().detect_intent("What categories do you sell?", _ctx())
    assert result.intent == Intent.CATEGORY_BROWSE
    assert "category" not in result.entities


def test_store_info_intent():
    result = _engine().detect_intent("What are your store timings?", _ctx())
    assert result.intent == Intent.STORE_INFO


def test_payment_info_intent():
    result = _engine().detect_intent("What payment methods do you accept?", _ctx())
    assert result.intent == Intent.PAYMENT_INFO


def test_stock_check_intent():
    result = _engine().detect_intent("Is the geometry box in stock?", _ctx())
    assert result.intent == Intent.STOCK_CHECK
    assert result.entities.get("category") == "Geometry Boxes"


def test_order_status_intent_with_order_number():
    result = _engine().detect_intent("Where is my order SIQ-2026-000123?", _ctx())
    assert result.intent == Intent.ORDER_STATUS
    assert result.entities["order_number"] == "SIQ-2026-000123"


def test_greeting_intent():
    result = _engine().detect_intent("Hi there", _ctx())
    assert result.intent == Intent.GREETING


def test_unknown_intent_for_out_of_taxonomy_query():
    result = _engine().detect_intent("Do you sell laptops for gaming", _ctx())
    assert result.intent == Intent.UNKNOWN


def test_explicit_escalation_request():
    result = _engine().detect_intent("I want to talk to a human agent", _ctx())
    assert result.entities.get("explicit_escalation_request") is True


def test_bare_price_range_carries_over_context_category():
    context = ConversationContext(
        session_id="s1", last_intent=Intent.PRODUCT_SEARCH, last_entities={"category": "Pens & Pencils"}
    )
    result = _engine().detect_intent("under ₹100", context)
    assert result.intent == Intent.PRODUCT_PRICE_RANGE
    assert result.entities["max_price"] == Decimal("100")
    assert result.entities["category"] == "Pens & Pencils"


def test_sketch_pens_search_uses_keyword_not_category():
    result = _engine().detect_intent("Show available sketch pens.", _ctx())
    assert result.intent == Intent.PRODUCT_SEARCH
    assert result.entities.get("keyword")
