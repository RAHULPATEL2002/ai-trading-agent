from typing import Dict, List, Optional
from collections import defaultdict

from app.strategies.base import Strategy
from app.events.base import MarketEvent, OrderEvent
from app.strategies.context import StrategyContext


class MomentumStrategy(Strategy):
    """Simple momentum-based trading strategy.

    Computes simple moving average (SMA) and generates buy/sell signals:
    - BUY when price > SMA
    - SELL when price < SMA
    - Avoids redundant signals if already in same direction
    """

    def __init__(
        self,
        name: str = "momentum",
        window: int = 20,
        position_size: float = 100.0,
        config: Optional[Dict] = None,
    ):
        """Initialize MomentumStrategy.

        Args:
            name: Strategy name
            window: SMA lookback window (bars)
            position_size: Fixed position size per trade
            config: Additional configuration
        """
        cfg = config or {}
        cfg.setdefault("window", window)
        cfg.setdefault("position_size", position_size)
        super().__init__(name=name, config=cfg)

        self.window = window
        self.position_size = position_size

        # Per-symbol price history
        self.price_history: Dict[str, List[float]] = defaultdict(list)
        # Per-symbol last signal (buy/sell/none)
        self.last_signal: Dict[str, str] = defaultdict(lambda: "none")

    async def on_start(self, context: StrategyContext):
        """Initialize strategy context."""
        await super().on_start(context)
        self.price_history.clear()
        self.last_signal.clear()

    async def on_market_event(self, event: MarketEvent) -> List[OrderEvent]:
        """Process market event: compute momentum and emit orders.

        Args:
            event: MarketEvent with OHLCV data

        Returns:
            List of OrderEvent (may be empty)
        """
        symbol = event.symbol
        close_price = event.close

        # Update price history
        self.price_history[symbol].append(close_price)

        # Keep only last `window` prices
        if len(self.price_history[symbol]) > self.window:
            self.price_history[symbol].pop(0)

        # Need at least window bars to compute SMA
        if len(self.price_history[symbol]) < self.window:
            return []

        # Compute SMA
        sma = sum(self.price_history[symbol]) / self.window

        # Get current position
        current_position = self.context.get_position(symbol)

        # Generate signal
        orders = []
        if close_price > sma:
            # BUY signal
            if self.last_signal[symbol] != "buy" and current_position <= 0:
                order = self._create_order(
                    symbol=symbol,
                    side="buy",
                    quantity=self.position_size,
                    order_type="market",
                    timestamp=event.timestamp,
                )
                orders.append(order)
                self.last_signal[symbol] = "buy"

        elif close_price < sma:
            # SELL signal
            if self.last_signal[symbol] != "sell" and current_position >= 0:
                order = self._create_order(
                    symbol=symbol,
                    side="sell",
                    quantity=self.position_size,
                    order_type="market",
                    timestamp=event.timestamp,
                )
                orders.append(order)
                self.last_signal[symbol] = "sell"

        return orders

    async def on_trade_event(self, trade_event):
        """Update position tracking on trade execution."""
        if trade_event.symbol in self.context.positions:
            # Position updated by external handler; we just track last signal
            pass

    async def on_end(self, results):
        """Called at end of simulation. Can log stats here."""
        pass
