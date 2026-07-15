# StationIQ — Testing Strategy

## 1. Test Pyramid

```
        ▲   UAT (manual + scripted scenarios)
       ╱ ╲   E2E / UI (Playwright)
      ╱   ╲   API tests (httpx AsyncClient / Pytest)
     ╱     ╲   Integration tests (real Postgres/Redis via testcontainers)
    ╱       ╲   Unit tests (domain + use cases, no I/O)
   ▔▔▔▔▔▔▔▔▔▔▔
```

Most coverage lives at the unit/integration level (fast, deterministic); fewer, high-value E2E/UAT
scenarios cover golden paths end-to-end.

## 2. Backend — Unit Tests

**Scope**: `domain/` and `application/use_cases/` per module, with repositories mocked via the
`Protocol` interfaces — no DB, no network, sub-second run time.

Examples:
- `test_search_products_applies_price_filter`
- `test_create_order_rejects_when_stock_insufficient`
- `test_apply_coupon_rejects_below_min_order_value`
- `test_intent_engine_extracts_price_range_from_"under ₹100"`
- `test_order_status_transition_rejects_delivered_from_pending` (invalid state machine jump)
- `test_stock_adjustment_prevents_negative_quantity`

## 3. Backend — Integration Tests

**Scope**: `infrastructure/repository_impl.py` against a real Postgres (via `testcontainers-python`,
spun up per test session) and Redis for cache/session-store code paths.

Examples:
- `test_product_repository_trigram_search_returns_expected_matches`
- `test_inventory_repository_reserve_stock_is_transactional_under_concurrent_orders`
- `test_chat_context_store_round_trip_via_redis`
- Alembic migration test: `alembic upgrade head` then `alembic downgrade -1` runs clean on a fresh DB.

## 4. Backend — API Tests

**Scope**: full FastAPI app via `httpx.AsyncClient`, real (test) DB, asserting HTTP status +
response shape per [04-api-specification.md](04-api-specification.md).

Examples:
- `POST /auth/login` → `200` with token pair; wrong password → `401 INVALID_CREDENTIALS`.
- `POST /products` as Employee role → `403 FORBIDDEN`; as Manager → `201`.
- `POST /orders` with an out-of-stock item → `409 OUT_OF_STOCK`, order not created, stock unchanged.
- `PATCH /orders/{id}/status` illegal transition (`pending` → `delivered`) → `400
  INVALID_STATUS_TRANSITION`.
- `POST /chat/sessions/{id}/messages` with "Do you have A4 notebooks?" → `200`, `intent:
  PRODUCT_SEARCH`, `products` array non-empty against seeded data.
- Contract test: generated `openapi.json` diffed against [04-api-specification.md](04-api-specification.md)
  in CI to catch drift.

## 5. Frontend — Unit/Component Tests (Vitest + Testing Library)

- `ProductCard` renders discounted price + out-of-stock state correctly.
- `CartSummary` recalculates total when a coupon is applied/removed.
- `ChatWidget` renders `suggestedActions` as clickable chips and re-sends the chip text as a message.
- `useCart()` hook merges guest cart into server cart on login.
- API client: `lib/api/client.ts` retries once on `401` after a silent token refresh, then surfaces
  the error if refresh also fails.

## 6. UI / E2E Tests (Playwright)

Golden-path scenarios run against a docker-compose'd stack with seeded demo data:

1. **Browse → Cart → Checkout (COD)**: search "notebook" → open detail → add to cart → apply
   `WELCOME10` → checkout with COD → order confirmation shows correct total → order appears in
   Order History with status `Pending`.
2. **Guest cart merge**: add items as guest → register/login → cart items persist.
3. **Admin — create product → visible in storefront**: Manager creates a product with stock →
   product appears in customer catalog search within cache TTL.
4. **Admin — order lifecycle**: Employee moves an order `Pending → Confirmed → Packed → Shipped →
   Delivered`; each transition reflected on the customer's tracking page.
5. **Chatbot golden queries**: scripted run of all 9 example queries from the PRD brief, asserting
   each returns a data-grounded (not generic) reply.
6. **Dark mode**: toggle persists across navigation and reload on both storefront and admin.
7. **Responsive smoke**: home, listing, cart, and admin dashboard render without layout breakage at
   375/768/1280px viewports (visual regression snapshot per breakpoint).

## 7. UAT Scenarios (business sign-off)

| # | Scenario | Acceptance Criteria |
|---|---|---|
| UAT-1 | Customer finds and buys a product under a price cap via search | Correct filtered results; checkout completes; order total matches displayed total |
| UAT-2 | Customer asks the chatbot "Do you have A4 notebooks?" | Reply lists real, currently-in-stock A4 notebooks with correct price |
| UAT-3 | Customer asks the chatbot "Where is my order?" while logged in | Reply states the actual current status of their most recent order |
| UAT-4 | Chatbot receives an out-of-taxonomy question ("Do you sell laptops?") | Politely declines and escalates; session appears in admin support queue |
| UAT-5 | Manager records a stock adjustment for damaged goods | Available quantity decreases; adjustment appears in history with reason |
| UAT-6 | Manager views low-stock alerts on the dashboard | Products at/below reorder threshold are listed, matches DB state |
| UAT-7 | Employee updates an order to "Shipped" | Customer's order tracking page reflects the new status immediately |
| UAT-8 | Administrator deactivates a customer account | Customer can no longer log in; order history remains visible to admin |
| UAT-9 | Administrator exports the Sales Report for a date range | CSV totals match the on-screen report totals |
| UAT-10 | Any user toggles dark mode | All screens (customer + admin) remain legible and on-brand |

## 8. Coverage & Quality Gates (CI)

- Backend: minimum 80% line coverage on `domain/` + `application/` layers (business logic);
  infrastructure/glue code excluded from the hard gate but still tested via integration tests.
- Frontend: minimum 70% coverage on `components/` and `lib/hooks/`.
- CI fails the build on: lint errors, type errors, any failing test, or an OpenAPI contract diff
  against [04-api-specification.md](04-api-specification.md) that isn't reflected in this doc.
