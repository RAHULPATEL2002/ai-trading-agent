from enum import IntEnum


class Action(IntEnum):
    """Action space for the environment."""

    HOLD = 0
    BUY = 1
    SELL = 2


class ActionSpace:
    """Simple discrete action space (3 actions)."""

    def __init__(self):
        self.n = 3

    def sample(self):
        """Sample a random action."""
        import random
        return random.randint(0, 2)

    def contains(self, action):
        """Check if action is valid."""
        return action in [0, 1, 2]


class ObservationSpace:
    """Observation space: continuous vector of prices + position + equity."""

    def __init__(self, feature_dim: int = 7):
        """Initialize observation space.

        Args:
            feature_dim: Dimension of observation vector
                Default 7: [5 returns, position_size, current_equity]
        """
        self.feature_dim = feature_dim
        self.shape = (feature_dim,)

    def contains(self, obs):
        """Check if observation is valid."""
        return isinstance(obs, (list, tuple)) and len(obs) == self.feature_dim
