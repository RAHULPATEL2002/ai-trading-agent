from typing import List, Dict
from datetime import datetime
import numpy as np

from app.metrics.returns import total_return, annualized_return, daily_returns
from app.metrics.drawdown import max_drawdown, drawdown_duration
from app.metrics.risk import volatility, sharpe_ratio


def win_rate(trades: List[Dict]) -> float:
    """Calculate win rate (profitable trades / total).

    Assumes trades have 'side' and 'price' fields.
    """
    if not trades:
        return 0.0

    winning = 0
    for trade in trades:
        # Simple approximation: buy then sell at higher price = win
        # In real backtest, we'd track trade pairs
        # For now, count trades with positive "pnl" if available
        if "pnl" in trade and trade["pnl"] > 0:
            winning += 1

    return (winning / len(trades)) * 100.0 if trades else 0.0


def avg_win_loss(trades: List[Dict]) -> tuple:
    """Calculate average win and average loss in absolute terms.

    Returns:
        (avg_win, avg_loss)
    """
    if not trades:
        return 0.0, 0.0

    wins = []
    losses = []

    for trade in trades:
        if "pnl" in trade:
            if trade["pnl"] > 0:
                wins.append(trade["pnl"])
            elif trade["pnl"] < 0:
                losses.append(abs(trade["pnl"]))

    avg_win = np.mean(wins) if wins else 0.0
    avg_loss = np.mean(losses) if losses else 0.0

    return avg_win, avg_loss


def profit_factor(trades: List[Dict]) -> float:
    """Calculate profit factor (sum of wins / sum of losses).

    Returns:
        Profit factor or 0 if no wins/losses
    """
    if not trades:
        return 0.0

    total_wins = 0.0
    total_losses = 0.0

    for trade in trades:
        if "pnl" in trade:
            if trade["pnl"] > 0:
                total_wins += trade["pnl"]
            elif trade["pnl"] < 0:
                total_losses += abs(trade["pnl"])

    if total_losses == 0:
        return 0.0 if total_wins == 0 else float("inf")

    return total_wins / total_losses


def compute_metrics(
    results,
    risk_free_rate_pct: float = 0.0,
) -> Dict:
    """Compute all performance metrics from BacktestResults.

    Args:
        results: BacktestResults instance
        risk_free_rate_pct: Risk-free rate for Sharpe calculation

    Returns:
        Dict of all metrics
    """
    ret = total_return(results.starting_capital, results.ending_equity)
    ann_ret = annualized_return(
        results.starting_capital,
        results.ending_equity,
        results.equity_curve[0]["timestamp"] if results.equity_curve else datetime.now(),
        results.equity_curve[-1]["timestamp"] if results.equity_curve else datetime.now(),
    )
    max_dd_pct, max_dd_val = max_drawdown(results.equity_curve)
    dd_duration_max, dd_duration_total = drawdown_duration(results.equity_curve)
    vol = volatility(results.equity_curve)
    sharpe = sharpe_ratio(results.equity_curve, ann_ret, risk_free_rate_pct)
    wr = win_rate(results.trades)
    avg_w, avg_l = avg_win_loss(results.trades)
    pf = profit_factor(results.trades)

    return {
        "total_return_pct": ret,
        "annualized_return_pct": ann_ret,
        "max_drawdown_pct": max_dd_pct,
        "max_drawdown_value": max_dd_val,
        "drawdown_duration_max_days": dd_duration_max,
        "drawdown_duration_total_days": dd_duration_total,
        "volatility_pct": vol,
        "sharpe_ratio": sharpe,
        "win_rate_pct": wr,
        "avg_win": avg_w,
        "avg_loss": avg_l,
        "profit_factor": pf,
        "total_trades": results.total_trades,
        "rejected_orders": results.rejected_orders,
    }
