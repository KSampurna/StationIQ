"""FastAPI app factory: middleware, exception handlers, router registration
(docs/07-folder-structures.md §3, docs/04-api-specification.md).

Mounted at `/api/v1`; Swagger UI at `/api/docs`, ReDoc at `/api/redoc`, raw spec at
`/api/openapi.json`. Registers every module's router — working and stubbed — so the full URL
surface from docs/04-api-specification.md exists.
"""
from __future__ import annotations

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.events import get_event_bus
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger

# Every module's ORM models must be imported somewhere before the first mapper flush, even for
# modules whose routers are stubbed and never touch the DB themselves — otherwise SQLAlchemy can't
# resolve foreign keys that cross into those tables (e.g. chat_sessions.customer_id -> customers.id)
# because the target Table was never registered on Base.metadata. Mirrors alembic/env.py.
from app.modules.audit.infrastructure import models as _audit_models  # noqa: F401
from app.modules.customers.infrastructure import models as _customers_models  # noqa: F401
from app.modules.identity.infrastructure import models as _identity_models  # noqa: F401
from app.modules.orders.infrastructure import models as _orders_models  # noqa: F401
from app.modules.payments.infrastructure import models as _payments_models  # noqa: F401

from app.modules.audit.infrastructure.event_consumer import register_audit_consumers
from app.modules.audit.presentation.router import router as audit_router
from app.modules.catalog.presentation.router import brands_router, categories_router, products_router
from app.modules.chatbot.presentation.router import router as chat_router
from app.modules.customers.presentation.router import router as customers_router
from app.modules.dashboard.presentation.router import router as dashboard_router
from app.modules.identity.presentation.router import router as auth_router
from app.modules.inventory.presentation.router import router as inventory_router
from app.modules.orders.presentation.cart_router import router as cart_router
from app.modules.orders.presentation.router import router as orders_router
from app.modules.payments.presentation.router import router as payments_router
from app.modules.reports.presentation.router import router as reports_router
from app.modules.settings.presentation.router import router as settings_router

configure_logging()
logger = get_logger(__name__)

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    register_audit_consumers(get_event_bus())
    logger.info("app_startup", environment=get_settings().ENVIRONMENT)
    yield
    logger.info("app_shutdown")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-Id", str(uuid.uuid4()))
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        return response

    register_exception_handlers(app)

    @app.get("/healthz", tags=["health"])
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    # --- fully working modules ---
    app.include_router(products_router, prefix=API_PREFIX)
    app.include_router(categories_router, prefix=API_PREFIX)
    app.include_router(brands_router, prefix=API_PREFIX)
    app.include_router(inventory_router, prefix=API_PREFIX)
    app.include_router(cart_router, prefix=API_PREFIX)
    app.include_router(chat_router, prefix=API_PREFIX)
    app.include_router(settings_router, prefix=API_PREFIX)

    # --- stubbed modules (real route surface, 501 handlers) ---
    app.include_router(auth_router, prefix=API_PREFIX)
    app.include_router(orders_router, prefix=API_PREFIX)
    app.include_router(payments_router, prefix=API_PREFIX)
    app.include_router(customers_router, prefix=API_PREFIX)
    app.include_router(reports_router, prefix=API_PREFIX)
    app.include_router(dashboard_router, prefix=API_PREFIX)
    app.include_router(audit_router, prefix=API_PREFIX)

    return app


app = create_app()
