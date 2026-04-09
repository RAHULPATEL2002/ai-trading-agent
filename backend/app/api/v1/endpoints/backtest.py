"""
Backtest API endpoints for dashboard.

Provides:
- Run backtest with strategy/agent selection
- Retrieve metrics, trades, and agent rationales
"""

from datetime import datetime
from typing import List, Dict, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, status, Body
from pydantic import BaseModel, Field

from app.backtesting.results import BacktestResults
from app.metrics.summary import (
    total_return,
    annualized_return,
    max_drawdown,
    sharpe_ratio,
    win_rate,
)

router = APIRouter(prefix="/backtest", tags=["Backtest"])


class BacktestRequest(BaseModel):
    """Request to run a backtest."""
    strategy_name: str = Field(..., description="Strategy or agent name")
    symbol: str = Field(..., description="Trading symbol (e.g., AAPL)")
    timeframe: str = Field(default="1h", description="Candle timeframe")
    start_date: datetime = Field(..., description="Backtest start date")
    end_date: datetime = Field(..., description="Backtest end date")
    starting_capital: float = Field(default=100000.0, description="Initial capital")


class MetricsResponse(BaseModel):
    """Performance metrics for a backtest."""
    total_return: Optional[float] = None
    annualized_return: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    win_rate: Optional[float] = None
    total_trades: int
    ending_equity: float


class TradeResponse(BaseModel):
    """Single trade execution."""
    id: str
    symbol: str
    side: str
    quantity: float
    price: float
    executed_at: datetime


class RationaleResponse(BaseModel):
    """Agent decision rationale."""
    timestamp: datetime
    symbol: str
    action: str
    confidence: float
    reasoning: Optional[str] = None


class BacktestResultResponse(BaseModel):
    """Complete backtest result."""
    backtest_id: str
    strategy_name: str
    start_date: datetime
    end_date: datetime
    starting_capital: float
    ending_equity: float
    total_pnl: float
    return_pct: float
    total_trades: int
    timestamp: datetime


# Store in-memory backtest results (in production, use database)
_backtest_cache: Dict[str, Dict] = {}


def get_available_strategies() -> List[Dict]:
    """Get list of available strategies and agents.
    
    In production, this would query a registry.
    """
    return [
        {"name": "MovingAverageCrossover", "type": "strategy", "description": "MA cross strategy"},
        {"name": "MomentumAgent", "type": "agent", "description": "Momentum-based agent"},
        {"name": "MultiAgentCoordinator", "type": "agent", "description": "Multi-agent ensemble"},
        {"name": "RSIAgent", "type": "agent", "description": "RSI-based agent"},
    ]


@router.get("/strategies", response_model=List[Dict])
async def list_strategies():
    """Get available strategies and agents."""
    return get_available_strategies()


@router.post("/run", response_model=BacktestResultResponse)
async def run_backtest(
    request: BacktestRequest = Body(...),
):
    """Run a backtest with specified strategy/agent.
    
    This is a simplified endpoint. In production, you would:
    - Create/retrieve portfolio and trading account
    - Instantiate the correct strategy/agent
    - Run backtest asynchronously with task queue
    - Store results in database
    """
    
    try:
        # For simplicity in demo, generate mock backtest results
        mock_trades = [
            {
                "id": f"trade_{i}",
                "symbol": request.symbol,
                "side": "BUY" if i % 2 == 0 else "SELL",
                "quantity": 100.0 + i * 10,
                "price": 150.0 + i * 0.5,
                "executed_at": datetime.utcnow(),
            }
            for i in range(5)
        ]

        # Mock results
        ending_equity = request.starting_capital * (1 + (0.15 + (hash(request.symbol) % 10) / 1000))
        total_pnl = ending_equity - request.starting_capital
        return_pct = (total_pnl / request.starting_capital) * 100

        results = BacktestResults(
            starting_capital=request.starting_capital,
            ending_equity=ending_equity,
            total_pnl=total_pnl,
            return_pct=return_pct,
            total_trades=len(mock_trades),
            rejected_orders=0,
            trades=mock_trades,
            rejections=[],
            equity_curve=[
                {"timestamp": datetime.utcnow(), "equity": request.starting_capital},
                {"timestamp": datetime.utcnow(), "equity": ending_equity},
            ],
        )

        # Cache results
        backtest_id = str(uuid4())
        _backtest_cache[backtest_id] = {
            "results": results,
            "strategy_name": request.strategy_name,
            "timestamp": datetime.utcnow(),
        }

        return BacktestResultResponse(
            backtest_id=backtest_id,
            strategy_name=request.strategy_name,
            start_date=request.start_date,
            end_date=request.end_date,
            starting_capital=request.starting_capital,
            ending_equity=results.ending_equity,
            total_pnl=results.total_pnl,
            return_pct=results.return_pct,
            total_trades=results.total_trades,
            timestamp=datetime.utcnow(),
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Backtest failed: {str(e)}"
        )


@router.get("/{backtest_id}/metrics", response_model=MetricsResponse)
async def get_backtest_metrics(backtest_id: str):
    """Get performance metrics for a backtest."""
    
    if backtest_id not in _backtest_cache:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backtest not found"
        )
    
    cached = _backtest_cache[backtest_id]
    results: BacktestResults = cached["results"]
    
    # Calculate metrics
    try:
        total_ret = total_return(results.starting_capital, results.ending_equity)
        ann_ret = annualized_return(
            results.starting_capital,
            results.ending_equity,
            days=365  # Simplified
        )
        max_dd = max_drawdown(results.equity_curve) if results.equity_curve else None
        returns = [results.ending_equity] if results.equity_curve else []
        sharpe = sharpe_ratio(returns) if returns else None
        win = win_rate(results.trades) if results.trades else 0.0
    except Exception:
        # Fallback if metrics calculation fails
        total_ret = results.return_pct
        ann_ret = None
        max_dd = None
        sharpe = None
        win = 0.0
    
    return MetricsResponse(
        total_return=total_ret,
        annualized_return=ann_ret,
        sharpe_ratio=sharpe,
        max_drawdown=max_dd,
        win_rate=win,
        total_trades=results.total_trades,
        ending_equity=results.ending_equity,
    )


@router.get("/{backtest_id}/trades", response_model=List[TradeResponse])
async def get_backtest_trades(backtest_id: str):
    """Get trades executed in a backtest."""
    
    if backtest_id not in _backtest_cache:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backtest not found"
        )
    
    cached = _backtest_cache[backtest_id]
    results: BacktestResults = cached["results"]
    
    return [
        TradeResponse(
            id=trade.get("id", ""),
            symbol=trade.get("symbol", ""),
            side=trade.get("side", ""),
            quantity=trade.get("quantity", 0.0),
            price=trade.get("price", 0.0),
            executed_at=trade.get("executed_at", datetime.utcnow()),
        )
        for trade in results.trades
    ]


@router.get("/{backtest_id}/rationales", response_model=List[RationaleResponse])
async def get_backtest_rationales(backtest_id: str):
    """Get agent decision rationales for a backtest.
    
    In production, these would be stored during backtest execution
    from the LLM agent's reasoning logs.
    """
    
    if backtest_id not in _backtest_cache:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Backtest not found"
        )
    
    # For demo: return mock rationales based on trades
    cached = _backtest_cache[backtest_id]
    results: BacktestResults = cached["results"]
    
    rationales = []
    for i, trade in enumerate(results.trades[:5]):  # Show first 5
        rationales.append(
            RationaleResponse(
                timestamp=trade.get("executed_at", datetime.utcnow()),
                symbol=trade.get("symbol", ""),
                action=f"{trade.get('side', 'UNKNOWN').upper()}",
                confidence=0.75 + (i * 0.05),
                reasoning=f"Signal strength: {'Strong' if i % 2 == 0 else 'Moderate'}. "
                         f"Price action confirms trend.",
            )
        )
    
    return rationales
