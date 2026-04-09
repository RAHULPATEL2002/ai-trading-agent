from enum import Enum


class EventType(str, Enum):
    """All event types in the system."""

    MARKET = "market"
    ORDER = "order"
    TRADE = "trade"
    RISK = "risk"
    FILL = "fill"  # explicit execution acknowledgment
    EXECUTION_START = "execution_start"
    EXECUTION_END = "execution_end"
    BACKTEST_START = "backtest_start"
    BACKTEST_END = "backtest_end"
