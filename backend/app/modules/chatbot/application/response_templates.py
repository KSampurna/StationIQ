"""`TemplatedResponseGenerator` — polite, templated NL replies per intent
(docs/05-ai-chatbot-architecture.md §2, "ResponseGenerator"). Implements the `ResponseGenerator`
Protocol. Only ever renders fields already present on the grounded `KnowledgeResult` — never
invents a price/stock figure, per the "DB-grounded, not LLM-based" design principle (§1).
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from app.modules.chatbot.domain.entities import ConversationContext, Intent, IntentResult, KnowledgeResult


def _fmt_price(value: Decimal) -> str:
    return f"₹{value:.2f}"


def _fmt_store_timings(value: Any) -> str:
    if value is None:
        return "our store timings"
    if isinstance(value, dict):
        return "; ".join(f"{k.replace('_', ' ').title()}: {v}" for k, v in value.items())
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    return str(value)


class TemplatedResponseGenerator:
    def generate(self, intent_result: IntentResult, data: KnowledgeResult, context: ConversationContext) -> str:
        intent = intent_result.intent
        entities = intent_result.entities

        if intent == Intent.GREETING:
            return (
                "Hello! I'm the StationIQ shopping assistant. Ask me about products, prices, "
                "stock, store timings, or payment options."
            )

        if intent == Intent.SMALL_TALK:
            return "You're welcome! Let me know if there's anything else I can help you find."

        if intent == Intent.PRODUCT_SEARCH:
            if data.products:
                return f"Yes! I found {len(data.products)} product(s) matching your search. Here are the top matches:"
            return "I couldn't find any products matching that. Could you try a different keyword or category?"

        if intent == Intent.PRODUCT_PRICE:
            if data.products:
                p = data.products[0]
                return f"{p.name} is priced at {_fmt_price(p.effective_price)} (MRP {_fmt_price(p.price)})."
            return "I couldn't find a product matching that name. Could you tell me the exact product or brand?"

        if intent == Intent.PRODUCT_PRICE_RANGE:
            max_price = entities.get("max_price")
            price_str = _fmt_price(max_price) if isinstance(max_price, Decimal) else "that price"
            if data.products:
                return f"Yes! I found {len(data.products)} product(s) under {price_str}. Here are the top matches:"
            return f"I couldn't find any products under {price_str} right now."

        if intent == Intent.STOCK_CHECK:
            if data.products:
                p = data.products[0]
                qty = data.stock_available_quantity or 0
                if qty > 0:
                    return f"Yes, {p.name} is in stock — {qty} unit(s) available."
                return f"Sorry, {p.name} is currently out of stock."
            return "I couldn't find that product to check stock. Could you give me a bit more detail?"

        if intent == Intent.CATEGORY_BROWSE:
            if data.categories:
                return "We sell products across these categories: " + ", ".join(data.categories) + "."
            if data.products:
                category = entities.get("category", "that category")
                return f"Here are products in {category}:"
            return "I couldn't find that category. Would you like to see our full category list instead?"

        if intent == Intent.STORE_INFO:
            return f"Our store timings are: {_fmt_store_timings(data.store_timings)}."

        if intent == Intent.PAYMENT_INFO:
            methods = data.accepted_payment_methods
            if methods:
                readable = ", ".join(m.replace("_", " ").upper() for m in methods)
                return f"We accept the following payment methods: {readable}."
            return "I don't have our accepted payment methods on hand right now — I've flagged this for our team."

        # ORDER_STATUS and UNKNOWN are routed through EscalationHandler by send_message.py before
        # reaching here in normal operation; this is a defensive fallback only.
        return "I'm not fully sure how to help with that yet."
