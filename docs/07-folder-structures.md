# StationIQ — Folder Structures

## 1. Git Repository Structure (monorepo)

```
stationiq/
├── frontend/                  # Next.js app (storefront + admin route groups)
├── backend/                   # FastAPI app
├── shared/                    # Cross-cutting shared libraries (see §4)
├── infra/                     # Docker, NGINX, CI/CD, deployment scripts
├── docs/                      # This design/reference set (PRD, architecture, schema, API spec...)
├── .github/
│   └── workflows/              # CI/CD pipelines (see 08-deployment.md)
├── docker-compose.yml
├── docker-compose.prod.yml
├── .env.example
└── README.md
```

A monorepo is chosen for Phase 1: one PR can span a schema change + API + frontend without
cross-repo coordination, and CI can run the full stack for integration tests. Each of
`frontend/`, `backend/`, `shared/` is independently buildable/deployable (own Dockerfile), so
splitting into separate repos later is a `git subtree split`, not a redesign.

---

## 2. Frontend Folder Structure (Next.js 14, App Router, TypeScript)

```
frontend/
├── app/
│   ├── (storefront)/
│   │   ├── layout.tsx
│   │   ├── page.tsx                       # Home
│   │   ├── products/
│   │   │   ├── page.tsx                    # Listing
│   │   │   └── [slug]/page.tsx             # Detail
│   │   ├── cart/page.tsx
│   │   ├── checkout/page.tsx
│   │   ├── orders/[id]/page.tsx            # Tracking
│   │   ├── account/
│   │   │   ├── layout.tsx
│   │   │   ├── profile/page.tsx
│   │   │   ├── addresses/page.tsx
│   │   │   ├── orders/page.tsx
│   │   │   └── wishlist/page.tsx
│   │   ├── login/page.tsx
│   │   └── register/page.tsx
│   ├── (admin)/
│   │   ├── layout.tsx                      # admin auth guard (role >= employee)
│   │   ├── admin/
│   │   │   ├── page.tsx                    # Dashboard
│   │   │   ├── products/page.tsx
│   │   │   ├── inventory/page.tsx
│   │   │   ├── orders/page.tsx
│   │   │   ├── customers/page.tsx
│   │   │   ├── reports/page.tsx
│   │   │   └── settings/page.tsx
│   ├── api/                                 # Next.js route handlers acting as a thin BFF
│   │   └── health/route.ts
│   ├── layout.tsx                            # Root layout: theme provider, fonts
│   └── globals.css
├── components/
│   ├── ui/                                  # Design-system primitives (Button, Card, Badge, Modal...)
│   ├── product/                             # ProductCard, ProductGallery, SpecTable...
│   ├── cart/                                # CartLineItem, CartSummary, CouponForm
│   ├── checkout/                            # AddressForm, PaymentMethodSelector, DeliveryOptions
│   ├── chat/                                # ChatWidget, ChatBubble, MiniProductCard
│   ├── admin/                               # DataTable, StatTile, StatusPill
│   └── layout/                              # Navbar, Footer, Sidebar, ThemeToggle
├── lib/
│   ├── api/                                 # Typed API clients, one file per backend module
│   │   ├── client.ts                        # fetch wrapper: base URL, auth header, refresh-on-401
│   │   ├── products.ts
│   │   ├── cart.ts
│   │   ├── orders.ts
│   │   ├── chat.ts
│   │   └── admin/{inventory,customers,reports}.ts
│   ├── auth/                                 # token storage, useSession(), route guards
│   ├── hooks/                                 # useCart(), useProducts(), useChatSession()...
│   ├── types/                                  # generated/mirrored types from OpenAPI schema
│   └── utils/                                 # formatCurrency, formatDate, cn()
├── styles/
│   └── tokens.css                             # CSS custom properties (light/dark)
├── public/
├── tests/
│   ├── unit/                                   # component/unit tests (Vitest + Testing Library)
│   └── e2e/                                    # Playwright specs
├── next.config.ts
├── tailwind.config.ts
├── tsconfig.json
├── package.json
└── Dockerfile
```

- `(storefront)` and `(admin)` are separate Next.js route groups sharing the same build (see
  [02-architecture.md §5](02-architecture.md)) — distinct layouts/guards, shared `components/ui`.
- `lib/api/*` mirrors the backend's module boundaries 1:1, so a backend module rename/split has an
  obvious, single-file frontend counterpart to update.

---

## 3. Backend Folder Structure (FastAPI, Clean Architecture / DDD)

```
backend/
├── app/
│   ├── main.py                              # FastAPI() app factory, router registration, middleware
│   ├── core/
│   │   ├── config.py                         # Pydantic Settings (env vars)
│   │   ├── container.py                       # DI wiring: interfaces -> concrete adapters
│   │   ├── security.py                         # JWT encode/decode, password hashing
│   │   ├── logging.py                           # structlog setup
│   │   ├── exceptions.py                         # ApiError hierarchy + exception handlers
│   │   └── events.py                              # in-process domain event bus
│   ├── modules/
│   │   ├── identity/
│   │   │   ├── domain/          # entities.py, repositories.py (Protocols)
│   │   │   ├── application/     # use_cases/, dto.py
│   │   │   ├── infrastructure/  # models.py (SQLAlchemy), repository_impl.py
│   │   │   └── presentation/    # router.py
│   │   ├── catalog/              # products, categories, brands, reviews (same 4-layer shape)
│   │   ├── inventory/
│   │   ├── orders/
│   │   ├── payments/
│   │   ├── customers/
│   │   ├── chatbot/               # intent_engine.py, knowledge_query.py, response_templates.py, context_store.py
│   │   ├── reports/
│   │   ├── settings/
│   │   └── audit/
│   ├── db/
│   │   ├── base.py                # SQLAlchemy declarative base, session factory
│   │   └── seed.py                 # dev/demo data seeding (uses schema.sql seed values)
│   └── shared_kernel/               # types/values shared across modules WITHOUT creating coupling
│       ├── value_objects.py          # Money, Sku, Slug — no module owns another module's entities
│       └── pagination.py
├── alembic/
│   ├── env.py
│   └── versions/
├── tests/
│   ├── unit/                         # per-module use-case tests, no DB
│   ├── integration/                   # repository tests against a real test Postgres (testcontainers)
│   └── api/                            # httpx AsyncClient tests against the FastAPI app
├── scripts/
│   ├── seed_demo_data.py
│   └── wait_for_db.py
├── alembic.ini
├── pyproject.toml
├── requirements.txt / poetry.lock
└── Dockerfile
```

- Every module has the **same four folders** (`domain`, `application`, `infrastructure`,
  `presentation`) — see [02-architecture.md §4.1](02-architecture.md) for the dependency rule.
- `shared_kernel` holds only value objects with no identity of their own (Money, Sku) — never
  entities, so modules can't accidentally couple through a "shared" domain model.
- `chatbot` module has no `infrastructure/models.py` of its own for catalog/inventory/order data —
  it consumes those modules' repository interfaces, only owning `chat_sessions`/`chat_messages`.

---

## 4. Shared Libraries (`shared/`)

```
shared/
├── openapi-types/           # TS types generated from backend's openapi.json (`npm run generate-types`)
├── constants/                # cross-language constants kept in sync: order statuses, roles, intents
│   ├── order-status.ts
│   └── order_status.py
└── design-tokens/              # source-of-truth design tokens (color/type scale) consumed by frontend/styles/tokens.css
```

Kept deliberately small in Phase 1 — most "sharing" between frontend and backend is the OpenAPI
contract itself (generated types), not hand-maintained shared code.

---

## 5. Infrastructure (`infra/`)

```
infra/
├── docker/
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── nginx/
│       ├── nginx.conf
│       └── conf.d/stationiq.conf
├── ci/
│   └── (workflow YAML lives in .github/workflows, referenced/templated here if reused)
├── env/
│   ├── .env.development.example
│   ├── .env.staging.example
│   └── .env.production.example
└── scripts/
    ├── deploy.sh
    └── backup-db.sh
```

Full contents of Docker/NGINX/CI are specified in [08-deployment.md](08-deployment.md).
