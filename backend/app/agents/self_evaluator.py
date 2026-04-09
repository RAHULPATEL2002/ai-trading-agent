from typing import Dict, Optional, List
from abc import ABC, abstractmethod
import numpy as np

from app.agents.analysis_models import (
    PerformanceInsights,
    RiskAssessment,
    RiskLevel,
    TradeAnalysis,
)


class Evaluator(ABC):
    """Abstract base for performance evaluators."""

    @abstractmethod
    async def evaluate(self, results, metrics: Dict) -> PerformanceInsights:
        """Evaluate backtest results.

        Args:
            results: BacktestResults instance
            metrics: Performance metrics dictionary

        Returns:
            PerformanceInsights with analysis
        """
        pass


class RuleBasedEvaluator(Evaluator):
    """Deterministic, rule-based performance evaluator."""

    async def evaluate(self, results, metrics: Dict) -> PerformanceInsights:
        """Analyze results using heuristic rules.

        Args:
            results: BacktestResults
            metrics: Performance metrics dict

        Returns:
            PerformanceInsights
        """
        insights = PerformanceInsights(
            total_return_pct=metrics.get("total_return_pct", 0.0),
            win_rate_pct=metrics.get("win_rate_pct", 0.0),
            profit_factor=metrics.get("profit_factor", 0.0),
            sharpe_ratio=metrics.get("sharpe_ratio", 0.0),
        )

        # Analyze strengths
        if metrics.get("total_return_pct", 0) > 10:
            insights.strengths.append("Strong positive returns (>10%)")
        if metrics.get("win_rate_pct", 0) > 55:
            insights.strengths.append("Above-average win rate (>55%)")
        if metrics.get("sharpe_ratio", 0) > 1.0:
            insights.strengths.append("Good risk-adjusted returns (Sharpe > 1.0)")
        if metrics.get("profit_factor", 0) > 1.5:
            insights.strengths.append("Strong profit factor (>1.5)")

        # Analyze weaknesses
        if metrics.get("total_return_pct", 0) < 0:
            insights.weaknesses.append("Negative returns (strategy underperforms buy-and-hold)")
        if metrics.get("win_rate_pct", 0) < 40:
            insights.weaknesses.append("Low win rate (<40%)")
        if metrics.get("profit_factor", 0) < 1.0:
            insights.weaknesses.append("Loss-making strategy (profit factor < 1.0)")
        if metrics.get("total_trades", 0) < 5:
            insights.weaknesses.append("Insufficient trades to assess strategy validity")

        # Risk assessment
        risk = self._assess_risk(results, metrics)
        insights.risk_assessment = risk

        if metrics.get("max_drawdown_pct", 0) > 20:
            insights.risk_issues.append(f"High drawdown: {metrics['max_drawdown_pct']:.1f}%")
        if metrics.get("drawdown_duration_max_days", 0) > 50:
            insights.risk_issues.append(
                f"Long drawdown recovery time: {metrics['drawdown_duration_max_days']} days"
            )
        if results.rejected_orders > results.total_trades * 0.3:
            insights.risk_issues.append(
                f"High order rejection rate: {results.rejected_orders / (results.total_trades + 1) * 100:.1f}%"
            )

        # Improvements
        insights.improvements.extend(self._suggest_improvements(insights, metrics))

        insights.metadata = {
            "evaluation_date": str(__import__("datetime").datetime.utcnow()),
            "total_trades": results.total_trades,
            "rejected_orders": results.rejected_orders,
            "volatility_pct": metrics.get("volatility_pct", 0.0),
        }

        return insights

    def _assess_risk(self, results, metrics: Dict) -> RiskAssessment:
        """Assess risk from results and metrics."""
        max_dd = metrics.get("max_drawdown_pct", 0.0)
        if max_dd > 30:
            dd_level = RiskLevel.CRITICAL
        elif max_dd > 20:
            dd_level = RiskLevel.HIGH
        elif max_dd > 10:
            dd_level = RiskLevel.MODERATE
        else:
            dd_level = RiskLevel.LOW

        # Count consecutive losses
        consecutive_losses = 0
        max_consecutive = 0
        for trade in results.trades:
            if trade.get("pnl", 0) < 0:
                consecutive_losses += 1
                max_consecutive = max(max_consecutive, consecutive_losses)
            else:
                consecutive_losses = 0

        overtrading_risk = "LOW"
        if results.total_trades > 100:
            overtrading_risk = "HIGH"
        elif results.total_trades > 50:
            overtrading_risk = "MODERATE"

        return RiskAssessment(
            max_drawdown_pct=max_dd,
            drawdown_level=dd_level,
            max_consecutive_losses=max_consecutive,
            overtrading_risk=overtrading_risk,
            concentration_risk={},  # Would need symbol-level analysis
        )

    def _suggest_improvements(self, insights: PerformanceInsights, metrics: Dict) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []

        if insights.profit_factor < 1.0:
            suggestions.append("Improve entry signals to increase win rate")
            suggestions.append("Implement stricter stop-losses to reduce average loss size")

        if insights.sharpe_ratio < 0.5:
            suggestions.append("Reduce volatility by diversifying across more symbols")
            suggestions.append("Use position sizing to smooth returns")

        if metrics.get("max_drawdown_pct", 0) > 20:
            suggestions.append("Implement dynamic position sizing based on recent volatility")
            suggestions.append("Add correlation filters to avoid overlapping trades")

        if insights.win_rate_pct > 60 and insights.total_return_pct < 5:
            suggestions.append("Increase position size or hold winners longer")

        if not suggestions:
            suggestions.append("Strategy performs acceptably; continue monitoring")

        return suggestions


class LLMEvaluator(Evaluator):
    """LLM-assisted performance evaluator (optional)."""

    def __init__(self, llm_client=None):
        """Initialize with optional LLM client."""
        self.llm_client = llm_client
        self.rule_based = RuleBasedEvaluator()

    async def evaluate(self, results, metrics: Dict) -> PerformanceInsights:
        """Evaluate using rules + optional LLM enhancement.

        Args:
            results: BacktestResults
            metrics: Performance metrics

        Returns:
            PerformanceInsights
        """
        # Start with rule-based analysis
        insights = await self.rule_based.evaluate(results, metrics)

        # Optionally enhance with LLM
        if self.llm_client:
            try:
                enhanced = await self._enhance_with_llm(insights, metrics)
                if enhanced:
                    insights = enhanced
            except Exception as e:
                print(f"LLM enhancement failed: {e}")

        return insights

    async def _enhance_with_llm(self, insights: PerformanceInsights, metrics: Dict) -> Optional[PerformanceInsights]:
        """Enhance analysis with LLM insights."""
        # Build summary prompt
        summary = f"""Performance Analysis:
Return: {insights.total_return_pct:.2f}%
Win Rate: {insights.win_rate_pct:.1f}%
Profit Factor: {insights.profit_factor:.2f}
Sharpe Ratio: {insights.sharpe_ratio:.2f}
Max Drawdown: {metrics.get('max_drawdown_pct', 0):.1f}%

Current Strengths: {', '.join(insights.strengths[:2])}
Current Weaknesses: {', '.join(insights.weaknesses[:2])}

Provide 2-3 more specific, actionable improvements not already listed."""

        try:
            response = await self.llm_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a trading strategy analyst."},
                    {"role": "user", "content": summary},
                ],
                temperature=0.0,
                max_tokens=200,
            )

            llm_text = response.choices[0].message.content
            # Parse response and add to improvements
            lines = [l.strip() for l in llm_text.split("\n") if l.strip()]
            insights.improvements.extend(lines[:3])

            return insights
        except Exception as e:
            print(f"LLM call failed: {e}")
            return None
