from datetime import datetime
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.candle import Candle
from app.models.order import Order, OrderStatusEnum
from app.trading.executor import execute_order_on_candle
from app.repositories.order_repository import OrderRepository


async def submit_order(db: AsyncSession, **order_kwargs) -> Order:
    """Create and persist an order via repository."""
    return await OrderRepository.create(db, **order_kwargs)


async def process_candle(db: AsyncSession, candle: Candle) -> List:
    """Find pending orders for this candle's symbol and attempt execution.

    Returns list of executed trades.
    """
    symbol = candle.symbol.symbol if getattr(candle, "symbol", None) is not None else None
    if not symbol:
        # try to load relationship if not eager
        await db.refresh(candle)
        symbol = candle.symbol.symbol if getattr(candle, "symbol", None) is not None else None

    # select pending orders matching symbol
    q = select(Order).where((Order.symbol == symbol) & (Order.status == OrderStatusEnum.PENDING.value)).order_by(Order.created_at.asc())
    result = await db.execute(q)
    orders = result.scalars().all()

    executed_trades = []
    rejections = []
    for order in orders:
        created_trades, filled, failures = await execute_order_on_candle(order, candle, db)
        if failures:
            rejections.append({"order_id": str(order.id), "failures": [ {"reason": f.reason, "details": f.details} for f in failures ]})
        executed_trades.extend(created_trades)

    return {"trades": executed_trades, "rejections": rejections}
