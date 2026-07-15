# StationIQ — Product Requirements Document (PRD)

**Phase:** 1 (MVP Foundation)
**Status:** Draft for review
**Owner:** Product/Architecture

---

## 1. Product Overview

StationIQ is an AI-powered stationery retail platform that lets customers discover, compare, and buy
stationery products, and lets shop staff manage inventory, orders, customers, and sales from a single
admin portal. An AI shopping assistant is embedded as **a feature of the platform**, not the platform
itself — every capability must work correctly with the chatbot switched off.

### 1.1 Problem Statement

Small-to-mid-size stationery retailers run on spreadsheets, paper registers, or generic e-commerce
templates that don't understand their catalog (SKUs, brands like Camlin/Classmate/Natraj, box/pack
units) or their customers' shopping habits (bulk school-list buying, repeat office supply orders).
Customers can't quickly ask "do you have A4 notebooks under ₹100" and get a real, stock-aware answer.

### 1.2 Goals (Phase 1)

- Ship a working customer storefront (browse, search, cart, checkout, track orders).
- Ship an admin portal for product, inventory, order, and customer management with a sales dashboard.
- Ship an AI chatbot that answers from **real business data** (products, inventory, prices, orders,
  store settings) using deterministic intent detection + DB lookups — no hallucinated inventory.
- Establish authentication/RBAC, a normalized schema, and a documented REST API that Phase 2 AI
  features (RAG, LLM providers, recommendations) can build on without breaking clients.

### 1.3 Non-Goals (Phase 1)

Explicitly deferred to later phases: OCR book-list scanning, voice assistant, image-based search,
recommendation engine, predictive/demand analytics, WhatsApp integration, loyalty program.
The architecture must not preclude these (see [11-roadmap.md](11-roadmap.md)), but none ship in Phase 1.

---

## 2. Personas & Roles

| Role | Description | Primary Goals |
|---|---|---|
| **Customer** | Shopper on the web app | Find products fast, trust stock/price info, checkout smoothly, track orders |
| **Shop Employee** | Front-line staff | Process orders, update stock, look up customers |
| **Shop Manager** | Store-level manager | Oversee inventory, approve adjustments, view sales reports for their store |
| **Administrator** | Platform owner/HQ | Full control: users, roles, catalog, pricing, coupons, all reports, settings |

Role hierarchy (each inherits the previous, plus more): `Customer` (storefront only, own data) <
`Employee` < `Manager` < `Administrator`. See [09-security.md](09-security.md) for the full RBAC matrix.

---

## 3. Functional Requirements

### FR-1 Customer Web Application
- FR-1.1 Home page with hero banner, categories, featured products, best sellers, new arrivals,
  today's offers, search bar, and AI chat widget.
- FR-1.2 Product catalog listing with pagination/filtering by category, brand, price range.
- FR-1.3 Product search by name, brand, category, keyword, and price range (combinable filters).
- FR-1.4 Product detail page: images, description, specifications, price, stock, reviews, related
  products.
- FR-1.5 Shopping cart: add/update-quantity/remove line items, apply coupon, view subtotal/discount/
  tax/total. Cart persists for logged-in users and in local storage for guests, merged on login.
- FR-1.6 Checkout: capture customer info, shipping address, billing address (same-as-shipping option),
  delivery option, payment method (UPI, Credit Card, Debit Card, COD).
- FR-1.7 Order tracking through states: Pending → Confirmed → Packed → Shipped → Delivered, with
  Cancelled as a terminal state reachable from Pending/Confirmed/Packed.
- FR-1.8 Customer account: registration, login, profile edit, saved addresses (CRUD), order history,
  wishlist (add/remove/view).

### FR-2 AI Shopping Assistant
- FR-2.1 Chat widget available on every customer-facing page, minimizable, with persisted session.
- FR-2.2 Detect intent from natural-language input (product lookup, price lookup, stock lookup,
  category browse, price-range filter, order status, store info, payment methods, fallback).
- FR-2.3 Resolve each intent against live data (catalog, inventory, orders, settings) — never
  fabricate price/stock.
- FR-2.4 Maintain conversation context within a session (e.g., "show me sketch pens" → "under ₹100"
  refines the prior product query).
- FR-2.5 When confidence is low or intent is unsupported, respond politely and escalate to human
  support (create a support handoff record / ticket stub).
- FR-2.6 Chat history persisted per session and viewable by the customer and by support/admin.

### FR-3 Admin Portal
- FR-3.1 Dashboard: today's sales, monthly sales, pending orders count, recent orders, low-stock
  alerts, revenue trend, popular products.
- FR-3.2 Product management: create/edit/delete products, upload images (to S3-compatible storage),
  manage categories (CRUD, hierarchy-ready), manage brands (CRUD).
- FR-3.3 Inventory management: view/adjust stock levels, record stock adjustments with reason,
  record purchase entries (stock-in), low-stock alert thresholds per product.
- FR-3.4 Order management: list/filter orders, view detail, update status (with valid-transition
  enforcement), generate invoice (PDF), cancel order (with reason, triggers stock release).
- FR-3.5 Customer management: list/search customers, view purchase history, deactivate/reactivate
  account.
- FR-3.6 Reports: sales, inventory, revenue, customer, orders — filterable by date range, exportable
  (CSV at minimum).

### FR-4 Authentication & Authorization
- FR-4.1 JWT-based login (access + refresh token pair); refresh rotation with revocation on logout.
- FR-4.2 Role-based access control enforced at the API layer for every protected endpoint.
- FR-4.3 Password reset flow (email token, expiring link).
- FR-4.4 Session/audit logging of security-relevant actions (login, role change, price change, etc.).

---

## 4. Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Responsiveness** | All customer and admin screens usable at 375px (mobile), 768px (tablet), 1280px+ (desktop) breakpoints |
| **Performance** | P95 API response < 300ms for catalog/read endpoints under nominal load; product listing first paint < 2s on 4G |
| **Scalability** | Stateless API instances behind NGINX; horizontal scaling via Docker Compose replicas today, Kubernetes-ready later |
| **Availability** | Target 99.5% for Phase 1 (single-region); documented degraded-mode behavior if chatbot/AI service is down (storefront must keep working) |
| **Security** | OWASP Top 10 mitigations, JWT with short-lived access tokens, RBAC, input validation at API boundary, secrets via env/secret store, encrypted at-rest DB volume in prod |
| **Data integrity** | Normalized schema with FK constraints; stock changes are transactional; no orphaned order items |
| **Observability** | Structured JSON logs, correlation/request IDs, health check endpoints, basic metrics (request count/latency/error rate) |
| **Accessibility** | WCAG 2.1 AA target: keyboard navigation, semantic HTML, color-contrast compliant in both light and dark themes |
| **Maintainability** | Clean Architecture layering, SOLID, DDD bounded contexts, documented REST API (OpenAPI/Swagger), typed frontend (TypeScript) and typed backend (Pydantic) |
| **Extensibility** | AI chatbot behind a provider-agnostic interface (see [05-ai-chatbot-architecture.md](05-ai-chatbot-architecture.md)); new modules addable without touching unrelated bounded contexts |
| **Internationalization-readiness** | Currency formatting isolated to a display layer (₹ for Phase 1, not hardcoded string-concatenated) |

---

## 5. User Stories

Format: `As a <role>, I want <capability>, so that <benefit>.` Grouped by epic; IDs referenced by
tasks/tickets in later phases.

### Epic: Catalog & Discovery
- **US-01** As a Customer, I want to browse products by category, so that I can find items without
  knowing exact names.
- **US-02** As a Customer, I want to search by name/brand/keyword/price range, so that I can quickly
  narrow results.
- **US-03** As a Customer, I want to see stock availability on the product card and detail page, so
  that I don't order something out of stock.
- **US-04** As a Customer, I want to see related products, so that I can discover complementary items
  (e.g., notebook → pens).

### Epic: Cart & Checkout
- **US-05** As a Customer, I want to add/update/remove cart items, so that I control my order before
  paying.
- **US-06** As a Customer, I want to apply a coupon code, so that I get a discount I'm eligible for.
- **US-07** As a Customer, I want to choose UPI, card, or COD, so that I can pay the way I prefer.
- **US-08** As a Customer, I want an order confirmation and tracking status, so that I know what's
  happening with my order.

### Epic: Account
- **US-09** As a Customer, I want to register/login and manage my profile and saved addresses, so
  that checkout is fast next time.
- **US-10** As a Customer, I want to view my order history and wishlist, so that I can reorder or
  save items for later.

### Epic: AI Assistant
- **US-11** As a Customer, I want to ask "do you have A4 notebooks?" and get a real, stock-aware
  answer, so that I don't have to browse manually.
- **US-12** As a Customer, I want to ask "where is my order?" and get my real order status, so that
  I don't have to open a support ticket for routine tracking.
- **US-13** As a Customer, I want the assistant to hand me off to a human when it can't help, so that
  I'm never stuck.

### Epic: Admin — Catalog & Inventory
- **US-14** As an Administrator, I want to create/edit/delete products with images, so that the
  catalog stays accurate.
- **US-15** As a Shop Manager, I want to adjust stock and record purchase entries, so that on-hand
  quantities reflect reality.
- **US-16** As a Shop Manager, I want low-stock alerts, so that I can reorder before stockouts.

### Epic: Admin — Orders & Customers
- **US-17** As a Shop Employee, I want to view and update order status, so that customers get
  accurate tracking info.
- **US-18** As a Shop Manager, I want to generate an invoice for an order, so that I can provide
  proof of purchase.
- **US-19** As an Administrator, I want to search customers and view their purchase history, so
  that I can resolve support issues quickly.

### Epic: Admin — Reporting
- **US-20** As an Administrator, I want a dashboard of today's/monthly sales, pending orders, and
  low-stock items, so that I can act on the store's current state at a glance.
- **US-21** As an Administrator, I want exportable sales/inventory/revenue/customer/order reports,
  so that I can review performance outside the app.

### Epic: Platform
- **US-22** As any authenticated user, I want my session to stay valid via silent refresh, so that
  I'm not logged out mid-task.
- **US-23** As an Administrator, I want role-based access enforced, so that employees can't perform
  manager/admin-only actions.

---

## 6. Out-of-Scope Clarifications (Phase 1)

- No multi-tenant/multi-store data isolation beyond a single `store` settings record (see
  [Settings](03-database-schema.md)) — multi-store is a Phase 2+ concern.
- No native mobile app — responsive web only.
- No real payment gateway integration in Phase 1; payment methods are captured and an adapter
  interface is defined (mock/sandbox gateway), ready to swap for a real PSP.
- Chatbot does not call an LLM in Phase 1 (see [05-ai-chatbot-architecture.md](05-ai-chatbot-architecture.md)); it is deterministic and DB-grounded.

---

## 7. Success Metrics (Phase 1 exit criteria)

- All FR-1 through FR-4 flows demonstrable end-to-end in the vertical slice / staging environment.
- Chatbot correctly resolves the 9 example queries from the brief against seeded data.
- Swagger/OpenAPI docs published and match implemented endpoints.
- Core unit/integration/API test suites green in CI.
- No critical/high findings open from the security review checklist ([09-security.md](09-security.md)).
