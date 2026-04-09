from datetime import datetime
from typing import List, Dict, Tuple
import numpy as np


def total_return(starting_capital: float, ending_equity: float) -> float:
    """Calculate total return as a percentage.

    Returns: (ending - starting) / starting * 100
    """
    if starting_capital == 0:
        return 0.0
    return ((ending_equity - starting_capital) / starting_capital) * 100.0


def annualized_return(
    starting_capital: float,
    ending_equity: float,
    start_date: datetime,
    end_date: datetime,
) -> float:
    """Calculate annualized return.

    Assumes daily compounding. Returns percentage.
    """
    if starting_capital == 0:
        return 0.0

    days = (end_date - start_date).days
    if days == 0:
        return 0.0

    total_ret = (ending_equity / starting_capital)
    years = days / 365.25
    if years == 0:
        return 0.0

    annualized = (total_ret ** (1.0 / years)) - 1.0
    return annualized * 100.0


def daily_returns(equity_curve: List[Dict]) -> np.ndarray:
    """Extract daily returns from equity curve.

    Args:
        equity_curve: List of {"timestamp", "equity"} dicts

    Returns:
        numpy array of daily percentage returns
    """
    if not equity_curve or len(equity_curve) < 2:
        return np.array([])

    equities = np.array([point["equity"] for point in equity_curve])
    returns = np.diff(equities) / equities[:-1] * 100.0
    return returns
