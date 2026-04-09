from uuid import uuid4

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    String,
    ForeignKey,
    func,
    Index,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import relationship

from app.db.base import Base


class Candle(Base):
    __tablename__ = "candles"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4, index=True)
    symbol_id = Column(PostgresUUID(as_uuid=True), ForeignKey("market_symbols.id", ondelete="CASCADE"), nullable=False, index=True)
    timeframe = Column(String(16), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)

    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    symbol = relationship("MarketSymbol", back_populates="candles")

    __table_args__ = (
        UniqueConstraint("symbol_id", "timeframe", "timestamp", name="uq_candle_symbol_timeframe_timestamp"),
        Index("ix_candles_symbol_timeframe_timestamp", "symbol_id", "timeframe", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Candle(symbol_id={self.symbol_id}, timeframe={self.timeframe}, timestamp={self.timestamp})>"
