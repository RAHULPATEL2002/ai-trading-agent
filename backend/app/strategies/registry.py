from typing import Dict, List, Optional
from app.strategies.base import Strategy


class StrategyRegistry:
    """Registry to manage multiple strategies during a simulation."""

    def __init__(self):
        self.strategies: Dict[str, Strategy] = {}

    def register(self, strategy: Strategy):
        """Register a strategy.

        Args:
            strategy: Strategy instance with unique name
        """
        if strategy.name in self.strategies:
            raise ValueError(f"Strategy '{strategy.name}' already registered")
        self.strategies[strategy.name] = strategy

    def get(self, name: str) -> Optional[Strategy]:
        """Get a strategy by name."""
        return self.strategies.get(name)

    def list_all(self) -> List[Strategy]:
        """Get all registered strategies."""
        return list(self.strategies.values())

    def unregister(self, name: str) -> bool:
        """Unregister a strategy."""
        if name in self.strategies:
            del self.strategies[name]
            return True
        return False

    def clear(self):
        """Clear all strategies."""
        self.strategies.clear()

    async def call_on_start(self, context):
        """Call on_start for all strategies."""
        for strategy in self.strategies.values():
            await strategy.on_start(context)

    async def call_on_market_event(self, event):
        """Call on_market_event for all strategies, collect orders."""
        orders = []
        for strategy in self.strategies.values():
            strat_orders = await strategy.on_market_event(event)
            orders.extend(strat_orders)
        return orders

    async def call_on_trade_event(self, event):
        """Call on_trade_event for all strategies."""
        for strategy in self.strategies.values():
            await strategy.on_trade_event(event)

    async def call_on_risk_event(self, event):
        """Call on_risk_event for all strategies."""
        for strategy in self.strategies.values():
            await strategy.on_risk_event(event)

    async def call_on_end(self, results):
        """Call on_end for all strategies."""
        for strategy in self.strategies.values():
            await strategy.on_end(results)
