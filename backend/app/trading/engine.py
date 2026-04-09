from typing import Iterable
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candle import Candle
from app.trading.services import process_candle


async def run_on_candles(db: AsyncSession, candles: Iterable[Candle]):
    """Process a stream or batch of candles through the execution engine.

    Each candle is treated as a single execution step; idempotency is handled in the executor.
    """
    all_trades = []
    all_rejections = []
    for c in candles:
        res = await process_candle(db, c)
        all_trades.extend(res.get("trades", []))
        all_rejections.extend(res.get("rejections", []))
    return {"trades": all_trades, "rejections": all_rejections}
