from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from uuid import UUID

from app.events.base import OrderEvent, MarketEvent
from app.strategies.context import StrategyContext


class Strategy(ABC):
    """Abstract base class for all trading strategies.

    Subclasses implement lifecycle hooks and order logic.
    """

    def __init__(self, name: str, config: Optional[Dict] = None):
        self.name = name
        self.config = config or {}
        self.context: Optional[StrategyContext] = None

    async def on_start(self, context: StrategyContext):
        """Called at the start of simulation.

        Args:
            context: StrategyContext with portfolio/account info
        """
        self.context = context
        self.context.config.update(self.config)

    async def on_market_event(self, event: MarketEvent) -> List[OrderEvent]:
        """Called when a MarketEvent is emitted (new candle).

        Args:
            event: MarketEvent with symbol, timeframe, OHLCV

        Returns:
            List of OrderEvents to emit (may be empty)
        """
        return []

    async def on_trade_event(self, trade_event):
        """Called when a TradeEvent is emitted (order filled).

        Args:
            trade_event: TradeEvent with filled order details
        """
        pass

    async def on_risk_event(self, risk_event):
        """Called when a RiskEvent is emitted (order rejected).

        Args:
            risk_event: RiskEvent with rejection reasons
        """
        pass

    async def on_end(self, results):
        """Called at the end of simulation.

        Args:
            results: BacktestResults or metrics dictionary
        """
        pass

    def _create_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        order_type: str = "market",
        price: Optional[float] = None,
        timestamp=None,
    ) -> OrderEvent:
        """Helper to create an OrderEvent.

        Args:
            symbol: Trading symbol
            side: 'buy' or 'sell'
            quantity: Order quantity
            order_type: 'market' or 'limit'
            price: Price for limit orders
            timestamp: Event timestamp (auto-filled if None)

        Returns:
            OrderEvent
        """
        if not self.context:
            raise RuntimeError("Strategy not initialized; call on_start first")

        if timestamp is None:
            from datetime import datetime
            timestamp = datetime.utcnow()

        return OrderEvent(
            timestamp=timestamp,
            trading_account_id=str(self.context.trading_account_id),
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
