from pydantic import BaseSettings


class RiskSettings(BaseSettings):
    MAX_POSITION_SIZE_PER_SYMBOL: float = 1000.0
    MAX_NOTIONAL_PER_SYMBOL: float = 1_000_000.0
    MAX_PORTFOLIO_EXPOSURE: float = 5_000_000.0
    MAX_TRADES_PER_DAY: int = 100
    DAILY_DRAWDOWN_LIMIT: float = 0.1  # fraction of equity (10%)
    STOP_TRADING_ENABLED: bool = False

    class Config:
        env_prefix = "RISK_"


risk_settings = RiskSettings()
