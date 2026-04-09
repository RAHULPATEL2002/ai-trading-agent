from typing import Optional, List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.position import Position


class PositionRepository:
    @staticmethod
    async def get_by_id(db: AsyncSession, position_id: UUID) -> Optional[Position]:
        result = await db.execute(select(Position).where(Position.id == position_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_portfolio(db: AsyncSession, portfolio_id: UUID) -> List[Position]:
        result = await db.execute(select(Position).where(Position.portfolio_id == portfolio_id))
        return result.scalars().all()

    @staticmethod
    async def create(db: AsyncSession, portfolio_id: UUID, symbol: str, quantity: float, average_price: float) -> Position:
        p = Position(portfolio_id=portfolio_id, symbol=symbol, quantity=quantity, average_price=average_price)
        db.add(p)
        await db.commit()
        await db.refresh(p)
        return p

    @staticmethod
    async def update(db: AsyncSession, position_id: UUID, **kwargs) -> Optional[Position]:
        pos = await PositionRepository.get_by_id(db, position_id)
        if pos:
            for k, v in kwargs.items():
                setattr(pos, k, v)
            await db.commit()
            await db.refresh(pos)
        return pos

    @staticmethod
    async def delete(db: AsyncSession, position_id: UUID) -> bool:
        pos = await PositionRepository.get_by_id(db, position_id)
        if pos:
            await db.delete(pos)
            await db.commit()
            return True
        return False
