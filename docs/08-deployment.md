# StationIQ — Deployment Guide

## 1. Docker Compose Topology (Phase 1)

```mermaid
flowchart LR
    subgraph Docker Compose network
        NGINX["nginx<br/>:80/:443"] --> FE["frontend<br/>Next.js :3000"]
        NGINX --> API["backend<br/>FastAPI :8000"]
        API --> PG[("postgres :5432")]
        API --> REDIS[("redis :6379")]
        API -.-> S3EMU[("minio :9000<br/>(local S3 substitute)")]
    end
    Client((Browser)) --> NGINX
```

### `docker-compose.yml` (development)

```yaml
version: "3.9"

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: stationiq
      POSTGRES_USER: stationiq
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-stationiq_dev}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./docs/schema.sql:/docker-entrypoint-initdb.d/01-schema.sql:ro
    ports: ["5432:5432"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U stationiq"]
      interval: 5s
      timeout: 3s
      retries: 10

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      retries: 10

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: ${MINIO_ROOT_USER:-stationiq}
      MINIO_ROOT_PASSWORD: ${MINIO_ROOT_PASSWORD:-stationiq_dev_secret}
    volumes: ["miniodata:/data"]
    ports: ["9000:9000", "9001:9001"]

  backend:
    build:
      context: ./backend
      dockerfile: ../infra/docker/backend.Dockerfile
    env_file: .env
    depends_on:
      postgres: { condition: service_healthy }
      redis: { condition: service_healthy }
    ports: ["8000:8000"]
    volumes:
      - ./backend:/app          # dev hot-reload; omitted in prod override
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build:
      context: ./frontend
      dockerfile: ../infra/docker/frontend.Dockerfile
    env_file: .env
    depends_on: [backend]
    ports: ["3000:3000"]
    volumes:
      - ./frontend:/app
      - /app/node_modules
      - /app/.next
    command: npm run dev

  nginx:
    image: nginx:1.27-alpine
    volumes:
      - ./infra/docker/nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./infra/docker/nginx/conf.d:/etc/nginx/conf.d:ro
    ports: ["80:80"]
    depends_on: [frontend, backend]

volumes:
  pgdata:
  miniodata:
```

`docker-compose.prod.yml` overrides: remove bind-mounts and `--reload`, add `restart: unless-stopped`,
run the frontend via `next start` from a built image, add TLS cert volumes to `nginx`, and pin image
tags to the CI-built SHA instead of building in place.

## 2. NGINX Configuration

```nginx
# infra/docker/nginx/conf.d/stationiq.conf
upstream frontend_upstream { server frontend:3000; }
upstream backend_upstream  { server backend:8000; }

server {
    listen 80;
    server_name _;

    client_max_body_size 10m;

    location /api/ {
        proxy_pass http://backend_upstream;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30s;
    }

    location / {
        proxy_pass http://frontend_upstream;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /healthz {
        access_log off;
        return 200 "ok";
    }
}
```

Production adds a second `server` block on `:443` with TLS (Let's Encrypt via certbot sidecar or a
managed load balancer terminating TLS in front of NGINX, environment-dependent) and an HTTP→HTTPS
redirect on `:80`.

## 3. Environment Variables

| Variable | Used by | Example | Notes |
|---|---|---|---|
| `DATABASE_URL` | backend | `postgresql+asyncpg://stationiq:***@postgres:5432/stationiq` | |
| `REDIS_URL` | backend | `redis://redis:6379/0` | |
| `JWT_SECRET_KEY` | backend | (32+ byte random) | Rotate per environment; never commit |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | backend | `15` | |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | backend | `7` | |
| `S3_ENDPOINT_URL` | backend | `http://minio:9000` (dev) / AWS endpoint (prod) | |
| `S3_BUCKET_NAME` | backend | `stationiq-assets` | |
| `S3_ACCESS_KEY_ID` / `S3_SECRET_ACCESS_KEY` | backend | — | From secret manager in prod |
| `CORS_ALLOWED_ORIGINS` | backend | `https://stationiq.app` | |
| `NEXT_PUBLIC_API_BASE_URL` | frontend | `https://stationiq.app/api/v1` | Public — no secrets |
| `POSTGRES_PASSWORD` | postgres | — | Docker Compose only; prod uses managed DB creds |
| `LOG_LEVEL` | backend, frontend | `info` | |

`.env.example` at the repo root lists every variable with placeholder values; `infra/env/*.example`
holds per-environment overlays. Real `.env` files are gitignored.

## 4. CI/CD Pipeline (GitHub Actions)

```
.github/workflows/
├── ci.yml            # on: pull_request — lint, typecheck, unit+integration tests, build images
└── cd.yml             # on: push to main — build, push to registry, deploy
```

**`ci.yml`** (per PR):
1. `backend-checks`: `ruff` lint → `mypy` typecheck → `pytest tests/unit tests/integration` (Postgres
   + Redis service containers) → `pytest tests/api`.
2. `frontend-checks`: `eslint` → `tsc --noEmit` → `vitest run` → `playwright test` (against a
   docker-compose'd stack in CI).
3. `build`: build both Docker images (no push) to confirm Dockerfiles are valid; runs only if the
   checks above pass.

**`cd.yml`** (on merge to `main`):
1. Re-run `ci.yml` checks as a gate.
2. Build & tag images `ghcr.io/<org>/stationiq-backend:<sha>` and `...-frontend:<sha>`, push.
3. Run Alembic migrations against the target environment DB (`alembic upgrade head`).
4. Deploy: `docker compose -f docker-compose.yml -f docker-compose.prod.yml pull && up -d`
   on the target host (or hand off to the cloud provider's container service — architecture is
   cloud-ready, not tied to a specific host, see [02-architecture.md](02-architecture.md)).
5. Post-deploy smoke test: `curl /healthz` and `curl /api/v1/settings/store-info` return 200.
6. On failure at any step: no traffic cutover; previous images keep serving.

## 5. Production Deployment Guide (checklist)

1. Provision Postgres (managed, e.g. RDS/Cloud SQL) and Redis (managed, e.g. ElastiCache) —
   Phase 1 Compose-hosted Postgres/Redis are for dev/staging only.
2. Provision an S3 bucket (or S3-compatible) with a restrictive bucket policy (public-read only on
   the `products/` prefix used for images; everything else private).
3. Set all secrets (`JWT_SECRET_KEY`, DB creds, S3 keys) in the host's secret manager — never in
   the image or a committed `.env`.
4. Run `alembic upgrade head` against production before first traffic cutover.
5. Seed reference data: roles, permissions, initial `settings` rows (store name/timings/payment
   methods), at least one Administrator user (via a one-off script, not a public endpoint).
6. Point DNS at the load balancer / NGINX host; provision TLS certs.
7. Confirm health checks (`/healthz`, DB/Redis connectivity) are green before removing maintenance page.
8. Enable log shipping (structured JSON logs → your log aggregator) and basic uptime/alerting on
   the health endpoint and error-rate metric.
9. Take a DB backup snapshot immediately post-launch and confirm the restore procedure
   (`infra/scripts/backup-db.sh`) works end-to-end in staging before relying on it in prod.
