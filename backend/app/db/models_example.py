"""
Example of how to create SQLAlchemy models using the async base.

All models should inherit from Base which is imported from app.db.base
This ensures proper table creation and ORM functionality.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text
from sqlalchemy.orm import declared_attr

from app.db.base import Base


class TimestampMixin:
    """Mixin to add created_at and updated_at timestamp columns to models."""

    @declared_attr
    def created_at(cls):
        """Creation timestamp (automatically set on insert)."""
        return Column(
            DateTime,
            default=datetime.utcnow,
            nullable=False,
            index=True,
        )

    @declared_attr
    def updated_at(cls):
        """Last update timestamp (automatically updated on change)."""
        return Column(
            DateTime,
            default=datetime.utcnow,
            onupdate=datetime.utcnow,
            nullable=False,
            index=True,
        )


class User(Base, TimestampMixin):
    """
    User model example.
    
    Inherits from:
    - Base: SQLAlchemy declarative base
    - TimestampMixin: Adds created_at and updated_at columns
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username}, email={self.email})>"


class TradingSignal(Base, TimestampMixin):
    """
    Trading signal model example.
    
    Contains ML predictions and metadata.
    """

    __tablename__ = "trading_signals"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), nullable=False, index=True)
    signal_type = Column(String(20), nullable=False)  # buy, sell, hold
    confidence = Column(Float, nullable=False)
    predicted_price = Column(Float, nullable=True)
    reasoning = Column(Text, nullable=True)
    model_version = Column(String(50), nullable=False)
    is_executed = Column(Boolean, default=False, nullable=False, index=True)

    def __repr__(self) -> str:
        return f"<TradingSignal(id={self.id}, symbol={self.symbol}, type={self.signal_type})>"


# Example of how to use async sessions in route handlers:
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.db_dependencies import get_db
from app.db.models import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/")
async def list_users(db: AsyncSession = Depends(get_db)):
    '''
    List all users.
    
    The AsyncSession is injected by FastAPI's dependency injection system.
    It will be closed automatically after the endpoint returns.
    '''
    result = await db.execute(select(User))
    users = result.scalars().all()
    return users


@router.post("/")
async def create_user(username: str, email: str, db: AsyncSession = Depends(get_db)):
    '''
    Create a new user.
    '''
    user = User(
        username=username,
        email=email,
        hashed_password="hashed_pwd"  # Would normally hash password
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
"""
