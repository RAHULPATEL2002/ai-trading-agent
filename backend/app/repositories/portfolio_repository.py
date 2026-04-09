from typing import Optional, List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.portfolio import Portfolio


class PortfolioRepository:
    @staticmethod
    async def get_by_id(db: AsyncSession, portfolio_id: UUID) -> Optional[Portfolio]:
        result = await db.execute(select(Portfolio).where(Portfolio.id == portfolio_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_account(db: AsyncSession, trading_account_id: UUID) -> List[Portfolio]:
        result = await db.execute(select(Portfolio).where(Portfolio.trading_account_id == trading_account_id))
        return result.scalars().all()

    @staticmethod
    async def create(db: AsyncSession, trading_account_id: UUID, name: str, base_currency: str = "USD") -> Portfolio:
        p = Portfolio(trading_account_id=trading_account_id, name=name, base_currency=base_currency)
        db.add(p)
        await db.commit()
        await db.refresh(p)
        return p

    @staticmethod
    async def delete(db: AsyncSession, portfolio_id: UUID) -> bool:
        p = await PortfolioRepository.get_by_id(db, portfolio_id)
        if p:
            await db.delete(p)
            await db.commit()
            return True
        return False
