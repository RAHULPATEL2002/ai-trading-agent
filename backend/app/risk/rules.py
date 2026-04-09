from datetime import date
from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession

from app.risk.config import risk_settings
from app.repositories.position_repository import PositionRepository
from app.repositories.trade_repository import TradeRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.portfolio_repository import PortfolioRepository
from app.risk.exceptions import RiskCheckFailed


async def check_max_position_size(db: AsyncSession, portfolio_id, symbol: str) -> Optional[RiskCheckFailed]:
    # Sum absolute quantity for symbol in portfolio
    positions = await PositionRepository.list_by_portfolio(db, portfolio_id)
    qty = 0.0
    for p in positions:
        if p.symbol == symbol:
            qty += abs(float(p.quantity))

    if qty > risk_settings.MAX_POSITION_SIZE_PER_SYMBOL:
        return RiskCheckFailed("max_position_size_exceeded", {"symbol": symbol, "current": qty, "limit": risk_settings.MAX_POSITION_SIZE_PER_SYMBOL})
    return None


async def check_max_notional_per_symbol(db: AsyncSession, portfolio_id, symbol: str, price: float) -> Optional[RiskCheckFailed]:
    # Notional is quantity * price
    positions = await PositionRepository.list_by_portfolio(db, portfolio_id)
    notional = 0.0
    for p in positions:
        if p.symbol == symbol:
            notional += abs(float(p.quantity)) * price

    if notional > risk_settings.MAX_NOTIONAL_PER_SYMBOL:
        return RiskCheckFailed("max_notional_exceeded", {"symbol": symbol, "notional": notional, "limit": risk_settings.MAX_NOTIONAL_PER_SYMBOL})
    return None


async def check_max_portfolio_exposure(db: AsyncSession, portfolio_id) -> Optional[RiskCheckFailed]:
    # Sum notional across positions using average_price
    positions = await PositionRepository.list_by_portfolio(db, portfolio_id)
    exposure = 0.0
    for p in positions:
        exposure += abs(float(p.quantity)) * float(p.average_price or 0.0)

    if exposure > risk_settings.MAX_PORTFOLIO_EXPOSURE:
        return RiskCheckFailed("max_portfolio_exposure_exceeded", {"exposure": exposure, "limit": risk_settings.MAX_PORTFOLIO_EXPOSURE})
    return None


async def check_max_trades_per_day(db: AsyncSession, trading_account_id) -> Optional[RiskCheckFailed]:
    # Count trades for today for the trading account
    today = date.today()
    # We don't have direct association from Trade to trading_account in model; count via orders
    orders = await OrderRepository.list_by_account(db, trading_account_id)
    order_ids = [o.id for o in orders]
    if not order_ids:
        return None
    # implement counting in Python via repositories
    count = 0
    for oid in order_ids:
        trades = await TradeRepository.list_by_order(db, oid)
        for t in trades:
            if getattr(t, "executed_at", None) is not None and getattr(t, "executed_at").date() == today:
                count += 1

    if count >= risk_settings.MAX_TRADES_PER_DAY:
        return RiskCheckFailed("max_trades_per_day_exceeded", {"count": count, "limit": risk_settings.MAX_TRADES_PER_DAY})
    return None


async def check_daily_drawdown(db: AsyncSession, portfolio_id, equity: float) -> Optional[RiskCheckFailed]:
    # Realized PnL calculation is domain-specific; approximate via trades' PnL since start of day
    # Here we sum realized PnL from trades executed today using average_price as baseline
    today = date.today()
    portfolio = await PortfolioRepository.get_by_id(db, portfolio_id)
    if not portfolio:
        return None

    # collect trades for portfolio
    # We lack direct link from trade -> portfolio; assume trades->order->trading_account->portfolio mapping
    # For now, approximate realized_pnl = 0 (placeholder) — caller should supply realized pnl in future
    realized_pnl = 0.0

    # If realised drawdown exceeds threshold (fraction of equity)
    if realized_pnl < 0 and abs(realized_pnl) > (risk_settings.DAILY_DRAWDOWN_LIMIT * equity):
        return RiskCheckFailed("daily_drawdown_exceeded", {"drawdown": realized_pnl, "limit_fraction": risk_settings.DAILY_DRAWDOWN_LIMIT})
    return None
