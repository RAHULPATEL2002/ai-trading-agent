from typing import Callable, List, Iterable
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.events.base import Event, MarketEvent, OrderEvent, TradeEvent, RiskEvent
from app.events.bus import EventBus
from app.models.candle import Candle


class SimulationLoop:
    """Main event-driven simulation loop.

    Processes candles sequentially, emits MarketEvents, collects OrderEvents,
    and processes them through execution and risk engines.
    """

    def __init__(self, db: AsyncSession, bus: EventBus = None):
        self.db = db
        self.bus = bus or EventBus()
        self.order_buffer: List[OrderEvent] = []

    def register_strategy_handler(self, handler: Callable):
        """Register a strategy handler for MarketEvents.

        Handler signature: async def handler(event: MarketEvent) -> List[OrderEvent]
        """
        async def wrapper(event: MarketEvent):
            if event.event_type == "market":
                orders = await handler(event)
                if orders:
                    self.order_buffer.extend(orders)
                return orders
            return []

        self.bus.subscribe("market", wrapper)

    def register_execution_handler(self, handler: Callable):
        """Register execution engine for OrderEvents.

        Handler signature: async def handler(orders: List[OrderEvent], candle: Candle) -> List[TradeEvent]
        """
        self.execution_handler = handler

    def register_risk_handler(self, handler: Callable):
        """Register risk validation handler.

        Handler signature: async def handler(order: OrderEvent) -> List[RiskEvent]
        """
        self.risk_handler = handler

    async def process_candle(self, candle: Candle):
        """Process a single candle through the event loop.

        1. Emit MarketEvent
        2. Strategies emit OrderEvents (buffered)
        3. Risk validation on buffered orders
        4. Execution engine processes valid orders
        5. Emit TradeEvents and RiskEvents
        """
        self.order_buffer.clear()

        # Emit market event
        market_event = MarketEvent(
            timestamp=candle.timestamp,
            symbol=candle.symbol.symbol if candle.symbol else "UNKNOWN",
            timeframe="1m",  # infer from context if needed
            open=float(candle.open),
            high=float(candle.high),
            low=float(candle.low),
            close=float(candle.close),
            volume=float(candle.volume),
            candle_id=str(candle.id),
        )
        await self.bus.emit(market_event)

        # Risk validation and execution
        if hasattr(self, "risk_handler") and hasattr(self, "execution_handler"):
            for order in self.order_buffer:
                # Run risk check
                risk_events = await self.risk_handler(order)
                for risk_event in risk_events:
                    await self.bus.emit(risk_event)

            # Execute remaining orders
            trades = await self.execution_handler(self.order_buffer, candle)
            for trade in trades:
                await self.bus.emit(trade)

    async def run(self, candles: Iterable[Candle]):
        """Run simulation over a sequence of candles.

        Args:
            candles: Iterable of Candle objects in chronological order
        """
        await self.bus.emit(Event(event_type="backtest_start", timestamp=datetime.utcnow()))

        for candle in candles:
            await self.process_candle(candle)

        await self.bus.emit(Event(event_type="backtest_end", timestamp=datetime.utcnow()))

    def get_event_log(self) -> List[Event]:
        """Return all events emitted during simulation."""
        return self.bus.get_event_log()

    def get_trades(self) -> List[TradeEvent]:
        """Extract all trade events from log."""
        return [e for e in self.bus.get_event_log() if isinstance(e, TradeEvent)]

    def get_rejections(self) -> List[RiskEvent]:
        """Extract all risk rejection events from log."""
        return [e for e in self.bus.get_event_log() if isinstance(e, RiskEvent)]
