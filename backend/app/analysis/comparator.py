from typing import List, Dict, Optional
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.analysis.models import StrategyResult, ComparisonResults, RankingCriteria
from app.backtesting.runner import BacktestRunner
from app.metrics.summary import compute_metrics
from app.strategies.base import Strategy


class StrategyComparator:
    """Compare multiple strategies on identical backtests."""

    def __init__(self, db: AsyncSession):
        """Initialize comparator.

        Args:
            db: AsyncSession for DB access during backtests
        """
        self.db = db

    async def compare(
        self,
        strategies: List[Strategy],
        portfolio_id,
        symbol: str,
        timeframe: str,
        start_date: datetime,
        end_date: datetime,
        starting_capital: float = 100000.0,
        criteria: RankingCriteria = RankingCriteria.SHARPE_RATIO,
    ) -> ComparisonResults:
        """Run identical backtests for all strategies and compare results.

        Args:
            strategies: List of Strategy instances to compare
            portfolio_id: Portfolio ID for backtests
            symbol: Trading symbol
            timeframe: Candle timeframe (e.g., "1h", "1d")
            start_date: Backtest start date
            end_date: Backtest end date
            starting_capital: Starting equity
            criteria: Ranking criteria

        Returns:
            ComparisonResults with ranked strategies
        """
        results = []

        # Run backtest for each strategy
        for strategy in strategies:
            try:
                result = await self._backtest_strategy(
                    strategy,
                    portfolio_id,
                    symbol,
                    timeframe,
                    start_date,
                    end_date,
                    starting_capital,
                )
                results.append(result)
            except Exception as e:
                print(f"Backtest failed for {strategy.name}: {e}")
                # Continue with other strategies

        # Rank results
        ranked = self._rank_results(results, criteria)

        # Build comparison results
        comparison = ComparisonResults(
            strategies_tested=len(strategies),
            criteria=criteria.value,
            results=ranked,
            best_strategy=ranked[0] if ranked else None,
            worst_strategy=ranked[-1] if ranked else None,
        )

        comparison.metadata = {
            "comparison_date": str(datetime.utcnow()),
            "symbol": symbol,
            "timeframe": timeframe,
            "start_date": str(start_date),
            "end_date": str(end_date),
            "starting_capital": starting_capital,
        }

        return comparison

    async def _backtest_strategy(
        self,
        strategy: Strategy,
        portfolio_id,
        symbol: str,
        timeframe: str,
        start_date: datetime,
        end_date: datetime,
        starting_capital: float,
    ) -> StrategyResult:
        """Run a single backtest for a strategy.

        Args:
            strategy: Strategy to backtest
            portfolio_id: Portfolio ID
            symbol: Trading symbol
            timeframe: Candle timeframe
            start_date: Start date
            end_date: End date
            starting_capital: Starting equity

        Returns:
            StrategyResult
        """
        # Create runner and execute
        runner = BacktestRunner(
            db=self.db,
            portfolio_id=portfolio_id,
            symbol=symbol,
            timeframe=timeframe,
            start_date=start_date,
            end_date=end_date,
            starting_capital=starting_capital,
        )

        backtest_results = await runner.run()

        # Compute metrics
        metrics = compute_metrics(backtest_results, risk_free_rate_pct=0.0)

        # Build strategy result
        strategy_result = StrategyResult(
            strategy_name=strategy.name,
            metrics=metrics,
            total_trades=backtest_results.total_trades,
            rejected_orders=backtest_results.rejected_orders,
            sharpe_ratio=metrics.get("sharpe_ratio", 0.0),
            total_return_pct=metrics.get("total_return_pct", 0.0),
            max_drawdown_pct=metrics.get("max_drawdown_pct", 0.0),
            profit_factor=metrics.get("profit_factor", 0.0),
            win_rate_pct=metrics.get("win_rate_pct", 0.0),
            volatility_pct=metrics.get("volatility_pct", 0.0),
            equity_curve=backtest_results.equity_curve,
            trades=backtest_results.trades,
        )

        return strategy_result

    def _rank_results(self, results: List[StrategyResult], criteria: RankingCriteria) -> List[StrategyResult]:
        """Rank results by specified criteria.

        Args:
            results: List of StrategyResult
            criteria: Ranking criteria

        Returns:
            Sorted list with rank assigned
        """
        if not results:
            return []

        # Determine sort key and direction
        if criteria == RankingCriteria.SHARPE_RATIO:
            key = lambda r: r.sharpe_ratio
            reverse = True  # Higher is better
        elif criteria == RankingCriteria.TOTAL_RETURN:
            key = lambda r: r.total_return_pct
            reverse = True
        elif criteria == RankingCriteria.MAX_DRAWDOWN:
            key = lambda r: -r.max_drawdown_pct  # Lower drawdown is better
            reverse = True
        elif criteria == RankingCriteria.PROFIT_FACTOR:
            key = lambda r: r.profit_factor
            reverse = True
        elif criteria == RankingCriteria.WIN_RATE:
            key = lambda r: r.win_rate_pct
            reverse = True
        else:
            key = lambda r: r.sharpe_ratio
            reverse = True

        # Sort and assign ranks
        sorted_results = sorted(results, key=key, reverse=reverse)
        for rank, result in enumerate(sorted_results, 1):
            result.ranking_score = key(result)
            result.rank = rank

        return sorted_results

    async def compare_with_evaluation(
        self,
        strategies: List[Strategy],
        portfolio_id,
        symbol: str,
        timeframe: str,
        start_date: datetime,
        end_date: datetime,
        starting_capital: float = 100000.0,
        criteria: RankingCriteria = RankingCriteria.SHARPE_RATIO,
        evaluator=None,
    ) -> ComparisonResults:
        """Compare strategies and optionally include evaluations.

        Args:
            strategies: List of strategies
            portfolio_id: Portfolio ID
            symbol: Trading symbol
            timeframe: Timeframe
            start_date: Start date
            end_date: End date
            starting_capital: Starting equity
            criteria: Ranking criteria
            evaluator: Optional evaluator for insights

        Returns:
            ComparisonResults with evaluations
        """
        comparison = await self.compare(
            strategies,
            portfolio_id,
            symbol,
            timeframe,
            start_date,
            end_date,
            starting_capital,
            criteria,
        )

        # Optionally add evaluations
        if evaluator:
            for result in comparison.results:
                try:
                    insights = await evaluator.evaluate(
                        type("Results", (), {
                            "starting_capital": starting_capital,
                            "ending_equity": starting_capital + (starting_capital * result.total_return_pct / 100),
                            "total_trades": result.total_trades,
                            "rejected_orders": result.rejected_orders,
                            "equity_curve": result.equity_curve,
                            "trades": result.trades,
                        })(),
                        result.metrics,
                    )
                    result.evaluation = insights
                except Exception as e:
                    print(f"Evaluation failed for {result.strategy_name}: {e}")

        return comparison
