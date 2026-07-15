# StationIQ — System Architecture (HLD) & Low-Level Design (LLD)

## 1. Architectural Style

- **Clean Architecture / Hexagonal**: domain logic has no dependency on frameworks, DB drivers, or
  HTTP. Dependencies point inward: `presentation → application → domain ← infrastructure`.
- **Domain-Driven Design**: the backend is split into bounded contexts (modules) that each own their
  models, use cases, and repositories. Contexts talk to each other only through application-layer
  service interfaces or domain events — never by reaching into another context's DB tables directly.
- **SOLID** throughout: interfaces (Python `Protocol`/ABC) define ports; concrete adapters
  (SQLAlchemy repos, S3 client, Redis cache, chatbot provider) implement them and are injected.
- **REST** over HTTP/JSON for all client-facing APIs; OpenAPI is the contract of record.

### 1.1 Bounded Contexts (Backend Modules)

| Context | Owns | Depends on (via interfaces only) |
|---|---|---|
| `identity` | Users, Roles, Permissions, Auth, Refresh Tokens | — |
| `catalog` | Products, Categories, Brands, Reviews | `identity` (for reviewer), `storage` (images) |
| `inventory` | Stock levels, Stock Adjustments, Purchase Entries, Low-stock alerts | `catalog` |
| `orders` | Orders, Order Items, Coupons | `catalog`, `inventory`, `identity`, `payments` |
| `payments` | Payments, payment gateway adapter | `orders` |
| `customers` | Customer profiles, Addresses, Wishlist | `identity` |
| `chatbot` | Chat Sessions, Chat Messages, Intent Engine, AI Provider adapter | `catalog`, `inventory`, `orders`, `settings` (all read-only, via query services) |
| `reports` | Read-model aggregations over orders/inventory/customers | `orders`, `inventory`, `customers` (read-only) |
| `settings` | Store info, hours, policies | — |
| `audit` | Audit Logs | cross-cutting (subscribes to domain events) |

Each context maps 1:1 to a Python package under `backend/app/modules/<context>` (see
[07-folder-structures.md](07-folder-structures.md)).

---

## 2. High-Level Architecture

```mermaid
flowchart TB
    subgraph Client Layer
        WEB["Next.js Customer Web App"]
        ADMIN["Next.js Admin Portal"]
    end

    subgraph Edge
        NGINX["NGINX Reverse Proxy / TLS / Static"]
    end

    subgraph Application Layer
        API["FastAPI Core API<br/>(identity, catalog, inventory,<br/>orders, payments, customers, reports, settings)"]
        CHAT["Chatbot Service<br/>(FastAPI module or separate service)<br/>Intent Engine + Provider Adapter"]
    end

    subgraph Data Layer
        PG[("PostgreSQL<br/>(primary datastore)")]
        REDIS[("Redis<br/>(cache, session, rate-limit)")]
        S3[("AWS S3 / S3-compatible<br/>(product images, invoices)")]
    end

    subgraph Future (Phase 2+)
        LLM["LLM Provider(s)<br/>OpenAI / Claude / Gemini / Llama"]
        VDB[("Vector DB<br/>(RAG embeddings)")]
    end

    WEB -->|HTTPS| NGINX
    ADMIN -->|HTTPS| NGINX
    NGINX --> API
    NGINX --> CHAT
    API --> PG
    API --> REDIS
    API --> S3
    CHAT --> PG
    CHAT --> REDIS
    CHAT -.->|Phase 2, behind AIProvider interface| LLM
    CHAT -.->|Phase 2| VDB
    API <-->|internal HTTP/service call| CHAT
```

### 2.1 Why a separate Chatbot service boundary (even if co-deployed in Phase 1)

The chatbot is defined as its **own module with its own port** (`AIProvider` interface,
`IntentEngine`, `KnowledgeQueryService`) so it can be:
1. Deployed in-process with the core API in Phase 1 (simplest ops), or
2. Split into an independently scaled FastAPI service later (chat traffic patterns differ from
   catalog/order traffic),
without changing the frontend contract (`POST /api/v1/chat/message` stays the same either way) — see
[05-ai-chatbot-architecture.md](05-ai-chatbot-architecture.md).

### 2.2 Technology Mapping

| Layer | Technology | Notes |
|---|---|---|
| Customer/Admin Web | Next.js 14 (App Router) + React 18 + TypeScript + Tailwind CSS | Two Next.js apps (or one app, two route groups — decision in §5) |
| API | FastAPI (Python 3.12), Pydantic v2, SQLAlchemy 2.0 (async), Alembic migrations | ASGI via Uvicorn/Gunicorn |
| Auth | JWT (access 15 min, refresh 7 days), `passlib[bcrypt]` for hashing | RBAC via dependency-injected `require_role()` |
| DB | PostgreSQL 16 | Normalized 3NF, see [03-database-schema.md](03-database-schema.md) |
| Cache | Redis 7 | Session cache, catalog read-cache, rate limiting, chat context store |
| Object storage | AWS S3 (or MinIO locally, S3-compatible) | Product images, generated invoice PDFs |
| Reverse proxy | NGINX | TLS termination, static asset serving, routing to API/chat/web upstreams |
| Containerization | Docker, Docker Compose (Phase 1); Kubernetes-ready | See [08-deployment.md](08-deployment.md) |
| CI/CD | GitHub Actions | Lint, typecheck, test, build, push image, deploy |

---

## 3. Request Flow — Illustrative Sequences

### 3.1 Customer places an order (checkout)

```mermaid
sequenceDiagram
    participant U as Customer (Web)
    participant N as NGINX
    participant API as FastAPI (orders module)
    participant INV as inventory module
    participant PAY as payments module
    participant DB as PostgreSQL

    U->>N: POST /api/v1/orders (cart, address, payment method)
    N->>API: forward
    API->>API: validate JWT, load cart
    API->>INV: reserve_stock(items)  [interface call]
    INV->>DB: SELECT ... FOR UPDATE stock rows
    INV-->>API: reserved | insufficient_stock
    alt insufficient stock
        API-->>U: 409 Conflict (item out of stock)
    else reserved
        API->>DB: INSERT order, order_items (txn)
        API->>PAY: create_payment_intent(order, method)
        PAY-->>API: payment reference / COD accepted
        API->>DB: COMMIT
        API-->>U: 201 Created (order + status=Pending/Confirmed)
    end
```

### 3.2 Chatbot answers "Do you have A4 notebooks under ₹100?"

```mermaid
sequenceDiagram
    participant U as Customer
    participant CHAT as Chatbot Service
    participant IE as IntentEngine
    participant KQ as KnowledgeQueryService
    participant DB as PostgreSQL
    participant CTX as Redis (session context)

    U->>CHAT: POST /api/v1/chat/message {session_id, text}
    CHAT->>CTX: load conversation context
    CHAT->>IE: detect_intent(text, context)
    IE-->>CHAT: {intent: PRODUCT_SEARCH, entities:{category:"notebook", size:"A4", max_price:100}}
    CHAT->>KQ: search_products(entities)
    KQ->>DB: SELECT ... WHERE category ILIKE ... AND price <= 100
    DB-->>KQ: rows
    KQ-->>CHAT: ProductSummary[]
    CHAT->>CHAT: render polite templated response
    CHAT->>CTX: save updated context
    CHAT->>DB: INSERT chat_message (user + assistant turns)
    CHAT-->>U: 200 OK {reply, products[], suggestedActions[]}
```

---

## 4. Low-Level Design — Vertical Slice (Catalog + Cart + Chatbot Q&A)

This is the slice implemented as working code in Phase 1 delivery (see [11-roadmap.md](11-roadmap.md)).

### 4.1 Backend module layering (example: `catalog`)

```
modules/catalog/
├── domain/
│   ├── entities.py        # Product, Category, Brand (pure dataclasses, no ORM)
│   └── repositories.py    # ProductRepository(Protocol): get, search, list_by_category...
├── application/
│   ├── use_cases/
│   │   ├── search_products.py
│   │   ├── get_product_detail.py
│   │   └── create_product.py   # admin
│   └── dto.py              # Pydantic request/response schemas
├── infrastructure/
│   ├── models.py            # SQLAlchemy ORM models
│   ├── repository_impl.py   # ProductRepositoryImpl(ProductRepository)
│   └── mappers.py           # ORM <-> domain entity
└── presentation/
    └── router.py             # FastAPI APIRouter, calls use cases only
```

- `presentation` depends on `application`; `application` depends on `domain` interfaces only;
  `infrastructure` implements those interfaces and is wired at startup via a DI container
  (`app/core/container.py`, using `dependency-injector` or plain FastAPI `Depends` factories).
- This pattern is repeated per module. `chatbot` module's `KnowledgeQueryService` depends on
  `catalog.domain.repositories.ProductRepository`, `inventory.domain.repositories.StockRepository`,
  and `orders.domain.repositories.OrderRepository` — all interfaces, so chatbot never touches
  another module's ORM models directly.

### 4.2 Cart design decision

Cart is **server-side for logged-in customers** (table `carts`/`cart_items`, or Redis hash keyed by
`customer_id` for Phase 1 simplicity — chosen: Redis, TTL 30 days, promoted to an `orders` row only
at checkout) and **client-side (localStorage) for guests**, merged into the server cart on login.
Rationale: avoids a cart table + migration churn in Phase 1 while keeping cart out of Postgres write
path; Phase 2 can move to a durable table if analytics on abandoned carts is needed.

### 4.3 Chatbot intent engine (Phase 1, rule-based)

```
chatbot/application/
├── intent_engine.py     # IntentEngine: keyword/pattern + slot extraction (regex + lookup tables)
├── knowledge_query.py    # KnowledgeQueryService: fan-out to catalog/inventory/orders/settings
├── response_templates.py # polite, templated NL responses per intent
└── context_store.py      # ConversationContext get/set via Redis, TTL 30 min idle
```

Intent taxonomy, entity extraction rules, and the `AIProvider` extension point are specified in
[05-ai-chatbot-architecture.md](05-ai-chatbot-architecture.md).

### 4.4 Frontend composition (vertical slice)

```
app/(storefront)/
├── page.tsx                     # Home
├── products/page.tsx             # Catalog listing + filters
├── products/[slug]/page.tsx      # Product detail
├── cart/page.tsx                 # Cart
components/
├── chat/ChatWidget.tsx           # floating widget, calls /api/v1/chat/message
├── product/ProductCard.tsx
├── cart/CartLineItem.tsx
lib/
├── api/client.ts                 # typed fetch wrapper, attaches JWT, handles refresh
├── api/products.ts, cart.ts, chat.ts   # per-module API clients (mirrors backend modules)
```

Other modules (orders/checkout, admin, auth) are stubbed with routed pages + TODO markers matching
this same structure, so extending the slice is additive, not a rewrite.

---

## 5. Key Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| One Next.js app or two? | **One app**, route groups `(storefront)` and `(admin)`, shared design system, separate auth guards | Avoids duplicate build/deploy pipelines in Phase 1; can be split later since route groups are already isolated |
| Chatbot in-process or separate service? | **In-process module, isolated by interface** (see §2.1) | Fastest to ship Phase 1; zero frontend contract change if split out later |
| Cart storage | **Redis** (see §4.2) | No premature schema for ephemeral data |
| Sync vs async DB access | **Async SQLAlchemy 2.0** | FastAPI is async-native; avoids thread-pool bottleneck under chat + catalog concurrent load |
| Multi-store support | **Deferred**; `settings` table is a singleton row in Phase 1 | Avoids speculative multi-tenant schema (see PRD §6) |
| Payment gateway | **Adapter interface + mock/sandbox implementation** | Real PSP integration is a Phase 1.x task, not core-architecture-affecting |

---

## 6. Cross-Cutting Concerns

- **Validation**: Pydantic models at API boundary; domain-level invariants (e.g., stock ≥ 0) enforced
  in use cases, not just DB constraints.
- **Error handling**: a single `ApiError` exception hierarchy mapped to RFC 7807-style problem+json
  responses by a FastAPI exception handler; every error has a stable `code` the frontend can branch on.
- **Logging**: structured JSON via `structlog`, request-id middleware, correlates API ↔ chatbot calls.
- **Caching**: Redis cache-aside for category tree, brand list, and product detail (short TTL,
  invalidated on admin write).
- **Audit**: domain events (`ProductPriceChanged`, `OrderStatusChanged`, `UserRoleChanged`, ...)
  published to an in-process event bus, consumed by `audit` module to write `audit_logs` rows.
