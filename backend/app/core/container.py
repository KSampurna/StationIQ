"""DI wiring: interfaces -> concrete adapters (docs/07-folder-structures.md §3).

Plain FastAPI `Depends` factory functions rather than a heavyweight DI framework — sufficient for
Phase 1's module count and keeps every wiring decision in one readable place. Each factory returns
something typed as the *domain Protocol*, not the concrete class, so use cases and other modules
depend only on interfaces (docs/02-architecture.md §4.1).
"""
from __future__ import annotations

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_db_session
from app.db.redis import get_redis

# --- Session -----------------------------------------------------------------
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


# --- catalog -------------------------------------------------------------
def get_product_repository(session: DbSession):
    from app.modules.catalog.infrastructure.repository_impl import ProductRepositoryImpl

    return ProductRepositoryImpl(session)


def get_category_repository(session: DbSession):
    from app.modules.catalog.infrastructure.repository_impl import CategoryRepositoryImpl

    return CategoryRepositoryImpl(session)


def get_brand_repository(session: DbSession):
    from app.modules.catalog.infrastructure.repository_impl import BrandRepositoryImpl

    return BrandRepositoryImpl(session)


ProductRepositoryDep = Annotated[object, Depends(get_product_repository)]
CategoryRepositoryDep = Annotated[object, Depends(get_category_repository)]
BrandRepositoryDep = Annotated[object, Depends(get_brand_repository)]


# --- inventory -----------------------------------------------------------
def get_stock_repository(session: DbSession):
    from app.modules.inventory.infrastructure.repository_impl import StockRepositoryImpl

    return StockRepositoryImpl(session)


StockRepositoryDep = Annotated[object, Depends(get_stock_repository)]


# --- settings --------------------------------------------------------------
def get_settings_repository(session: DbSession):
    from app.modules.settings.infrastructure.repository_impl import SettingsRepositoryImpl

    return SettingsRepositoryImpl(session)


SettingsRepositoryDep = Annotated[object, Depends(get_settings_repository)]


# --- orders (coupon + cart) ------------------------------------------------
def get_coupon_repository(session: DbSession):
    from app.modules.orders.infrastructure.repository_impl import CouponRepositoryImpl

    return CouponRepositoryImpl(session)


CouponRepositoryDep = Annotated[object, Depends(get_coupon_repository)]


def get_cart_store():
    from app.modules.orders.infrastructure.cart_store import RedisCartStore

    return RedisCartStore(get_redis())


CartStoreDep = Annotated[object, Depends(get_cart_store)]


# --- chatbot ---------------------------------------------------------------
def get_chat_session_repository(session: DbSession):
    from app.modules.chatbot.infrastructure.repository_impl import ChatSessionRepositoryImpl

    return ChatSessionRepositoryImpl(session)


def get_chat_message_repository(session: DbSession):
    from app.modules.chatbot.infrastructure.repository_impl import ChatMessageRepositoryImpl

    return ChatMessageRepositoryImpl(session)


def get_conversation_context_store():
    from app.modules.chatbot.application.context_store import RedisConversationContextStore

    return RedisConversationContextStore(get_redis())


ChatSessionRepositoryDep = Annotated[object, Depends(get_chat_session_repository)]
ChatMessageRepositoryDep = Annotated[object, Depends(get_chat_message_repository)]
ConversationContextStoreDep = Annotated[object, Depends(get_conversation_context_store)]
