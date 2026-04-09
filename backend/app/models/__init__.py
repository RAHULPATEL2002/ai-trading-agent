"""Models package initialization."""

from app.models.user import User, Role
from app.models.user_role import UserRole
from app.models.trading_account import TradingAccount
from app.models.database import (
    BacktestRun,
    Order,
    Position,
    RiskMetrics,
    TimestampMixin,
    TradingSignal,
)
from app.models.schemas import (
    BaseSchema,
    ErrorResponse,
    PaginationParams,
)
from app.models.trading import (
    BacktestRunSchema,
    OrderCreateRequest,
    OrderSchema,
    PositionCreateRequest,
    PositionSchema,
    RiskMetricsSchema,
    TradingSignalCreateRequest,
    TradingSignalSchema,
)

__all__ = [
    # Schemas
    "BaseSchema",
    "PaginationParams",
    "ErrorResponse",
    # User Models
    "User",
    "Role",
    "UserRole",
    "TradingAccount",
    # Legacy Database Models
    "TimestampMixin",
    "TradingSignal",
    "Order",
    "Position",
    "RiskMetrics",
    "BacktestRun",
    # Trading Schemas
    "OrderSchema",
    "OrderCreateRequest",
    "PositionSchema",
    "PositionCreateRequest",
    "TradingSignalSchema",
    "TradingSignalCreateRequest",
    "RiskMetricsSchema",
    "BacktestRunSchema",
]
