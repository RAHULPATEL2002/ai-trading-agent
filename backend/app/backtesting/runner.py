from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.backtesting.engine import run_backtest
from app.backtesting.results import BacktestResults
from app.backtesting.context import BacktestContext


class BacktestRunner:
    """High-level backtest runner for cleaner API."""

    def __init__(
        self,
        db: AsyncSession,
        portfolio_id: UUID,
        symbol: str,
        timeframe: str,
        start_date: datetime,
        end_date: datetime,
        starting_capital: float,
    ):
        self.db = db
        self.portfolio_id = portfolio_id
        self.symbol = symbol
        self.timeframe = timeframe
        self.start_date = start_date
        self.end_date = end_date
        self.starting_capital = starting_capital
        self.context: BacktestContext | None = None

    async def run(self) -> BacktestResults:
        """Execute backtest and return results."""
        self.context = await run_backtest(
            self.db,
            self.portfolio_id,
            self.symbol,
            self.timeframe,
            self.start_date,
            self.end_date,
            self.starting_capital,
        )
        return BacktestResults.from_context(self.context)

    def get_context(self) -> BacktestContext | None:
        """Get raw context if backtest has run."""
        return self.context
