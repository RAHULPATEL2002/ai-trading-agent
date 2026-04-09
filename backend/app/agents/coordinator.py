from typing import List, Dict, Optional
from collections import defaultdict

from app.strategies.base import Strategy
from app.events.base import MarketEvent, OrderEvent
from app.strategies.context import StrategyContext
from app.agents.policies import ResolutionPolicy, MajorityPolicy


class MultiAgentCoordinator(Strategy):
    """Multi-agent coordinator that aggregates decisions from multiple strategies.

    Acts as a Strategy itself, but delegates to sub-agents and resolves their
    decisions using a configurable policy.
    """

    def __init__(
        self,
        agents: List[Strategy],
        policy: Optional[ResolutionPolicy] = None,
        name: str = "coordinator",
        position_size: float = 100.0,
        config: Optional[Dict] = None,
    ):
        """Initialize multi-agent coordinator.

        Args:
            agents: List of Strategy instances to coordinate
            policy: ResolutionPolicy for resolving conflicts (default: MajorityPolicy)
            name: Coordinator name
            position_size: Fixed position size for emitted orders
            config: Additional configuration
        """
        cfg = config or {}
        cfg.setdefault("position_size", position_size)
        super().__init__(name=name, config=cfg)

        self.agents = agents
        self.policy = policy or MajorityPolicy()
        self.position_size = position_size

        # Per-symbol decision logs
        self.decision_logs: Dict[str, List[Dict]] = defaultdict(list)
        # Per-symbol last action
        self.last_action: Dict[str, str] = defaultdict(lambda: "HOLD")

    async def on_start(self, context: StrategyContext):
        """Initialize coordinator and all agents."""
        await super().on_start(context)

        # Initialize all sub-agents
        for agent in self.agents:
            await agent.on_start(context)

        self.decision_logs.clear()
        self.last_action.clear()

    async def on_market_event(self, event: MarketEvent) -> List[OrderEvent]:
        """Collect decisions from all agents and emit coordinated order.

        Args:
            event: MarketEvent

        Returns:
            List with single coordinated OrderEvent (or empty if HOLD)
        """
        symbol = event.symbol
        decisions = []

        # Collect decisions from all agents (sequentially)
        for agent in self.agents:
            agent_orders = await agent.on_market_event(event)

            # Extract action from orders (if any) or assume HOLD
            action = "HOLD"
            confidence = 0.0

            if agent_orders:
                # Agent proposed an order, extract action
                order = agent_orders[0]
                action = order.side.upper()  # BUY or SELL
                confidence = 0.6  # Default confidence for non-LLM agents

            # Special handling for LLM agents with confidence
            if hasattr(agent, "last_signal"):
                action = agent.last_signal.get(symbol, "HOLD")
            if hasattr(agent, "llm_client") and agent.llm_client:
                # LLM agent; try to get confidence from last response
                confidence = getattr(agent, "_last_confidence", 0.6)

            decisions.append({
                "agent": agent.name,
                "action": action,
                "confidence": confidence,
            })

        # Log individual decisions
        self.decision_logs[symbol].append({
            "timestamp": event.timestamp,
            "decisions": decisions,
        })

        # Apply policy to resolve
        resolved = await self.policy.resolve(decisions)
        if resolved is None:
            return []

        final_action = resolved["action"]
        final_confidence = resolved.get("confidence", 0.0)

        # Avoid redundant signals
        if final_action == self.last_action[symbol]:
            return []

        # Emit order if action is BUY or SELL
        orders = []
        if final_action == "BUY":
            order = self._create_order(
                symbol=symbol,
                side="buy",
                quantity=self.position_size,
                order_type="market",
                timestamp=event.timestamp,
            )
            orders.append(order)
            self.last_action[symbol] = "BUY"

        elif final_action == "SELL":
            order = self._create_order(
                symbol=symbol,
                side="sell",
                quantity=self.position_size,
                order_type="market",
                timestamp=event.timestamp,
            )
            orders.append(order)
            self.last_action[symbol] = "SELL"

        elif final_action == "HOLD":
            self.last_action[symbol] = "HOLD"

        return orders

    async def on_trade_event(self, trade_event):
        """Propagate trade events to all agents."""
        for agent in self.agents:
            await agent.on_trade_event(trade_event)

    async def on_risk_event(self, risk_event):
        """Propagate risk events to all agents."""
        for agent in self.agents:
            await agent.on_risk_event(risk_event)

    async def on_end(self, results):
        """Propagate end events to all agents."""
        for agent in self.agents:
            await agent.on_end(results)

    def get_decision_log(self, symbol: str) -> List[Dict]:
        """Get all decisions for a symbol."""
        return self.decision_logs.get(symbol, [])

    def get_all_decision_logs(self) -> Dict[str, List[Dict]]:
        """Get all decision logs for all symbols."""
        return dict(self.decision_logs)
