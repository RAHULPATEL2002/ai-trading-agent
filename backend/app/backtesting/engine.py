from datetime import datetime
from typing import List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.backtesting.context import BacktestContext
from app.models.candle import Candle
from app.repositories.market_repository import MarketRepository
from app.repositories.portfolio_repository import PortfolioRepository
from app.trading.services import process_candle


async def run_backtest(
    db: AsyncSession,
    portfolio_id: UUID,
    symbol: str,
    timeframe: str,
    start_date: datetime,
    end_date: datetime,
    starting_capital: float,
) -> BacktestContext:
    """Run a complete backtest: load candles, replay, update context.

    Returns populated BacktestContext (no DB modifications).
    """
    context = BacktestContext(portfolio_id, starting_capital)

    # Load symbol from DB
    portfolio = await PortfolioRepository.get_by_id(db, portfolio_id)
    if not portfolio:
        raise ValueError(f"Portfolio {portfolio_id} not found")

    # Fetch all candles for the range
    candles = await MarketRepository.get_candles_range(
        db, portfolio.trading_account.id, symbol, timeframe, start_date, end_date
    )
    if not candles:
        return context

    # Sort by timestamp to ensure chronological order
    candles = sorted(candles, key=lambda c: c.timestamp)

    # Replay each candle
    for candle in candles:
        result = await process_candle(db, candle)
        trades = result.get("trades", [])
        rejections = result.get("rejections", [])

        # Record trades
        for trade in trades:
            context.record_trade(trade)

        # Record rejections
        for rejection in rejections:
            context.record_rejection(
                UUID(rejection["order_id"]),
                candle.symbol.symbol if candle.symbol else symbol,
                rejection["failures"],
            )

        # Record equity point at candle timestamp
        context.record_equity_point(candle.timestamp, context.current_equity)

    return context
