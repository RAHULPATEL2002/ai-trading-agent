from typing import Tuple, List
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.candle import Candle
from app.models.order import Order, OrderStatusEnum
from app.repositories.trade_repository import TradeRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.position_repository import PositionRepository
from app.repositories.portfolio_repository import PortfolioRepository
from app.risk.engine import validate_order
from app.risk.exceptions import RiskCheckFailed


async def execute_order_on_candle(order: Order, candle: Candle, db: AsyncSession) -> Tuple[List, bool, List[RiskCheckFailed]]:
    """Execute a single order against a candle.

    Returns (created_trades, order_filled_boolean).
    Idempotent per (order.id, candle.timestamp): if a trade already exists for this order and timestamp, skip.
    """
    created_trades = []

    # compute remaining quantity
    existing_trades = await TradeRepository.list_by_order(db, order.id)
    filled_qty = sum((t.quantity for t in existing_trades)) if existing_trades else 0.0
    remaining = float(order.quantity) - float(filled_qty)
    if remaining <= 0:
        return [], True

    # ensure we don't double-execute for the same candle
    for t in existing_trades:
        # if any trade executed at same candle timestamp, consider this candle already processed for this order
        if getattr(t, "executed_at", None) == candle.timestamp:
            return [], order.status == OrderStatusEnum.FILLED.value

    available_volume = float(candle.volume)
    if available_volume <= 0:
        return [], False

    # Determine if order is executable on this candle
    executed = False
    exec_price = None
    if order.order_type == "market":
        exec_price = float(candle.close)
        # run risk validation before creating any trades
        failures = await validate_order(db, order, exec_price)
        if failures:
            return [], False, failures
        fill_qty = min(remaining, available_volume)
        if fill_qty > 0:
            created = await TradeRepository.create(db, order.id, order.symbol, order.side, fill_qty, exec_price)
            # set executed_at to candle.timestamp for idempotency
            created.executed_at = candle.timestamp
            await db.commit()
            await db.refresh(created)
            created_trades.append(created)
            available_volume -= fill_qty
            remaining -= fill_qty
            executed = True

    elif order.order_type == "limit":
        if order.price is None:
            return [], False, []
        limit_price = float(order.price)
        # For buy limit: execute if candle.low <= price
        # For sell limit: execute if candle.high >= price
        triggered = False
        if order.side == "buy" and float(candle.low) <= limit_price:
            triggered = True
            exec_price = limit_price
        if order.side == "sell" and float(candle.high) >= limit_price:
            triggered = True
            exec_price = limit_price

        if triggered:
            fill_qty = min(remaining, available_volume)
            if fill_qty > 0:
                # run risk validation before creating trades
                failures = await validate_order(db, order, exec_price)
                if failures:
                    return [], False, failures
                created = await TradeRepository.create(db, order.id, order.symbol, order.side, fill_qty, exec_price)
                created.executed_at = candle.timestamp
                await db.commit()
                await db.refresh(created)
                created_trades.append(created)
                available_volume -= fill_qty
                remaining -= fill_qty
                executed = True

    # Update order status
    if remaining <= 0 and executed:
        await OrderRepository.update_status(db, order.id, OrderStatusEnum.FILLED.value)
        order_filled = True
    elif executed:
        # partial fill
        await OrderRepository.update_status(db, order.id, OrderStatusEnum.PENDING.value)
        order_filled = False
    else:
        order_filled = False

    # Update positions for each created trade
    if created_trades:
        # pick or create a portfolio for the trading account
        portfolios = await PortfolioRepository.list_by_account(db, order.trading_account_id)
        portfolio = portfolios[0] if portfolios else None
        for tr in created_trades:
            await _apply_trade_to_position(db, portfolio, tr)

    return created_trades, order_filled, []


async def _apply_trade_to_position(db: AsyncSession, portfolio, trade):
    # if no portfolio available, skip position updates
    if not portfolio:
        return

    # find existing position
    positions = await PositionRepository.list_by_portfolio(db, portfolio.id)
    pos = None
    for p in positions:
        if p.symbol == trade.symbol:
            pos = p
            break

    qty = float(trade.quantity)
    price = float(trade.price)

    if not pos:
        if trade.side == "buy":
            await PositionRepository.create(db, portfolio.id, trade.symbol, qty, price)
        else:
            # selling non-existing position -> create negative position
            await PositionRepository.create(db, portfolio.id, trade.symbol, -qty, 0.0)
        return

    # update average price and quantity
    if trade.side == "buy":
        old_qty = float(pos.quantity)
        old_avg = float(pos.average_price)
        new_qty = old_qty + qty
        if new_qty != 0:
            new_avg = (old_avg * old_qty + price * qty) / new_qty
        else:
            new_avg = 0.0
        await PositionRepository.update(db, pos.id, quantity=new_qty, average_price=new_avg)
    else:
        # sell
        old_qty = float(pos.quantity)
        new_qty = old_qty - qty
        if new_qty < 0:
            new_qty = 0.0
        await PositionRepository.update(db, pos.id, quantity=new_qty)
