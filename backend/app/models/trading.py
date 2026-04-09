"""Pydantic schemas for trading API endpoints."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.schemas import BaseSchema


class OrderSchema(BaseSchema):
    """Schema for trading orders."""

    id: Optional[UUID] = Field(None, description="Unique order identifier")
    symbol: str = Field(..., min_length=1, description="Trading pair symbol (e.g., BTC/USD)")
    order_type: str = Field(
        ..., description="Order side - 'buy' or 'sell'"
    )
    price: float = Field(..., gt=0, description="Order price per unit")
    quantity: float = Field(..., gt=0, description="Order quantity")
    status: str = Field(
        default="pending",
        description="Current order status: pending, filled, partially_filled, cancelled",
    )
    filled_quantity: Optional[float] = Field(
        default=0.0, description="Quantity that has been filled"
    )
    average_fill_price: Optional[float] = Field(None, description="Average fill price")
    exchange_order_id: Optional[str] = Field(None, description="Exchange order ID")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "BTC/USD",
                "order_type": "buy",
                "price": 45000.0,
                "quantity": 0.5,
                "status": "pending",
            }
        }


class OrderCreateRequest(BaseModel):
    """Request schema for creating orders."""

    symbol: str = Field(..., min_length=1, description="Trading pair symbol")
    order_type: str = Field(..., description="'buy' or 'sell'")
    price: float = Field(..., gt=0, description="Price per unit")
    quantity: float = Field(..., gt=0, description="Quantity to order")
    related_signal_id: Optional[UUID] = Field(
        None, description="Related trading signal ID"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "BTC/USD",
                "order_type": "buy",
                "price": 45000.0,
                "quantity": 0.5,
                "related_signal_id": None,
            }
        }


class PositionSchema(BaseSchema):
    """Schema for trading positions."""

    id: Optional[UUID] = Field(None, description="Unique position identifier")
    symbol: str = Field(..., description="Trading pair symbol")
    side: str = Field(..., description="Position direction - 'long' or 'short'")
    quantity: float = Field(..., ge=0, description="Current quantity held")
    entry_price: float = Field(..., gt=0, description="Average entry price")
    current_price: float = Field(..., gt=0, description="Current market price")
    unrealized_pnl: float = Field(default=0.0, description="Unrealized profit/loss")
    stop_loss_price: Optional[float] = Field(None, description="Stop loss price")
    take_profit_price: Optional[float] = Field(None, description="Take profit price")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "ETH/USD",
                "side": "long",
                "quantity": 10.0,
                "entry_price": 2500.0,
                "current_price": 2600.0,
                "unrealized_pnl": 1000.0,
            }
        }


class PositionCreateRequest(BaseModel):
    """Request schema for creating positions."""

    symbol: str = Field(..., min_length=1, description="Trading pair symbol")
    side: str = Field(..., description="'long' or 'short'")
    quantity: float = Field(..., gt=0, description="Quantity to hold")
    entry_price: float = Field(..., gt=0, description="Entry price")
    current_price: float = Field(..., gt=0, description="Current market price")
    stop_loss_price: Optional[float] = Field(None, description="Stop loss price")
    take_profit_price: Optional[float] = Field(None, description="Take profit price")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "ETH/USD",
                "side": "long",
                "quantity": 10.0,
                "entry_price": 2500.0,
                "current_price": 2600.0,
                "stop_loss_price": 2400.0,
                "take_profit_price": 2800.0,
            }
        }


class TradingSignalSchema(BaseSchema):
    """Schema for trading signals."""

    id: Optional[UUID] = Field(None, description="Unique signal identifier")
    symbol: str = Field(..., description="Trading pair symbol")
    signal_type: str = Field(..., description="Signal type: 'buy', 'sell', or 'hold'")
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0-1.0)"
    )
    predicted_price: Optional[float] = Field(None, description="Predicted price target")
    reasoning: Optional[str] = Field(None, description="ML model reasoning")
    model_version: str = Field(..., description="Version of ML model")
    is_executed: bool = Field(default=False, description="Whether signal was executed")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "BTC/USD",
                "signal_type": "buy",
                "confidence": 0.85,
                "predicted_price": 47000.0,
                "reasoning": "Strong technical indicators converging",
                "model_version": "v2.1.0",
            }
        }


class TradingSignalCreateRequest(BaseModel):
    """Request schema for creating trading signals."""

    symbol: str = Field(..., min_length=1, description="Trading pair symbol")
    signal_type: str = Field(..., description="'buy', 'sell', or 'hold'")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence (0.0-1.0)")
    predicted_price: Optional[float] = Field(None, description="Predicted price")
    reasoning: Optional[str] = Field(None, description="Model explanation")
    model_version: str = Field(..., description="ML model version")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "BTC/USD",
                "signal_type": "buy",
                "confidence": 0.85,
                "predicted_price": 47000.0,
                "reasoning": "Technical analysis shows bullish pattern",
                "model_version": "v2.1.0",
            }
        }


class RiskMetricsSchema(BaseSchema):
    """Schema for risk metrics."""

    id: Optional[UUID] = Field(None, description="Unique metric identifier")
    total_equity: float = Field(..., description="Total account equity")
    available_margin: float = Field(..., description="Available margin")
    used_margin: float = Field(..., description="Used margin")
    margin_level: float = Field(..., description="Margin level percentage")
    max_position_size: float = Field(..., description="Maximum position size")
    portfolio_volatility: Optional[float] = Field(None, description="Portfolio volatility")
    var_95: Optional[float] = Field(None, description="Value at Risk (95%)")
    leverage_ratio: float = Field(default=1.0, description="Current leverage")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "total_equity": 100000.0,
                "available_margin": 75000.0,
                "used_margin": 25000.0,
                "margin_level": 33.3,
                "max_position_size": 50000.0,
                "leverage_ratio": 1.5,
            }
        }


class BacktestRunSchema(BaseSchema):
    """Schema for backtest runs."""

    id: Optional[UUID] = Field(None, description="Unique backtest identifier")
    strategy_name: str = Field(..., description="Name of tested strategy")
    start_date: datetime = Field(..., description="Backtest start date")
    end_date: datetime = Field(..., description="Backtest end date")
    initial_capital: float = Field(..., gt=0, description="Starting capital")
    final_capital: float = Field(..., gt=0, description="Ending capital")
    total_return: float = Field(..., description="Total return percentage")
    sharpe_ratio: Optional[float] = Field(None, description="Sharpe ratio")
    max_drawdown: Optional[float] = Field(None, description="Maximum drawdown")
    win_rate: Optional[float] = Field(None, description="Win rate percentage")
    total_trades: int = Field(default=0, description="Total trades executed")
    status: str = Field(default="running", description="Status: running, completed, failed")
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "strategy_name": "MovingAverageCrossover",
                "initial_capital": 10000.0,
                "final_capital": 15000.0,
                "total_return": 50.0,
                "sharpe_ratio": 1.5,
                "max_drawdown": 10.0,
                "win_rate": 65.0,
                "total_trades": 100,
            }
        }
