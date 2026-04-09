from typing import List, Dict
from dataclasses import dataclass, asdict


@dataclass
class BacktestResults:
    """Immutable results from a backtest run."""

    starting_capital: float
    ending_equity: float
    total_pnl: float
    return_pct: float
    total_trades: int
    rejected_orders: int
    trades: List[Dict]
    rejections: List[Dict]
    equity_curve: List[Dict]

    @classmethod
    def from_context(cls, context):
        """Build results from a BacktestContext."""
        return cls(
            starting_capital=context.starting_capital,
            ending_equity=context.current_equity,
            total_pnl=context.get_pnl(),
            return_pct=context.get_return_pct(),
            total_trades=len(context.trades),
            rejected_orders=len(context.rejections),
            trades=context.trades,
            rejections=context.rejections,
            equity_curve=context.equity_curve,
        )

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return asdict(self)
