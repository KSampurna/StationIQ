# StationIQ — Development Roadmap

## 1. Phase 1 Delivery Milestones

| Milestone | Scope | Exit Criteria |
|---|---|---|
| **M0 — Foundation** | Repo scaffold, Docker Compose stack, DB schema migrated, CI pipeline green on empty apps | `docker compose up` serves a health-checked frontend + backend against a migrated DB |
| **M1 — Identity & Catalog** | Auth (register/login/refresh/RBAC), product/category/brand CRUD, catalog listing + search + detail | US-01–US-04, US-14, US-23 demonstrable |
| **M2 — Cart, Checkout & Orders** | Cart, coupons, checkout (mock payment adapter), order state machine, tracking | US-05–US-08 demonstrable |
| **M3 — Inventory & Admin Ops** | Stock adjustments, purchase entries, low-stock alerts, admin order/customer management, invoice generation | US-15–US-19 demonstrable |
| **M4 — AI Shopping Assistant** | Intent engine, knowledge query service, context memory, escalation, chat UI | US-11–US-13, all 9 example queries pass UAT-2/3/4 |
| **M5 — Dashboard, Reports & Hardening** | Sales dashboard, 5 report types + export, security review checklist, test coverage gates, accessibility pass | PRD §7 success metrics met |
| **M6 — Staging & UAT** | Deployed to staging, seeded demo data, full UAT scenario run ([10-testing-strategy.md §7](10-testing-strategy.md)) | UAT sign-off |
| **M7 — Production Launch** | Production deploy per [08-deployment.md §5](08-deployment.md) | Live, monitored, backed up |

This document defines sequencing and scope, not calendar dates — durations depend on team size,
which isn't fixed yet.

## 2. What Ships as the Vertical Slice First

Per the agreed build approach, **M1's catalog + M2's cart + M4's chatbot Q&A** are implemented
first as a working end-to-end slice (full folder structure and config for every module, one deep
working path) before breadth is filled in across the remaining modules — see
[02-architecture.md §4](02-architecture.md) for the LLD of that slice.

## 3. Future Extension Points (Phase 2+) and Why the Architecture Already Supports Them

| Future capability | Hook already in place | Why no major refactor is needed |
|---|---|---|
| **Semantic search** | `catalog.search_products()` is called through the `KnowledgeQueryService`/catalog repository interface, not inlined SQL in the router | Add a `VectorRetriever` adapter (see [05-ai-chatbot-architecture.md §6](05-ai-chatbot-architecture.md)) that widens candidates; relational filters stay authoritative |
| **Recommendation engine** | `products.related` endpoint already exists (currently same-category/brand rule); `orders`/`reviews` data already normalized | Swap the related-products use case's implementation for a model-backed one behind the same `GET /products/{id}/related` contract |
| **OCR book-list scanner** | Product search is already keyword/entity driven (chatbot's `IntentEngine`) | Add an OCR pre-processing step that emits the same `{category, keyword}` entities the chatbot already consumes — output feeds the existing `KnowledgeQueryService`, no new query path |
| **Voice assistant** | Chat pipeline is transport-agnostic: `POST /chat/sessions/{id}/messages` takes text in, text out | Add speech-to-text/text-to-speech at the edge (new client, not a backend change) |
| **Image search** | `product_images` already normalized with S3 storage | Add an embedding index over existing image URLs; new `VectorRetriever`-style adapter, same catalog repository underneath |
| **WhatsApp integration** | Chatbot already has a session/message abstraction decoupled from the web widget UI | New presentation adapter (WhatsApp Business API webhook → `chat_sessions`/`chat_messages`), reuses `IntentEngine`/`KnowledgeQueryService` unchanged |
| **Loyalty program** | `customers`, `orders` normalized; `coupons` table demonstrates the discount-application pattern | New `loyalty` bounded context (points ledger, tier rules) consuming `orders` read-only, same pattern as `reports` |
| **Demand forecasting** | `order_items`, `stock_adjustments`, `purchase_entries` already capture the time-series data forecasting needs | New `analytics`/`forecasting` context reads existing tables (or a read-replica); no source-schema change |
| **Analytics dashboard** | `reports` module already isolates read-model aggregation from the write-side modules | Extend `reports` or promote it to its own service reading the same tables/read-replica |
| **LLM providers (OpenAI/Claude/Gemini/Llama) + RAG** | `AIProvider`/`VectorRetriever` interfaces already defined, unused by Phase 1's rule-based engine | Implement the interfaces, feature-flag the swap per session; frontend `ChatWidget` and `/chat/*` contract unchanged (see [05-ai-chatbot-architecture.md §6](05-ai-chatbot-architecture.md)) |

## 4. Explicit Non-Goals for Phase 1 (recap)

OCR, voice, image recognition, recommendations, predictive analytics, multi-store, real payment
gateway, native mobile app — see [01-PRD.md §1.3, §6](01-PRD.md). Tracked here so Phase 2 planning
starts from an accurate list rather than re-deriving it.

## 5. Documentation Map

| # | Document | Deliverable(s) covered |
|---|---|---|
| 1 | [01-PRD.md](01-PRD.md) | PRD, Functional Requirements, Non-Functional Requirements, User Stories |
| 2 | [02-architecture.md](02-architecture.md) | System Architecture, HLD, LLD |
| 3 | [03-database-schema.md](03-database-schema.md) + [schema.sql](schema.sql) | Database Schema, ER Diagram |
| 4 | [04-api-specification.md](04-api-specification.md) | REST API Specification (Swagger generated from this contract at build time) |
| 5 | [05-ai-chatbot-architecture.md](05-ai-chatbot-architecture.md) | AI Chatbot Architecture |
| 6 | [06-ui-ux-wireframes.md](06-ui-ux-wireframes.md) + wireframes artifact | UI/UX Wireframes |
| 7 | [07-folder-structures.md](07-folder-structures.md) | Frontend/Backend/Shared/Git Folder Structure |
| 8 | [08-deployment.md](08-deployment.md) | Docker Setup, CI/CD Pipeline, Production Deployment Guide |
| 9 | [09-security.md](09-security.md) | Security Best Practices |
| 10 | [10-testing-strategy.md](10-testing-strategy.md) | Testing Strategy |
| 11 | [11-roadmap.md](11-roadmap.md) (this file) | Development Roadmap, Future Extension Points |
