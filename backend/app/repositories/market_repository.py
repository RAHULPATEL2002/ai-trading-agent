from datetime import datetime
from typing import List, Iterable
from uuid import UUID

from sqlalchemy import select, insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candle import Candle


class MarketRepository:
    @staticmethod
    async def bulk_insert_candles(db: AsyncSession, candles: Iterable[dict]) -> int:
        """Bulk insert list of candle dicts.

        Each dict should match Candle columns: symbol_id, timeframe, timestamp, open, high, low, close, volume
        Returns number of rows inserted (best-effort).
        """
        if not candles:
            return 0

        stmt = insert(Candle)
        await db.execute(stmt, list(candles))
        await db.commit()
        return len(list(candles))

    @staticmethod
    async def get_candles_range(
        db: AsyncSession,
        symbol_id: UUID,
        timeframe: str,
        start: datetime,
        end: datetime,
        limit: int | None = None,
    ) -> List[Candle]:
        q = select(Candle).where(
            (Candle.symbol_id == symbol_id)
            & (Candle.timeframe == timeframe)
            & (Candle.timestamp >= start)
            & (Candle.timestamp <= end)
        ).order_by(Candle.timestamp.asc())

        if limit:
            q = q.limit(limit)

        result = await db.execute(q)
        return result.scalars().all()
