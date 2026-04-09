from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class RankingCriteria(str, Enum):
    """Criteria for ranking strategies."""

    SHARPE_RATIO = "sharpe_ratio"
    TOTAL_RETURN = "total_return"
    MAX_DRAWDOWN = "max_drawdown"
    PROFIT_FACTOR = "profit_factor"
    WIN_RATE = "win_rate"


@dataclass
class StrategyResult:
    """Result of a single strategy backtest."""

    strategy_name: str
    metrics: Dict  # All computed metrics
    total_trades: int
    rejected_orders: int
    sharpe_ratio: float
    total_return_pct: float
    max_drawdown_pct: float
    profit_factor: float
    win_rate_pct: float
    volatility_pct: float
    equity_curve: List[Dict] = field(default_factory=list)
    trades: List[Dict] = field(default_factory=list)

    ranking_score: Optional[float] = None
    rank: Optional[int] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "strategy_name": self.strategy_name,
            "metrics": self.metrics,
            "total_trades": self.total_trades,
            "rejected_orders": self.rejected_orders,
            "sharpe_ratio": self.sharpe_ratio,
            "total_return_pct": self.total_return_pct,
            "max_drawdown_pct": self.max_drawdown_pct,
            "profit_factor": self.profit_factor,
            "win_rate_pct": self.win_rate_pct,
            "volatility_pct": self.volatility_pct,
            "ranking_score": self.ranking_score,
            "rank": self.rank,
        }


@dataclass
class ComparisonResults:
    """Results of strategy comparison."""

    strategies_tested: int
    criteria: str
    results: List[StrategyResult] = field(default_factory=list)

    best_strategy: Optional[StrategyResult] = None
    worst_strategy: Optional[StrategyResult] = None

    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "strategies_tested": self.strategies_tested,
            "criteria": self.criteria,
            "best_strategy": self.best_strategy.to_dict() if self.best_strategy else None,
            "worst_strategy": self.worst_strategy.to_dict() if self.worst_strategy else None,
            "results": [r.to_dict() for r in self.results],
            "metadata": self.metadata,
        }

    def get_ranking_table(self) -> List[Dict]:
        """Get human-readable ranking table."""
        return [
            {
                "rank": r.rank,
                "strategy": r.strategy_name,
                "score": f"{r.ranking_score:.4f}",
                "return": f"{r.total_return_pct:.2f}%",
                "sharpe": f"{r.sharpe_ratio:.2f}",
                "max_dd": f"{r.max_drawdown_pct:.2f}%",
                "trades": r.total_trades,
            }
            for r in self.results
        ]
