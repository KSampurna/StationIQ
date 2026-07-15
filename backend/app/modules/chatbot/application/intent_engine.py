"""Rule-based `IntentEngine` (docs/05-ai-chatbot-architecture.md §2-3): keyword/regex matching +
lookup tables built from live `categories`/`brands`, plus price-range regex and slot carry-over via
`ConversationContext`. Implements the `IntentEngine` Protocol in `domain/ports.py`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal

from app.modules.chatbot.domain.entities import ConversationContext, Intent, IntentResult

_ORDER_NUMBER_RE = re.compile(r"SIQ-\d{4}-\d{6}", re.IGNORECASE)

_PRICE_RE = re.compile(
    r"(?:under|below|less\s+than|cheaper\s+than|up\s+to|within|<=?)\s*"
    r"(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d{1,2})?)",
    re.IGNORECASE,
)

_GREETING_RE = re.compile(r"\b(hi|hello|hey|good\s+morning|good\s+afternoon|good\s+evening)\b", re.IGNORECASE)
_SMALL_TALK_RE = re.compile(r"\b(thanks|thank\s+you|bye|goodbye|see\s+you|ok(ay)?|cool)\b", re.IGNORECASE)
_ESCALATION_RE = re.compile(
    r"\b(talk to (a )?(human|person|agent|someone)|real person|speak (to|with) (a )?(human|agent)|"
    r"customer service|human support)\b",
    re.IGNORECASE,
)
_ORDER_STATUS_RE = re.compile(
    r"\b(order status|where('?s| is) my order|track(ing)? (my )?order|my order)\b", re.IGNORECASE
)
_STORE_INFO_RE = re.compile(
    r"\b(store timings?|store hours|opening hours|business hours|when (do|does) (you|the store) (open|close))\b",
    re.IGNORECASE,
)
_PAYMENT_INFO_RE = re.compile(
    r"\b(payment methods?|payment options?|how can i pay|do you accept|pay by|which (payments?|cards?) )\b",
    re.IGNORECASE,
)
_CATEGORY_BROWSE_RE = re.compile(
    r"\b(what categories|which categories|all categories|show all|list all)\b", re.IGNORECASE
)
_PRICE_QUESTION_RE = re.compile(r"\b(how much|price of|cost of|what('?s| is) the price)\b", re.IGNORECASE)
# Deliberately does NOT match a bare "available" (docs example "Show available sketch pens" is a
# PRODUCT_SEARCH utterance, not STOCK_CHECK) — only explicit stock-check phrasing.
_STOCK_RE = re.compile(r"\b(in stock|out of stock|stock check)\b|\bis\b.+\bavailable\b", re.IGNORECASE)
_SEARCH_TRIGGER_RE = re.compile(r"\b(do you have|show|looking for|find|search|any)\b", re.IGNORECASE)

_STOPWORDS = {
    "do", "you", "have", "has", "show", "available", "the", "a", "an", "is", "are", "of", "for",
    "under", "below", "less", "than", "rupees", "rs", "inr", "please", "me", "i", "want", "looking",
    "find", "all", "any", "some", "in", "stock", "to", "and", "&", "with", "sell", "categories",
    "category", "what", "which", "list", "check", "my", "order", "up", "how", "much", "price",
    "cost", "s", "it", "we", "at", "on", "your", "our", "products", "product", "items", "item",
}


def _extract_order_number(text: str) -> str | None:
    m = _ORDER_NUMBER_RE.search(text)
    return m.group(0).upper() if m else None


def _extract_max_price(text: str) -> Decimal | None:
    m = _PRICE_RE.search(text)
    if not m:
        return None
    return Decimal(m.group(1))


def _match_lookup(text: str, names: list[str]) -> str | None:
    """Longest-match-first lookup against a lowercased category/brand name list.

    Tries the name as-is plus simple singular/plural variants (trailing "s" or "es") so both
    "geometry box" and "geometry boxes" match a "Geometry Boxes" category — a bare `s?` suffix on
    the full phrase only covers "boxs"/"boxes", not the irregular "box"/"boxes" pair.
    """
    for name in sorted(names, key=len, reverse=True):
        candidate = name.lower().strip()
        if not candidate:
            continue
        variants = {candidate}
        if candidate.endswith("es"):
            variants.add(candidate[:-2])
        if candidate.endswith("s"):
            variants.add(candidate[:-1])
        variants.add(candidate + "s")
        for variant in variants:
            if re.search(r"\b" + re.escape(variant) + r"\b", text):
                return name
    return None


def _extract_keyword(text: str, category: str | None, brand: str | None) -> str | None:
    words = re.findall(r"[a-z0-9]+", text.lower())
    exclude = set(_STOPWORDS)
    if category:
        exclude.update(category.lower().split())
    if brand:
        exclude.update(brand.lower().split())
    filtered = [w for w in words if w not in exclude and not w.isdigit() and len(w) > 1]
    return " ".join(filtered).strip() or None


@dataclass(slots=True)
class RuleBasedIntentEngine:
    categories: list[str]
    brands: list[str]

    def detect_intent(self, text: str, context: ConversationContext) -> IntentResult:
        normalized = " ".join(text.strip().lower().split())
        if not normalized:
            return IntentResult(Intent.UNKNOWN, {}, confidence=0.0)

        if _ESCALATION_RE.search(normalized):
            return IntentResult(Intent.UNKNOWN, {"explicit_escalation_request": True}, confidence=1.0)

        if _GREETING_RE.search(normalized) and len(normalized.split()) <= 4:
            return IntentResult(Intent.GREETING, {}, confidence=0.95)

        if _SMALL_TALK_RE.search(normalized):
            return IntentResult(Intent.SMALL_TALK, {}, confidence=0.9)

        order_number = _extract_order_number(text)
        if order_number or _ORDER_STATUS_RE.search(normalized):
            entities: dict = {}
            if order_number:
                entities["order_number"] = order_number
            return IntentResult(Intent.ORDER_STATUS, entities, confidence=0.9)

        if _STORE_INFO_RE.search(normalized):
            return IntentResult(Intent.STORE_INFO, {}, confidence=0.95)

        if _PAYMENT_INFO_RE.search(normalized):
            return IntentResult(Intent.PAYMENT_INFO, {}, confidence=0.95)

        category = _match_lookup(normalized, self.categories)
        brand = _match_lookup(normalized, self.brands)

        if _CATEGORY_BROWSE_RE.search(normalized) or (normalized.strip().endswith("categories")):
            entities = {"category": category} if category else {}
            return IntentResult(Intent.CATEGORY_BROWSE, entities, confidence=0.9)

        max_price = _extract_max_price(normalized)
        if max_price is not None:
            entities = {"max_price": max_price}
            if not category and not brand and context.last_intent in (
                Intent.PRODUCT_SEARCH, Intent.PRODUCT_PRICE_RANGE, Intent.CATEGORY_BROWSE,
            ):
                # Slot carry-over (docs/05-ai-chatbot-architecture.md §4): bare "under ₹100" after
                # a prior product-ish turn inherits that turn's category/brand.
                entities.update({k: v for k, v in context.last_entities.items() if k not in entities})
            else:
                if category:
                    entities["category"] = category
                if brand:
                    entities["brand"] = brand
                keyword = _extract_keyword(normalized, category, brand)
                if keyword:
                    entities["keyword"] = keyword
            return IntentResult(Intent.PRODUCT_PRICE_RANGE, entities, confidence=0.9)

        if _PRICE_QUESTION_RE.search(normalized):
            entities = {}
            if brand:
                entities["brand"] = brand
            if category:
                entities["category"] = category
            keyword = _extract_keyword(normalized, category, brand)
            if keyword:
                entities["keyword"] = keyword
            return IntentResult(Intent.PRODUCT_PRICE, entities, confidence=0.85)

        if _STOCK_RE.search(normalized):
            entities = {}
            if category:
                entities["category"] = category
            if brand:
                entities["brand"] = brand
            keyword = _extract_keyword(normalized, category, brand)
            if keyword:
                entities["keyword"] = keyword
            return IntentResult(Intent.STOCK_CHECK, entities, confidence=0.85)

        if category or brand or _SEARCH_TRIGGER_RE.search(normalized):
            entities = {}
            if category:
                entities["category"] = category
            if brand:
                entities["brand"] = brand
            keyword = _extract_keyword(normalized, category, brand)
            if keyword:
                entities["keyword"] = keyword
            return IntentResult(Intent.PRODUCT_SEARCH, entities, confidence=0.8)

        return IntentResult(Intent.UNKNOWN, {}, confidence=0.0)
