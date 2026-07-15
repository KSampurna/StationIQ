# StationIQ — AI Shopping Assistant Architecture

## 1. Design Principle

**Phase 1 is deterministic and DB-grounded, not LLM-based.** The chatbot must never state a price,
stock level, or order status it hasn't just read from Postgres. This buys correctness and zero
inference cost/latency risk now, while every seam needed to drop in an LLM/RAG provider in Phase 2
is already in place — swapping the reasoning layer must not require frontend or API contract changes.

```mermaid
flowchart LR
    U[User message] --> PRE[Pre-processor<br/>normalize, strip, lowercase]
    PRE --> IE[IntentEngine]
    IE -->|intent + entities| KQ[KnowledgeQueryService]
    KQ --> REPOS[(catalog / inventory /<br/>orders / settings repos)]
    REPOS --> KQ
    KQ -->|structured result| RG[ResponseGenerator]
    RG -->|low confidence / unsupported| ESC[EscalationHandler]
    RG --> OUT[Reply to user]
    ESC --> OUT
    CTX[(ConversationContext<br/>Redis, per session)] <--> IE
    CTX <--> KQ
```

## 2. Components

| Component | Responsibility | Phase 1 Implementation | Phase 2 swap point |
|---|---|---|---|
| **IntentEngine** | Classify message into an intent + extract entities (slots) | Rule-based: keyword/regex matching, lookup tables (brand names, category names), price-range regex | Implements `IntentEngine` interface; Phase 2 can swap in an LLM-based classifier or NLU model behind the same `detect_intent()` signature |
| **KnowledgeQueryService** | Turn `(intent, entities)` into DB queries against existing module repositories | Direct calls to `catalog`, `inventory`, `orders`, `settings` repository interfaces (no new data access layer) | Unchanged in Phase 2 — an LLM/RAG layer still needs grounded facts, so this stays as the "tool" the model calls |
| **ConversationContext** | Short-term memory: last intent, last entities, last result set, turn count | Redis hash per `session_id`, TTL 30 min idle | Same store; Phase 2 may add embedding-based long-term memory alongside it |
| **ResponseGenerator** | Render a polite, templated NL reply from structured results | String templates per intent (`response_templates.py`) | Phase 2: `AIProvider.generate_reply(intent, entities, data, context)` can replace templating with an LLM call that's still constrained to the retrieved `data` (grounded generation / RAG pattern) |
| **EscalationHandler** | Decide when to hand off to a human, create the handoff record | Triggered on: intent = `UNKNOWN`, confidence below threshold, explicit "talk to a person" request, or 2 consecutive unresolved turns | Unchanged — escalation policy is a business rule independent of the reasoning engine |

## 3. Intent Taxonomy (Phase 1)

| Intent | Example utterances | Entities extracted | Resolved via |
|---|---|---|---|
| `PRODUCT_SEARCH` | "Do you have A4 notebooks?", "Show available sketch pens" | `category`, `brand`, `keyword` | `catalog.search_products()` |
| `PRODUCT_PRICE` | "How much is a Camlin pencil?" | `brand`, `product_name/keyword` | `catalog.search_products()` → price field |
| `PRODUCT_PRICE_RANGE` | "Do you have products under ₹100?" | `max_price`, optional `category`/`keyword` | `catalog.search_products(max_price=...)` |
| `STOCK_CHECK` | "Is the geometry box in stock?" | `product_name/keyword` | `inventory.get_stock(product_id)` |
| `CATEGORY_BROWSE` | "What categories do you sell?", "Show all geometry boxes" | `category` (optional) | `catalog.list_categories()` / `search_products(category=...)` |
| `ORDER_STATUS` | "Where is my order?" | `order_number` (optional; else use auth'd customer's latest order) | `orders.get_order(...)`, requires authenticated session |
| `STORE_INFO` | "What are your store timings?" | — | `settings.get('store_timings')` |
| `PAYMENT_INFO` | "What payment methods do you accept?" | — | `settings.get('accepted_payment_methods')` |
| `GREETING` / `SMALL_TALK` | "Hi", "Thanks" | — | static templated reply |
| `UNKNOWN` | Anything unmatched | — | → `EscalationHandler` |

### 3.1 Entity extraction (Phase 1, rule-based)

- **Category/brand/keyword**: matched against a cached lowercase lookup set built from `categories`
  and `brands` tables (refreshed on admin write via cache invalidation) plus fuzzy trigram match
  against `products.name` for free-text keywords (reuses the same `pg_trgm` index as catalog search,
  see [03-database-schema.md §4](03-database-schema.md)).
- **Price**: regex over the message for patterns like `under ₹100`, `below 100`, `< 100`, `less than
  100 rupees` → normalized to `max_price: 100`.
- **Order number**: regex `SIQ-\d{4}-\d{6}`; if absent and the user is authenticated, defaults to
  their most recent non-cancelled order.

## 4. Context & Conversation Memory

`ConversationContext` (Redis, key `chat:ctx:{session_id}`) stores:

```json
{
  "lastIntent": "PRODUCT_SEARCH",
  "lastEntities": { "category": "sketch pen" },
  "lastResultProductIds": ["uuid1", "uuid2", "uuid3"],
  "turnCount": 3,
  "unresolvedTurns": 0
}
```

This enables **slot carry-over** across turns without re-stating context, e.g.:

1. "Show available sketch pens" → `PRODUCT_SEARCH {category: sketch pen}`
2. "under ₹100" → `IntentEngine` sees a bare price-range utterance, checks `ConversationContext`,
   finds `lastIntent=PRODUCT_SEARCH`, merges `{category: sketch pen, max_price: 100}` and re-queries.

Every turn is also persisted durably to `chat_messages` (see [03-database-schema.md](03-database-schema.md))
independent of the Redis TTL, so full history survives session expiry and is visible to support staff.

## 5. Escalation to Human Support

Escalation is a **first-class outcome**, not an error path:

1. `EscalationHandler` sets `chat_sessions.escalated_to_human = true` and a reason.
2. A response is still returned to the user ("I'm not sure about that — I've flagged this for our
   support team, they'll follow up shortly.") — the assistant never dead-ends silently.
3. The session appears in the admin **support queue** (`GET /chat/sessions?escalated=true`), sorted
   by `started_at`, for a human (Employee/Manager) to pick up.
4. Phase 2 extension point: `EscalationHandler` can additionally notify a live-chat/agent-desk
   integration — the interface (`handle_escalation(session, reason)`) doesn't change.

## 6. Provider Abstraction for Phase 2

The **entire Phase 1 pipeline already speaks through interfaces** so Phase 2 AI upgrades are additive:

```python
# chatbot/domain/ports.py  (Phase 1 — implemented by rule-based engine)
class IntentEngine(Protocol):
    def detect_intent(self, text: str, context: ConversationContext) -> IntentResult: ...

class ResponseGenerator(Protocol):
    def generate(self, intent: IntentResult, data: KnowledgeResult, context: ConversationContext) -> str: ...

# Phase 2 addition — same ports, new adapters, zero API/frontend change
class AIProvider(Protocol):
    """Wraps an LLM (OpenAI / Claude / Gemini / Llama) for intent + generation."""
    def classify(self, text: str, context: ConversationContext) -> IntentResult: ...
    def generate_grounded_reply(self, text: str, retrieved: KnowledgeResult, context: ConversationContext) -> str: ...

class VectorRetriever(Protocol):
    """RAG: semantic search over product catalog embeddings, used to widen KnowledgeQueryService
    beyond exact/fuzzy keyword match (e.g. 'something to write on a whiteboard' -> markers)."""
    def similar_products(self, query_embedding: list[float], k: int) -> list[ProductId]: ...
```

Migration path:
- Swap `IntentEngine` implementation from rule-based to `AIProvider.classify` behind a feature flag
  per session/tenant — `KnowledgeQueryService` and the repository layer are untouched.
- Add `VectorRetriever` as an additional input to `KnowledgeQueryService` alongside (not instead of)
  the relational repositories — structured filters (price, stock) stay authoritative; semantic
  search only widens candidate matching.
- `ResponseGenerator` swaps from templates to `AIProvider.generate_grounded_reply`, constrained to
  only the `data` returned by `KnowledgeQueryService` (grounded generation — prevents hallucinated
  stock/price even with an LLM in the loop).
- `POST /chat/sessions/{id}/messages` request/response shape is unchanged; the frontend
  `ChatWidget.tsx` never needs to know which engine answered.

## 7. Non-Functional Requirements Specific to Chat

- Reply latency target: P95 < 800ms (Phase 1 rule-based; Phase 2 LLM calls will have a separate,
  higher budget with streaming responses).
- The chatbot module must degrade gracefully: if Redis is unavailable, fall back to stateless
  per-message intent detection (no slot carry-over) rather than failing the request.
- All chatbot DB reads go through the same repository interfaces as the REST API — no duplicate
  query logic, no risk of the chatbot and the storefront disagreeing on stock/price.
