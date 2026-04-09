from typing import List, Dict, Tuple
import numpy as np


def max_drawdown(equity_curve: List[Dict]) -> Tuple[float, float]:
    """Calculate maximum drawdown.

    Args:
        equity_curve: List of {"timestamp", "equity"} dicts

    Returns:
        (max_drawdown_pct, max_drawdown_value)
    """
    if not equity_curve or len(equity_curve) < 2:
        return 0.0, 0.0

    equities = np.array([point["equity"] for point in equity_curve])
    cummax = np.maximum.accumulate(equities)
    drawdowns = (equities - cummax) / cummax * 100.0

    max_dd = np.min(drawdowns)
    max_dd_value = np.min(equities - cummax)

    return abs(max_dd), abs(max_dd_value)


def drawdown_duration(equity_curve: List[Dict]) -> Tuple[int, int]:
    """Calculate longest drawdown duration.

    Args:
        equity_curve: List of {"timestamp", "equity"} dicts

    Returns:
        (max_duration_days, total_drawdown_days)
    """
    if not equity_curve or len(equity_curve) < 2:
        return 0, 0

    equities = np.array([point["equity"] for point in equity_curve])
    cummax = np.maximum.accumulate(equities)

    # Identify drawdown periods (equity < cummax)
    in_drawdown = equities < cummax
    drawdown_periods = []
    current_start = None

    for i, is_dd in enumerate(in_drawdown):
        if is_dd and current_start is None:
            current_start = i
        elif not is_dd and current_start is not None:
            drawdown_periods.append((current_start, i - 1))
            current_start = None

    if current_start is not None:
        drawdown_periods.append((current_start, len(in_drawdown) - 1))

    if not drawdown_periods:
        return 0, 0

    # Find longest period (assuming 1 point = 1 day for simplicity)
    durations = [end - start for start, end in drawdown_periods]
    max_duration = max(durations)
    total_dd_days = sum(durations)

    return max_duration, total_dd_days
