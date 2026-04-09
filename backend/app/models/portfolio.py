from uuid import uuid4
from typing import Optional

from sqlalchemy import Column, String, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(
        GUID(),
        primary_key=True,
        default=uuid4,
        index=True,
    )
    trading_account_id = Column(
        GUID(),
        ForeignKey("trading_accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = Column(String(255), nullable=False)
    base_currency = Column(String(10), nullable=False, default="USD")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    trading_account = relationship("TradingAccount", back_populates="portfolios")
    positions = relationship("Position", back_populates="portfolio", cascade="all, delete-orphan")


Index("ix_portfolios_trading_account_id", Portfolio.trading_account_id)
