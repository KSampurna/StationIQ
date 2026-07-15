"""Polls Postgres until it accepts connections (docs/07-folder-structures.md §3 lists this script;
`docker-compose.yml`'s `postgres` healthcheck already gates the backend container's start, so this
is a standalone convenience for running the backend outside Compose).
"""
from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text

from app.core.logging import configure_logging, get_logger
from app.db.base import get_engine

configure_logging()
logger = get_logger(__name__)


async def wait_for_db(timeout_seconds: int = 60, interval_seconds: float = 2.0) -> None:
    engine = get_engine()
    deadline = time.monotonic() + timeout_seconds
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        try:
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            logger.info("db_ready")
            return
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            logger.info("db_not_ready_yet", error=str(exc))
            await asyncio.sleep(interval_seconds)
    raise RuntimeError(f"Database not ready after {timeout_seconds}s") from last_error


if __name__ == "__main__":
    asyncio.run(wait_for_db())
