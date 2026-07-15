"""SQLAlchemy implementation of `CouponRepository` (real) — `OrderRepository` is intentionally not
implemented here; the order-placement flow is stubbed (see presentation/router.py).
"""
from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.orders.domain.entities import Coupon
from app.modules.orders.infrastructure.mappers import coupon_to_domain
from app.modules.orders.infrastructure.models import CouponModel


class CouponRepositoryImpl:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_code(self, code: str) -> Coupon | None:
        stmt = select(CouponModel).where(CouponModel.code == code)
        model = (await self.session.execute(stmt)).scalar_one_or_none()
        return coupon_to_domain(model) if model else None

    async def increment_usage(self, code: str) -> None:
        stmt = update(CouponModel).where(CouponModel.code == code).values(times_used=CouponModel.times_used + 1)
        await self.session.execute(stmt)
        await self.session.commit()
