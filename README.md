# StationIQ

AI-powered stationery retail platform — Phase 1 MVP.

Full design documentation (PRD, architecture, database schema, API spec, AI chatbot design,
wireframes, folder structures, deployment, security, testing, roadmap) lives in
[`docs/`](docs/11-roadmap.md), which also indexes every document.

## What's implemented in this repository (Phase 1 vertical slice)

A working, end-to-end slice — **product catalog browsing/search → cart → AI chatbot Q&A** — plus
the full project skeleton (folder structure, routers, and module boundaries) for every other Phase 1
module (identity, orders, payments, inventory admin, customers, reports, audit), stubbed with clear
`TODO` markers pointing at the relevant design doc. See [`docs/11-roadmap.md` §2](docs/11-roadmap.md)
for why this slice was chosen first.

- `backend/` — FastAPI, Clean Architecture / DDD modules, PostgreSQL, Redis
- `frontend/` — Next.js 14 (App Router), TypeScript, Tailwind CSS
- `infra/` — Docker, NGINX, environment templates
- `docs/` — design deliverables (source of truth for the contract everything below implements)

## Quickstart (Docker)

```bash
cp .env.example .env
docker compose up --build
```

- Storefront: http://localhost (via NGINX) or http://localhost:3000 (direct)
- API: http://localhost/api/v1 (via NGINX) or http://localhost:8000/api/v1 (direct)
- Swagger UI: http://localhost:8000/api/docs
- MinIO console: http://localhost:9001

The backend container runs `alembic upgrade head` then seeds demo data (categories, brands,
products, inventory, store settings) on startup — see `backend/scripts/seed_demo_data.py`.

## Quickstart (without Docker)

Requires a local PostgreSQL 16 and Redis 7 reachable via the URLs in `.env`.

```bash
# backend
cd backend
python -m venv .venv && . .venv/Scripts/activate   # or source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_demo_data.py
uvicorn app.main:app --reload

# frontend (separate shell)
cd frontend
npm install
npm run dev
```

## Try the chatbot

Once running, open the storefront and use the chat widget, or call the API directly:

```bash
curl -X POST http://localhost:8000/api/v1/chat/sessions
curl -X POST http://localhost:8000/api/v1/chat/sessions/{sessionId}/messages \
  -H "Content-Type: application/json" \
  -d '{"text": "Do you have A4 notebooks under 100?"}'
```

## Tests

```bash
# backend
cd backend && pytest

# frontend
cd frontend && npm run test
```

Integration/API tests that need a real Postgres/Redis run in CI (see `.github/workflows/ci.yml` and
[`docs/10-testing-strategy.md`](docs/10-testing-strategy.md)); unit tests run standalone.
