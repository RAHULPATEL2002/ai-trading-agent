from uuid import uuid4
from enum import Enum

from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    Float,
    Integer,
    func,
    Index,
)
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class SideEnum(str, Enum):
    BUY = "buy"
    SELL = "sell"


class OrderTypeEnum(str, Enum):
    MARKET = "market"
    LIMIT = "limit"


class OrderStatusEnum(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"


class Order(Base):
    __tablename__ = "orders"

    id = Column(GUID(), primary_key=True, default=uuid4, index=True)
    trading_account_id = Column(
        GUID(), ForeignKey("trading_accounts.id", ondelete="CASCADE"), nullable=False, index=True
    )
    symbol = Column(String(64), nullable=False, index=True)
    side = Column(String(10), nullable=False)
    order_type = Column(String(20), nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=True)
    status = Column(String(20), nullable=False, default=OrderStatusEnum.PENDING.value)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    trading_account = relationship("TradingAccount", back_populates="orders")
    trades = relationship("Trade", back_populates="order", cascade="all, delete-orphan")


Index("ix_orders_symbol", Order.symbol)
Index("ix_orders_trading_account_id", Order.trading_account_id)
