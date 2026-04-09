from dataclasses import dataclass, field
from typing import Dict, Optional
from uuid import UUID


@dataclass
class StrategyContext:
    """Shared context available to strategies during simulation."""

    portfolio_id: UUID
    trading_account_id: UUID
    current_equity: float
    starting_capital: float
    last_prices: Dict[str, float] = field(default_factory=dict)  # symbol -> price
    positions: Dict[str, float] = field(default_factory=dict)  # symbol -> quantity
    open_orders: Dict[str, dict] = field(default_factory=dict)  # order_id -> order_info
    config: Dict = field(default_factory=dict)  # strategy-specific config

    def get_position(self, symbol: str) -> float:
        """Get current position for a symbol."""
        return self.positions.get(symbol, 0.0)

    def get_last_price(self, symbol: str) -> Optional[float]:
        """Get last known price for a symbol."""
        return self.last_prices.get(symbol)

    def get_drawdown_pct(self) -> float:
        """Get current drawdown percentage."""
        if self.starting_capital == 0:
            return 0.0
        return ((self.current_equity - self.starting_capital) / self.starting_capital) * 100.0

    def get_unrealized_pnl(self) -> float:
        """Estimate unrealized PnL from open positions."""
        pnl = 0.0
        for symbol, qty in self.positions.items():
            price = self.get_last_price(symbol)
            if price is not None:
                # rough estimate: assume position was opened at avg price
                # for now, just multiply qty * price as proxy
                pnl += qty * price
        return pnl
