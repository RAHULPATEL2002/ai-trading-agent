from typing import Dict, List, Optional
from collections import defaultdict
import os
import joblib
import numpy as np

from app.strategies.base import Strategy
from app.events.base import MarketEvent, OrderEvent
from app.strategies.context import StrategyContext


class MLPredictionStrategy(Strategy):
    """ML-based prediction trading strategy.

    Loads a pre-trained model, computes features from price history,
    and generates buy/sell/hold signals based on model predictions.

    Model input: [returns, sma_ratio, volatility] for last N candles
    Model output: +1 (BUY), -1 (SELL), 0 (HOLD)
    """

    def __init__(
        self,
        name: str = "ml_prediction",
        model_path: str = None,
        window: int = 20,
        position_size: float = 100.0,
        config: Optional[Dict] = None,
    ):
        """Initialize MLPredictionStrategy.

        Args:
            name: Strategy name
            model_path: Path to pre-trained joblib model file
            window: Feature lookback window (candles)
            position_size: Fixed position size per trade
            config: Additional configuration
        """
        cfg = config or {}
        cfg.setdefault("window", window)
        cfg.setdefault("position_size", position_size)
        cfg.setdefault("model_path", model_path)
        super().__init__(name=name, config=cfg)

        self.window = window
        self.position_size = position_size
        self.model = None
        self.model_path = model_path

        # Per-symbol price history
        self.price_history: Dict[str, List[float]] = defaultdict(list)
        # Per-symbol last signal
        self.last_signal: Dict[str, int] = defaultdict(lambda: 0)

        # Load model at init
        if self.model_path and os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
            except Exception as e:
                # Graceful fallback: strategy acts as HOLD if model fails to load
                print(f"Warning: Failed to load model from {self.model_path}: {e}")
                self.model = None

    async def on_start(self, context: StrategyContext):
        """Initialize strategy context."""
        await super().on_start(context)
        self.price_history.clear()
        self.last_signal.clear()

    def _compute_features(self, symbol: str) -> Optional[np.ndarray]:
        """Compute feature vector for a symbol.

        Features: [returns_list, sma_ratio, volatility]
        
        Args:
            symbol: Trading symbol

        Returns:
            Feature array or None if insufficient history
        """
        prices = self.price_history[symbol]
        if len(prices) < self.window:
            return None

        # Use last `window` prices
        recent_prices = np.array(prices[-self.window:])

        # Compute returns (percentage change)
        returns = np.diff(recent_prices) / recent_prices[:-1] * 100.0

        # Compute SMA
        sma = np.mean(recent_prices)

        # Current price to SMA ratio
        sma_ratio = recent_prices[-1] / sma if sma != 0 else 1.0

        # Compute volatility (std of returns)
        volatility = np.std(returns) if len(returns) > 1 else 0.0

        # Stack features: [returns..., sma_ratio, volatility]
        # For simplicity, use last 5 returns + sma_ratio + volatility
        # Pad if fewer than 5 returns
        n_returns = min(5, len(returns))
        returns_features = returns[-n_returns:]
        if n_returns < 5:
            returns_features = np.concatenate([[0.0] * (5 - n_returns), returns_features])

        features = np.concatenate([returns_features, [sma_ratio, volatility]])
        return features

    async def on_market_event(self, event: MarketEvent) -> List[OrderEvent]:
        """Process market event: predict and emit orders.

        Args:
            event: MarketEvent with OHLCV data

        Returns:
            List of OrderEvent (may be empty)
        """
        symbol = event.symbol
        close_price = event.close

        # Update price history
        self.price_history[symbol].append(close_price)

        # Keep only last 2*window prices (for efficiency)
        if len(self.price_history[symbol]) > 2 * self.window:
            self.price_history[symbol].pop(0)

        # Compute features
        features = self._compute_features(symbol)
        if features is None:
            return []

        # Predict signal
        if self.model is None:
            return []

        try:
            # Model should output +1, -1, or 0
            signal = self.model.predict([features])[0]
            signal = int(signal)
        except Exception as e:
            print(f"Warning: Model prediction failed for {symbol}: {e}")
            signal = 0

        # Get current position
        current_position = self.context.get_position(symbol)

        orders = []

        # Generate order only if signal changed
        if signal == 1 and self.last_signal[symbol] != 1 and current_position <= 0:
            # BUY signal
            order = self._create_order(
                symbol=symbol,
                side="buy",
                quantity=self.position_size,
                order_type="market",
                timestamp=event.timestamp,
            )
            orders.append(order)
            self.last_signal[symbol] = 1

        elif signal == -1 and self.last_signal[symbol] != -1 and current_position >= 0:
            # SELL signal
            order = self._create_order(
                symbol=symbol,
                side="sell",
                quantity=self.position_size,
                order_type="market",
                timestamp=event.timestamp,
            )
            orders.append(order)
            self.last_signal[symbol] = -1

        elif signal == 0:
            # HOLD: no change in signal tracking
            pass

        return orders

    async def on_trade_event(self, trade_event):
        """Update on trade execution."""
        pass

    async def on_end(self, results):
        """Called at end of simulation."""
        pass
