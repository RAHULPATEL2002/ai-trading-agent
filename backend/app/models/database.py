"""SQLAlchemy ORM models for the trading platform."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Index, String, Text, func
from sqlalchemy.dialects.postgresql import ENUM, UUID
from sqlalchemy.orm import validates

from app.core.database import Base


class TimestampMixin:
    """Mixin for adding timestamp fields to models."""

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
        doc="Timestamp when record was created",
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        doc="Timestamp when record was last updated",
    )


class User(Base, TimestampMixin):
    """User model for authentication and authorization."""

    __tablename__ = "users"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        doc="Unique user identifier",
    )

    username = Column(
        String(128),
        unique=True,
        nullable=False,
        index=True,
        doc="Username for login",
    )

    email = Column(
        String(256),
        unique=True,
        nullable=False,
        index=True,
        doc="User email address",
    )

    hashed_password = Column(
        String(256),
        nullable=False,
        doc="Bcrypt hashed password",
    )

    is_active = Column(
        ENUM("active", "inactive", name="user_status"),
        default="active",
        nullable=False,
        index=True,
        doc="User account status",
    )

    is_superuser = Column(
        ENUM("true", "false", name="boolean_enum"),
        default="false",
        nullable=False,
        doc="Whether user has administrative privileges",
    )

    @validates("email")
    def validate_email(self, key, value):  # type: ignore
        """Validate email format."""
        if "@" not in value:
            raise ValueError("Invalid email format")
        return value.lower()

    def __repr__(self) -> str:
        """String representation of User."""
        return f"<User(username={self.username}, email={self.email})>"


class TradingSignal(Base, TimestampMixin):
    """Machine learning trading signals."""

    __tablename__ = "trading_signals"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        doc="Unique signal identifier",
    )

    symbol = Column(
        String(20),
        nullable=False,
        index=True,
        doc="Trading pair symbol (e.g., BTC/USD)",
    )

    signal_type = Column(
        ENUM("buy", "sell", "hold", name="signal_type_enum"),
        nullable=False,
        doc="Type of trading signal",
    )

    confidence = Column(
        Float,
        nullable=False,
        doc="Confidence score (0.0-1.0)",
    )

    predicted_price = Column(
        Float,
        nullable=True,
        doc="Predicted price target",
    )

    reasoning = Column(
        Text,
        nullable=True,
        doc="ML model reasoning or explanation",
    )

    model_version = Column(
        String(50),
        nullable=False,
        doc="Version of ML model that generated signal",
    )

    is_executed = Column(
        ENUM("true", "false", name="boolean_enum"),
        default="false",
        nullable=False,
        index=True,
        doc="Whether signal has been executed as order",
    )

    __table_args__ = (
        Index("ix_trading_signals_symbol_created", "symbol", "created_at"),
        Index("ix_trading_signals_is_executed", "is_executed"),
    )

    def __repr__(self) -> str:
        """String representation of TradingSignal."""
        return f"<TradingSignal(symbol={self.symbol}, type={self.signal_type}, confidence={self.confidence})>"


class Order(Base, TimestampMixin):
    """Trading orders executed by the system."""

    __tablename__ = "orders"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        doc="Unique order identifier",
    )

    symbol = Column(
        String(20),
        nullable=False,
        index=True,
        doc="Trading pair symbol (e.g., BTC/USD)",
    )

    order_type = Column(
        ENUM("buy", "sell", name="order_type_enum"),
        nullable=False,
        doc="Order side",
    )

    price = Column(
        Float,
        nullable=False,
        doc="Order price per unit",
    )

    quantity = Column(
        Float,
        nullable=False,
        doc="Order quantity",
    )

    status = Column(
        ENUM("pending", "filled", "partially_filled", "cancelled", name="order_status_enum"),
        default="pending",
        nullable=False,
        index=True,
        doc="Current order status",
    )

    filled_quantity = Column(
        Float,
        default=0.0,
        nullable=False,
        doc="Quantity that has been filled",
    )

    average_fill_price = Column(
        Float,
        nullable=True,
        doc="Average price at which quantity was filled",
    )

    exchange_order_id = Column(
        String(256),
        nullable=True,
        unique=True,
        doc="Order ID from exchange",
    )

    related_signal_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        doc="ID of related trading signal",
    )

    __table_args__ = (
        Index("ix_orders_symbol_created", "symbol", "created_at"),
        Index("ix_orders_status", "status"),
        Index("ix_orders_exchange_order_id", "exchange_order_id"),
    )

    def __repr__(self) -> str:
        """String representation of Order."""
        return f"<Order(symbol={self.symbol}, type={self.order_type}, status={self.status})>"


class Position(Base, TimestampMixin):
    """Open trading positions held by the platform."""

    __tablename__ = "positions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        doc="Unique position identifier",
    )

    symbol = Column(
        String(20),
        nullable=False,
        unique=True,
        index=True,
        doc="Trading pair symbol (e.g., BTC/USD)",
    )

    side = Column(
        ENUM("long", "short", name="position_side_enum"),
        nullable=False,
        doc="Position direction",
    )

    quantity = Column(
        Float,
        nullable=False,
        doc="Current quantity held",
    )

    entry_price = Column(
        Float,
        nullable=False,
        doc="Average entry price",
    )

    current_price = Column(
        Float,
        nullable=False,
        doc="Current market price",
    )

    unrealized_pnl = Column(
        Float,
        nullable=False,
        doc="Unrealized profit/loss",
    )

    stop_loss_price = Column(
        Float,
        nullable=True,
        doc="Stop loss price level",
    )

    take_profit_price = Column(
        Float,
        nullable=True,
        doc="Take profit price level",
    )

    __table_args__ = (Index("ix_positions_symbol", "symbol"),)

    def __repr__(self) -> str:
        """String representation of Position."""
        return f"<Position(symbol={self.symbol}, side={self.side}, quantity={self.quantity})>"


class RiskMetrics(Base, TimestampMixin):
    """System-wide risk management metrics."""

    __tablename__ = "risk_metrics"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        doc="Unique metric identifier",
    )

    total_equity = Column(
        Float,
        nullable=False,
        doc="Total account equity",
    )

    available_margin = Column(
        Float,
        nullable=False,
        doc="Available margin for trading",
    )

    used_margin = Column(
        Float,
        nullable=False,
        doc="Currently used margin",
    )

    margin_level = Column(
        Float,
        nullable=False,
        doc="Margin level percentage (used_margin / available_margin)",
    )

    max_position_size = Column(
        Float,
        nullable=False,
        doc="Maximum allowed position size",
    )

    portfolio_volatility = Column(
        Float,
        nullable=True,
        doc="Estimated portfolio volatility",
    )

    var_95 = Column(
        Float,
        nullable=True,
        doc="Value at Risk (95% confidence)",
    )

    leverage_ratio = Column(
        Float,
        default=1.0,
        nullable=False,
        doc="Current leverage ratio",
    )

    __table_args__ = (Index("ix_risk_metrics_created", "created_at"),)

    def __repr__(self) -> str:
        """String representation of RiskMetrics."""
        return f"<RiskMetrics(total_equity={self.total_equity}, margin_level={self.margin_level})>"


class BacktestRun(Base, TimestampMixin):
    """Backtesting execution records."""

    __tablename__ = "backtest_runs"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        doc="Unique backtest run identifier",
    )

    strategy_name = Column(
        String(128),
        nullable=False,
        index=True,
        doc="Name of the tested strategy",
    )

    start_date = Column(
        DateTime(timezone=True),
        nullable=False,
        doc="Backtest period start date",
    )

    end_date = Column(
        DateTime(timezone=True),
        nullable=False,
        doc="Backtest period end date",
    )

    initial_capital = Column(
        Float,
        nullable=False,
        doc="Starting capital for backtest",
    )

    final_capital = Column(
        Float,
        nullable=False,
        doc="Ending capital after backtest",
    )

    total_return = Column(
        Float,
        nullable=False,
        doc="Total return percentage",
    )

    sharpe_ratio = Column(
        Float,
        nullable=True,
        doc="Sharpe ratio of returns",
    )

    max_drawdown = Column(
        Float,
        nullable=True,
        doc="Maximum drawdown percentage",
    )

    win_rate = Column(
        Float,
        nullable=True,
        doc="Percentage of winning trades",
    )

    total_trades = Column(
        Float,
        default=0.0,
        nullable=False,
        doc="Total number of trades executed",
    )

    status = Column(
        ENUM("running", "completed", "failed", name="backtest_status_enum"),
        default="running",
        nullable=False,
        index=True,
        doc="Current status of backtest",
    )

    parameters = Column(
        Text,
        nullable=True,
        doc="JSON string of strategy parameters used",
    )

    __table_args__ = (
        Index("ix_backtest_runs_strategy_created", "strategy_name", "created_at"),
        Index("ix_backtest_runs_status", "status"),
    )

    def __repr__(self) -> str:
        """String representation of BacktestRun."""
        return f"<BacktestRun(strategy={self.strategy_name}, return={self.total_return}%)>"
