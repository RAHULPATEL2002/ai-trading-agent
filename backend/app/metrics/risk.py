from typing import List, Dict
import numpy as np

from app.metrics.returns import daily_returns


def volatility(equity_curve: List[Dict]) -> float:
    """Calculate daily volatility (annualized).

    Args:
        equity_curve: List of {"timestamp", "equity"} dicts

    Returns:
        Annualized volatility as percentage
    """
    returns = daily_returns(equity_curve)
    if len(returns) < 2:
        return 0.0

    daily_vol = np.std(returns, ddof=1)  # sample std dev
    annualized = daily_vol * np.sqrt(252)  # 252 trading days
    return annualized


def sharpe_ratio(
    equity_curve: List[Dict],
    daily_return_pct: float,
    risk_free_rate_pct: float = 0.0,
) -> float:
    """Calculate Sharpe ratio.

    Args:
        equity_curve: List of {"timestamp", "equity"} dicts
        daily_return_pct: Annualized return as percentage
        risk_free_rate_pct: Risk-free rate as percentage (default 0%)

    Returns:
        Sharpe ratio
    """
    vol = volatility(equity_curve)
    if vol == 0:
        return 0.0

    excess_return = daily_return_pct - risk_free_rate_pct
    return excess_return / vol
