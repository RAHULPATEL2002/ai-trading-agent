from typing import Dict, List, Optional
from collections import defaultdict
import os
import numpy as np

from app.strategies.base import Strategy
from app.events.base import MarketEvent, OrderEvent
from app.strategies.context import StrategyContext
from app.agents.prompts import SYSTEM_PROMPT, build_market_context_prompt
from app.agents.tools import parse_llm_response, should_execute_action


class LLMTradingAgent(Strategy):
    """LLM-based trading agent using an external language model.

    Sends market context to an LLM, receives trading recommendations,
    and emits OrderEvents based on the response.
    """

    def __init__(
        self,
        name: str = "llm_agent",
        llm_client=None,
        position_size: float = 100.0,
        confidence_threshold: float = 0.6,
        config: Optional[Dict] = None,
    ):
        """Initialize LLM trading agent.

        Args:
            name: Agent name
            llm_client: LLM client (e.g., OpenAI client). If None, uses a stub that returns HOLD.
            position_size: Fixed position size per trade
            confidence_threshold: Minimum confidence for executing BUY/SELL
            config: Additional configuration
        """
        cfg = config or {}
        cfg.setdefault("position_size", position_size)
        cfg.setdefault("confidence_threshold", confidence_threshold)
        super().__init__(name=name, config=cfg)

        self.llm_client = llm_client
        self.position_size = position_size
        self.confidence_threshold = confidence_threshold

        # Per-symbol state
        self.price_history: Dict[str, List[float]] = defaultdict(list)
        self.last_signal: Dict[str, str] = defaultdict(lambda: "HOLD")
        self.last_rationale: Dict[str, str] = defaultdict(str)

    async def on_start(self, context: StrategyContext):
        """Initialize agent context."""
        await super().on_start(context)
        self.price_history.clear()
        self.last_signal.clear()
        self.last_rationale.clear()

    async def on_market_event(self, event: MarketEvent) -> List[OrderEvent]:
        """Process market event via LLM.

        Args:
            event: MarketEvent

        Returns:
            List of OrderEvents (0-1 per call)
        """
        symbol = event.symbol
        close_price = event.close

        # Update price history
        self.price_history[symbol].append(close_price)
        if len(self.price_history[symbol]) > 20:
            self.price_history[symbol].pop(0)

        # Compute recent returns
        prices = self.price_history[symbol]
        if len(prices) < 2:
            return []

        price_array = np.array(prices)
        returns = np.diff(price_array) / price_array[:-1] * 100.0
        recent_returns = list(returns[-5:])
        while len(recent_returns) < 5:
            recent_returns.insert(0, 0.0)

        # Get current position and equity
        current_position = self.context.get_position(symbol)
        current_equity = self.context.current_equity
        peak_equity = self.context.starting_capital  # Approximate; would need tracking

        # Build market context prompt
        context_prompt = build_market_context_prompt(
            symbol=symbol,
            recent_returns=recent_returns,
            current_position=current_position,
            current_equity=current_equity,
            peak_equity=peak_equity,
            last_action=self.last_signal[symbol],
        )

        # Call LLM
        decision = await self._get_llm_decision(context_prompt)

        if decision is None:
            return []

        action = decision["action"]
        confidence = decision["confidence"]
        rationale = decision["rationale"]

        # Store rationale
        self.last_rationale[symbol] = rationale

        # Determine if we should execute
        if not should_execute_action(action, confidence, self.confidence_threshold):
            return []

        # Avoid redundant signals
        if action == self.last_signal[symbol]:
            return []

        # Create order
        orders = []
        if action == "BUY" and current_position <= 0:
            order = self._create_order(
                symbol=symbol,
                side="buy",
                quantity=self.position_size,
                order_type="market",
                timestamp=event.timestamp,
            )
            orders.append(order)
            self.last_signal[symbol] = "BUY"

        elif action == "SELL" and current_position >= 0:
            order = self._create_order(
                symbol=symbol,
                side="sell",
                quantity=self.position_size,
                order_type="market",
                timestamp=event.timestamp,
            )
            orders.append(order)
            self.last_signal[symbol] = "SELL"

        elif action == "HOLD":
            self.last_signal[symbol] = "HOLD"

        return orders

    async def _get_llm_decision(self, context_prompt: str) -> Optional[Dict]:
        """Get trading decision from LLM.

        Args:
            context_prompt: Market context prompt

        Returns:
            Parsed decision dict or None if error
        """
        if self.llm_client is None:
            # Fallback: HOLD on no client
            return {
                "action": "HOLD",
                "confidence": 0.0,
                "rationale": "No LLM client configured",
            }

        try:
            # Call LLM (assumes OpenAI-style API)
            response = await self._call_llm(context_prompt)
            if not response:
                return None

            # Parse response
            decision = parse_llm_response(response)
            return decision

        except Exception as e:
            print(f"Error calling LLM: {e}")
            return None

    async def _call_llm(self, user_prompt: str) -> Optional[str]:
        """Call the LLM and return response text.

        Args:
            user_prompt: User message

        Returns:
            Response text or None
        """
        if not self.llm_client:
            return None

        try:
            # Assume OpenAI-style client with async support
            if hasattr(self.llm_client, "chat"):
                # OpenAI client
                response = await self.llm_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.0,
                    max_tokens=200,
                )
                return response.choices[0].message.content

            elif callable(self.llm_client):
                # Assume it's a custom async function
                return await self.llm_client(SYSTEM_PROMPT, user_prompt)

            else:
                return None

        except Exception as e:
            print(f"LLM call failed: {e}")
            return None

    async def on_trade_event(self, trade_event):
        """Update on trade execution."""
        pass

    async def on_end(self, results):
        """Called at end of simulation."""
        # Could log agent rationales here if needed
        pass

    def get_rationale(self, symbol: str) -> str:
        """Get last rationale for a symbol."""
        return self.last_rationale.get(symbol, "")
