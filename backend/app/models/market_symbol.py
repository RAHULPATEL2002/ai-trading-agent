from uuid import uuid4

from sqlalchemy import Column, String, Boolean, DateTime, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class MarketSymbol(Base):
    __tablename__ = "market_symbols"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, index=True)
    symbol = Column(String(64), nullable=False)
    exchange = Column(String(64), nullable=False)
    asset_type = Column(String(32), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    candles = relationship("Candle", back_populates="symbol", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("symbol", "exchange", name="uq_market_symbol_exchange"),
    )

    def __repr__(self) -> str:
        return f"<MarketSymbol(symbol={self.symbol}, exchange={self.exchange})>"
