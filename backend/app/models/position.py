from uuid import uuid4

from sqlalchemy import Column, String, DateTime, ForeignKey, Float, func, Index
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class Position(Base):
    __tablename__ = "positions"

    id = Column(GUID(), primary_key=True, default=uuid4, index=True)
    portfolio_id = Column(GUID(), ForeignKey("portfolios.id", ondelete="CASCADE"), nullable=False, index=True)
    symbol = Column(String(64), nullable=False, index=True)
    quantity = Column(Float, nullable=False, default=0.0)
    average_price = Column(Float, nullable=False, default=0.0)
    unrealized_pnl = Column(Float, nullable=False, default=0.0)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    portfolio = relationship("Portfolio", back_populates="positions")


Index("ix_positions_symbol", Position.symbol)
