from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from app.risk import rules
from app.risk.exceptions import AggregateRiskException, RiskCheckFailed
from app.repositories.portfolio_repository import PortfolioRepository


async def validate_order(db: AsyncSession, order, proposed_price: float, equity: float | None = None) -> List[RiskCheckFailed]:
    """Run all registered risk checks for the order.

    Returns list of failures. Empty list means pass.
    This function does NOT modify DB state.
    """
    failures: List[RiskCheckFailed] = []

    # determine portfolio for trading account (first one)
    portfolios = await PortfolioRepository.list_by_account(db, order.trading_account_id)
    portfolio = portfolios[0] if portfolios else None
    portfolio_id = getattr(portfolio, "id", None)

    # max position size
    if portfolio_id is not None:
        f = await rules.check_max_position_size(db, portfolio_id, order.symbol)
        if f:
            failures.append(f)

        f = await rules.check_max_notional_per_symbol(db, portfolio_id, order.symbol, proposed_price)
        if f:
            failures.append(f)

        f = await rules.check_max_portfolio_exposure(db, portfolio_id)
        if f:
            failures.append(f)

        # daily drawdown requires equity estimate
        if equity is not None:
            f = await rules.check_daily_drawdown(db, portfolio_id, equity)
            if f:
                failures.append(f)

    # max trades per day is scoped to trading account
    f = await rules.check_max_trades_per_day(db, order.trading_account_id)
    if f:
        failures.append(f)

    return failures
