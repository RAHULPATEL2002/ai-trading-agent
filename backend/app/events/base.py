from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class Event:
    """Base event class. All events inherit from this."""

    event_type: str
    timestamp: datetime
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class MarketEvent(Event):
    """Emitted when market data (candle) arrives."""

    symbol: str
    timeframe: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    candle_id: str = None

    def __init__(
        self, timestamp: datetime, symbol: str, timeframe: str, 
        open: float, high: float, low: float, close: float, volume: float,
        candle_id: str = None, metadata: dict = None
    ):
        super().__init__(event_type="market", timestamp=timestamp, metadata=metadata)
        self.symbol = symbol
        self.timeframe = timeframe
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
        self.candle_id = candle_id or str(timestamp)


@dataclass
class OrderEvent(Event):
    """Emitted when a strategy wants to place an order."""

    trading_account_id: str
    symbol: str
    side: str  # buy/sell
    order_type: str  # market/limit
    quantity: float
    price: float = None
    order_id: str = None

    def __init__(
        self, timestamp: datetime, trading_account_id: str, symbol: str,
        side: str, order_type: str, quantity: float, price: float = None,
        order_id: str = None, metadata: dict = None
    ):
        super().__init__(event_type="order", timestamp=timestamp, metadata=metadata)
        self.trading_account_id = trading_account_id
        self.symbol = symbol
        self.side = side
        self.order_type = order_type
        self.quantity = quantity
        self.price = price
        self.order_id = order_id or f"{symbol}_{side}_{timestamp.isoformat()}"


@dataclass
class TradeEvent(Event):
    """Emitted when an order is filled."""

    order_id: str
    symbol: str
    side: str
    quantity: float
    price: float
    trade_id: str = None

    def __init__(
        self, timestamp: datetime, order_id: str, symbol: str,
        side: str, quantity: float, price: float, trade_id: str = None, metadata: dict = None
    ):
        super().__init__(event_type="trade", timestamp=timestamp, metadata=metadata)
        self.order_id = order_id
        self.symbol = symbol
        self.side = side
        self.quantity = quantity
        self.price = price
        self.trade_id = trade_id or f"{order_id}_{timestamp.isoformat()}"


@dataclass
class RiskEvent(Event):
    """Emitted when risk engine rejects an order."""

    order_id: str
    symbol: str
    reasons: list  # list of rejection reasons

    def __init__(
        self, timestamp: datetime, order_id: str, symbol: str,
        reasons: list, metadata: dict = None
    ):
        super().__init__(event_type="risk", timestamp=timestamp, metadata=metadata)
        self.order_id = order_id
        self.symbol = symbol
        self.reasons = reasons
