from uuid import uuid4

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, func, CheckConstraint
from sqlalchemy.orm import relationship

from app.db.base import Base, GUID


class TradingAccount(Base):
    __tablename__ = "trading_accounts"

    id = Column(
        GUID(),
        primary_key=True,
        default=uuid4,
        index=True,
    )
    user_id = Column(
        GUID(),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    broker_name = Column(String(255), nullable=False, index=True)
    account_type = Column(
        String(50),
        nullable=False,
        index=True,
    )
    base_currency = Column(String(10), nullable=False, default="USD")
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        CheckConstraint(
            "account_type IN ('paper', 'live')",
            name="check_account_type",
        ),
    )

    user = relationship(
        "User",
        back_populates="trading_accounts",
        foreign_keys=[user_id],
    )

    portfolios = relationship(
        "Portfolio",
        back_populates="trading_account",
        cascade="all, delete-orphan",
    )

    orders = relationship(
        "Order",
        back_populates="trading_account",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<TradingAccount(id={self.id}, user_id={self.user_id}, broker={self.broker_name})>"
