from datetime import datetime
from typing import List, Dict
from uuid import UUID


class BacktestContext:
    """Holds all state for a single backtest run. Isolated per run."""

    def __init__(self, portfolio_id: UUID, starting_capital: float):
        self.portfolio_id = portfolio_id
        self.starting_capital = starting_capital
        self.current_equity = starting_capital
        self.trades: List[Dict] = []  # { trade_id, symbol, side, quantity, price, executed_at }
        self.rejections: List[Dict] = []  # { order_id, symbol, reasons: [...] }
        self.equity_curve: List[Dict] = []  # { timestamp, equity }

    def record_trade(self, trade):
        """Record a trade execution."""
        trade_dict = {
            "id": str(trade.id),
            "symbol": trade.symbol,
            "side": trade.side,
            "quantity": float(trade.quantity),
            "price": float(trade.price),
            "executed_at": trade.executed_at,
        }
        self.trades.append(trade_dict)

    def record_rejection(self, order_id: UUID, symbol: str, reasons: List[Dict]):
        """Record a rejected order."""
        rejection_dict = {
            "order_id": str(order_id),
            "symbol": symbol,
            "reasons": reasons,
        }
        self.rejections.append(rejection_dict)

    def record_equity_point(self, timestamp: datetime, equity: float):
        """Record an equity sample."""
        self.equity_curve.append({
            "timestamp": timestamp,
            "equity": equity,
        })

    def update_equity(self, new_equity: float):
        """Update current portfolio equity."""
        self.current_equity = new_equity

    def get_pnl(self) -> float:
        """Return total profit/loss."""
        return self.current_equity - self.starting_capital

    def get_return_pct(self) -> float:
        """Return percentage return."""
        if self.starting_capital == 0:
            return 0.0
        return (self.get_pnl() / self.starting_capital) * 100.0
