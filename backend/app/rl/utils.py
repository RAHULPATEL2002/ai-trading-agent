from typing import List, Tuple
import numpy as np


def compute_returns(prices: List[float], window: int = 5) -> np.ndarray:
    """Compute recent returns from price history.

    Args:
        prices: List of prices
        window: Number of recent returns to return

    Returns:
        Array of percentage returns (padded with zeros if needed)
    """
    if len(prices) < 2:
        return np.zeros(window)

    price_array = np.array(prices)
    returns = np.diff(price_array) / price_array[:-1] * 100.0

    # Get last `window` returns, pad with zeros if needed
    if len(returns) >= window:
        return returns[-window:]
    else:
        return np.concatenate([np.zeros(window - len(returns)), returns])


def normalize_observation(obs: np.ndarray) -> np.ndarray:
    """Normalize observation to [-1, 1] range for stability.

    Args:
        obs: Observation vector

    Returns:
        Normalized observation
    """
    obs = np.array(obs)
    # Clip extreme values
    obs = np.clip(obs, -100, 100)
    # Normalize to [-1, 1]
    return obs / (np.abs(obs).max() + 1e-8)


def clip_action(action: int) -> int:
    """Ensure action is valid.

    Args:
        action: Proposed action

    Returns:
        Clipped action in [0, 2]
    """
    return int(np.clip(action, 0, 2))
