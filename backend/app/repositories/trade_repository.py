from typing import Optional, List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.trade import Trade


class TradeRepository:
    @staticmethod
    async def get_by_id(db: AsyncSession, trade_id: UUID) -> Optional[Trade]:
        result = await db.execute(select(Trade).where(Trade.id == trade_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_order(db: AsyncSession, order_id: UUID) -> List[Trade]:
        result = await db.execute(select(Trade).where(Trade.order_id == order_id))
        return result.scalars().all()

    @staticmethod
    async def list_by_symbol(db: AsyncSession, symbol: str) -> List[Trade]:
        result = await db.execute(select(Trade).where(Trade.symbol == symbol))
        return result.scalars().all()

    @staticmethod
    async def create(db: AsyncSession, order_id: UUID, symbol: str, side: str, quantity: float, price: float) -> Trade:
        t = Trade(order_id=order_id, symbol=symbol, side=side, quantity=quantity, price=price)
        db.add(t)
        await db.commit()
        await db.refresh(t)
        return t
