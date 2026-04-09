from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum


class RiskLevel(str, Enum):
    """Risk assessment levels."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TradeAnalysis:
    """Analysis of a single trade."""

    symbol: str
    side: str
    quantity: float
    entry_price: float
    exit_price: Optional[float] = None
    pnl: float = 0.0
    pnl_pct: float = 0.0
    duration_bars: int = 0

    def is_winning(self) -> bool:
        """Check if trade was profitable."""
        return self.pnl > 0


@dataclass
class RiskAssessment:
    """Risk-related findings from backtest."""

    max_drawdown_pct: float
    drawdown_level: RiskLevel
    max_consecutive_losses: int
    overtrading_risk: str  # e.g., "HIGH: 150 trades in 100 bars"
    concentration_risk: Dict[str, float]  # symbol -> exposure %
    leverage_usage: Optional[str] = None

    def summary(self) -> str:
        """Return brief risk summary."""
        return f"Drawdown: {self.max_drawdown_pct:.1f}% ({self.drawdown_level.value}), Max Losses: {self.max_consecutive_losses}"


@dataclass
class PerformanceInsights:
    """Structured analysis of backtest performance."""

    total_return_pct: float
    win_rate_pct: float
    profit_factor: float
    sharpe_ratio: float

    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    risk_issues: List[str] = field(default_factory=list)
    improvements: List[str] = field(default_factory=list)

    risk_assessment: Optional[RiskAssessment] = None
    trade_analysis: List[TradeAnalysis] = field(default_factory=list)

    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "performance": {
                "total_return_pct": self.total_return_pct,
                "win_rate_pct": self.win_rate_pct,
                "profit_factor": self.profit_factor,
                "sharpe_ratio": self.sharpe_ratio,
            },
            "analysis": {
                "strengths": self.strengths,
                "weaknesses": self.weaknesses,
                "risk_issues": self.risk_issues,
                "improvements": self.improvements,
            },
            "risk_assessment": {
                "max_drawdown_pct": self.risk_assessment.max_drawdown_pct,
                "drawdown_level": self.risk_assessment.drawdown_level.value,
                "summary": self.risk_assessment.summary(),
            } if self.risk_assessment else None,
            "metadata": self.metadata,
        }
