"""Async Alembic environment (docs/07-folder-structures.md §3).

Reads `DATABASE_URL` from `app.core.config.Settings` (same source as the running app) rather than
duplicating it in `alembic.ini`, so migrations always target the same DB the app connects to.
"""
from __future__ import annotations

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.core.config import get_settings
from app.db.base import Base

# Import every module's ORM models so `Base.metadata` is fully populated (used by
# `--autogenerate`; this project's single initial revision executes docs/schema.sql directly, but
# keeping metadata complete keeps autogenerate usable for future revisions).
from app.modules.audit.infrastructure import models as _audit_models  # noqa: F401
from app.modules.catalog.infrastructure import models as _catalog_models  # noqa: F401
from app.modules.chatbot.infrastructure import models as _chatbot_models  # noqa: F401
from app.modules.customers.infrastructure import models as _customers_models  # noqa: F401
from app.modules.identity.infrastructure import models as _identity_models  # noqa: F401
from app.modules.inventory.infrastructure import models as _inventory_models  # noqa: F401
from app.modules.orders.infrastructure import models as _orders_models  # noqa: F401
from app.modules.payments.infrastructure import models as _payments_models  # noqa: F401
from app.modules.settings.infrastructure import models as _settings_models  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

_settings = get_settings()
# asyncpg driver URL doubles as the sync fallback isn't needed here — offline mode just needs a URL string.
config.set_main_option("sqlalchemy.url", _settings.DATABASE_URL)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        future=True,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
