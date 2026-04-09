from typing import Optional, List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderStatusEnum


class OrderRepository:
    @staticmethod
    async def get_by_id(db: AsyncSession, order_id: UUID) -> Optional[Order]:
        result = await db.execute(select(Order).where(Order.id == order_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_account(db: AsyncSession, trading_account_id: UUID) -> List[Order]:
        result = await db.execute(select(Order).where(Order.trading_account_id == trading_account_id))
        return result.scalars().all()

    @staticmethod
    async def create(
        db: AsyncSession,
        trading_account_id: UUID,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float | None = None,
        status: str | None = None,
    ) -> Order:
        order = Order(
            trading_account_id=trading_account_id,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            status=status or OrderStatusEnum.PENDING.value)
        db.add(order)
        await db.commit()
        await db.refresh(order)
        return order

    @staticmethod
    async def update_status(db: AsyncSession, order_id: UUID, new_status: str) -> Optional[Order]:
        order = await OrderRepository.get_by_id(db, order_id)
        if order:
            order.status = new_status
            await db.commit()
            await db.refresh(order)
        return order

    @staticmethod
    async def delete(db: AsyncSession, order_id: UUID) -> bool:
        order = await OrderRepository.get_by_id(db, order_id)
        if order:
            await db.delete(order)
            await db.commit()
            return True
        return False
