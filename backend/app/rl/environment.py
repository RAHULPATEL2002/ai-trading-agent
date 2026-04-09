from typing import Tuple, Optional, List
from collections import defaultdict
import numpy as np

from app.rl.spaces import Action, ActionSpace, ObservationSpace
from app.rl.utils import compute_returns, clip_action


class TradingEnvironment:
    """Gym-style RL environment for trading.

    Wraps the backtesting infrastructure to provide a standard RL interface.
    Agent observes price history and portfolio state, takes actions (buy/sell/hold),
    and receives rewards based on portfolio changes.
    """

    def __init__(
        self,
        candles: List,
        starting_capital: float = 100000.0,
        max_drawdown_pct: float = 0.20,
        position_size: float = 100.0,
        feature_window: int = 5,
    ):
        """Initialize trading environment.

        Args:
            candles: List of Candle objects in chronological order
            starting_capital: Starting portfolio equity
            max_drawdown_pct: Max drawdown before episode termination
            position_size: Fixed position size for each trade
            feature_window: Number of recent returns in observation
        """
        self.candles = candles
        self.starting_capital = starting_capital
        self.max_drawdown_pct = max_drawdown_pct
        self.position_size = position_size
        self.feature_window = feature_window

        self.action_space = ActionSpace()
        self.observation_space = ObservationSpace(feature_dim=feature_window + 2)  # returns + position + equity

        # State tracking
        self.current_step = 0
        self.current_equity = starting_capital
        self.positions: dict = defaultdict(float)  # symbol -> quantity
        self.price_history: dict = defaultdict(list)  # symbol -> [prices]
        self.peak_equity = starting_capital

    def reset(self) -> np.ndarray:
        """Reset environment for a new episode.

        Returns:
            Initial observation
        """
        self.current_step = 0
        self.current_equity = self.starting_capital
        self.positions.clear()
        self.price_history.clear()
        self.peak_equity = self.starting_capital

        return self._get_observation()

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, dict]:
        """Execute one step of the environment.

        Args:
            action: Action to take (0=HOLD, 1=BUY, 2=SELL)

        Returns:
            (observation, reward, done, info)
        """
        action = clip_action(action)

        if self.current_step >= len(self.candles):
            return self._get_observation(), 0.0, True, {"reason": "data_exhausted"}

        candle = self.candles[self.current_step]
        symbol = candle.symbol.symbol if candle.symbol else "UNKNOWN"
        close_price = float(candle.close)

        # Update price history
        self.price_history[symbol].append(close_price)
        if len(self.price_history[symbol]) > 2 * self.feature_window:
            self.price_history[symbol].pop(0)

        # Get previous equity for reward calculation
        prev_equity = self.current_equity

        # Execute action
        self._execute_action(action, symbol, close_price)

        # Update equity (approximate: sum of positions at current price)
        position_value = sum(qty * close_price for qty in self.positions.values())
        self.current_equity = self.starting_capital + position_value
        self.peak_equity = max(self.peak_equity, self.current_equity)

        # Calculate reward: change in equity
        reward = self.current_equity - prev_equity

        # Check termination conditions
        drawdown = (self.current_equity - self.peak_equity) / self.peak_equity if self.peak_equity > 0 else 0
        done = drawdown < -self.max_drawdown_pct or self.current_step >= len(self.candles) - 1

        info = {
            "step": self.current_step,
            "equity": self.current_equity,
            "position": self.positions.get(symbol, 0.0),
            "drawdown": drawdown,
        }

        self.current_step += 1

        obs = self._get_observation()
        return obs, reward, done, info

    def _execute_action(self, action: int, symbol: str, price: float):
        """Execute a trading action.

        Args:
            action: 0=HOLD, 1=BUY, 2=SELL
            symbol: Trading symbol
            price: Current price
        """
        if action == Action.HOLD:
            pass
        elif action == Action.BUY:
            cost = self.position_size * price
            if self.current_equity >= cost:
                self.positions[symbol] += self.position_size
                self.current_equity -= cost
        elif action == Action.SELL:
            if self.positions[symbol] > 0:
                proceeds = self.position_size * price
                self.positions[symbol] -= self.position_size
                self.current_equity += proceeds

    def _get_observation(self) -> np.ndarray:
        """Build current observation.

        Observation: [last 5 returns, current position size, current equity ratio]

        Returns:
            Observation array
        """
        # Get last symbol (primary trading symbol)
        symbol = None
        for s in self.price_history.keys():
            symbol = s
            break

        if symbol is None or len(self.price_history[symbol]) == 0:
            # No data yet, return zeros
            return np.zeros(self.feature_window + 2)

        # Compute returns
        returns = compute_returns(self.price_history[symbol], window=self.feature_window)

        # Current position and equity
        position = self.positions.get(symbol, 0.0)
        equity_ratio = self.current_equity / self.starting_capital if self.starting_capital > 0 else 1.0

        # Combine into observation
        obs = np.concatenate([returns, [position, equity_ratio]])
        return obs.astype(np.float32)

    def render(self, mode: str = "human"):
        """Render environment state (optional)."""
        if mode == "human":
            print(
                f"Step {self.current_step}: Equity=${self.current_equity:.2f}, "
                f"Positions={dict(self.positions)}"
            )
