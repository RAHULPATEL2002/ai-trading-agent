from uuid import uuid4

from sqlalchemy import Column, String, DateTime, ForeignKey, Float, func, Index
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class Trade(Base):
    __tablename__ = "trades"

    id = Column(GUID(), primary_key=True, default=uuid4, index=True)
    order_id = Column(GUID(), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    symbol = Column(String(64), nullable=False, index=True)
    side = Column(String(10), nullable=False)
    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    executed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)

    order = relationship("Order", back_populates="trades")


Index("ix_trades_symbol", Trade.symbol)
