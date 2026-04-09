"""Trading signal service for ML-generated trading signals."""

import logging
from datetime import datetime, timedelta
from typing import List, Optional
from uuid import UUID

from sqlalchemy import and_, desc, func
from sqlalchemy.orm import Session

from app.models.database import TradingSignal
from app.services.base import BaseService

logger = logging.getLogger(__name__)


class TradingSignalService(BaseService[TradingSignal]):
    """Service for managing ML-generated trading signals."""

    def __init__(self, db: Session):
        """
        Initialize trading signal service with database session.

        Args:
            db: SQLAlchemy database session.
        """
        self.db = db

    def create(self, obj_in: dict) -> TradingSignal:
        """
        Create a new trading signal.

        Args:
            obj_in: Signal data as dictionary with symbol, signal_type, confidence, etc.

        Returns:
            Created TradingSignal instance.

        Raises:
            ValueError: If signal data is invalid.
        """
        try:
            # Validate confidence is between 0 and 1
            confidence = obj_in.get("confidence", 0.0)
            if not (0.0 <= confidence <= 1.0):
                logger.error(f"Invalid confidence value: {confidence}")
                raise ValueError("Confidence must be between 0.0 and 1.0")

            signal = TradingSignal(**obj_in)
            self.db.add(signal)
            self.db.commit()
            self.db.refresh(signal)
            logger.info(
                f"Signal created: {signal.symbol} {signal.signal_type} (confidence: {signal.confidence})"
            )
            return signal
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create trading signal: {str(e)}")
            raise

    def get(self, id: UUID) -> Optional[TradingSignal]:
        """
        Retrieve signal by ID.

        Args:
            id: Signal UUID.

        Returns:
            TradingSignal instance or None if not found.
        """
        signal = self.db.query(TradingSignal).filter(TradingSignal.id == id).first()
        if not signal:
            logger.warning(f"Signal not found: {id}")
        return signal

    def get_all(self, skip: int = 0, limit: int = 100) -> List[TradingSignal]:
        """
        Retrieve all signals with pagination.

        Args:
            skip: Number of signals to skip.
            limit: Maximum number of signals to return.

        Returns:
            List of TradingSignal instances ordered by creation date.
        """
        return (
            self.db.query(TradingSignal)
            .order_by(desc(TradingSignal.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update(self, id: UUID, obj_in: dict) -> Optional[TradingSignal]:
        """
        Update an existing signal.

        Args:
            id: Signal UUID.
            obj_in: Updated signal data as dictionary.

        Returns:
            Updated TradingSignal instance or None if not found.
        """
        signal = self.get(id)
        if not signal:
            logger.warning(f"Cannot update non-existent signal: {id}")
            return None

        try:
            for key, value in obj_in.items():
                if hasattr(signal, key):
                    setattr(signal, key, value)
            self.db.commit()
            self.db.refresh(signal)
            logger.info(f"Signal updated: {id}")
            return signal
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update signal: {str(e)}")
            raise

    def delete(self, id: UUID) -> bool:
        """
        Delete a signal.

        Args:
            id: Signal UUID.

        Returns:
            True if deleted, False if not found.
        """
        signal = self.get(id)
        if not signal:
            logger.warning(f"Cannot delete non-existent signal: {id}")
            return False

        try:
            self.db.delete(signal)
            self.db.commit()
            logger.info(f"Signal deleted: {id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete signal: {str(e)}")
            raise

    def get_by_symbol(self, symbol: str, skip: int = 0, limit: int = 50) -> List[TradingSignal]:
        """
        Get signals for a specific trading symbol.

        Args:
            symbol: Trading pair symbol (e.g., BTC/USD).
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of TradingSignal instances for the symbol.
        """
        return (
            self.db.query(TradingSignal)
            .filter(TradingSignal.symbol == symbol)
            .order_by(desc(TradingSignal.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_type(
        self, signal_type: str, skip: int = 0, limit: int = 50
    ) -> List[TradingSignal]:
        """
        Get signals by type (buy, sell, hold).

        Args:
            signal_type: Signal type ('buy', 'sell', 'hold').
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of TradingSignal instances with matching type.
        """
        return (
            self.db.query(TradingSignal)
            .filter(TradingSignal.signal_type == signal_type)
            .order_by(desc(TradingSignal.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_unexecuted_signals(self, skip: int = 0, limit: int = 50) -> List[TradingSignal]:
        """
        Get signals that haven't been executed as orders yet.

        Args:
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of unexecuted TradingSignal instances.
        """
        return (
            self.db.query(TradingSignal)
            .filter(TradingSignal.is_executed == False)  # noqa: E712
            .order_by(desc(TradingSignal.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_recent_signals(
        self, hours: int = 24, skip: int = 0, limit: int = 50
    ) -> List[TradingSignal]:
        """
        Get signals generated within the last N hours.

        Args:
            hours: Number of hours to look back.
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of recent TradingSignal instances.
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        return (
            self.db.query(TradingSignal)
            .filter(TradingSignal.created_at >= cutoff_time)
            .order_by(desc(TradingSignal.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_high_confidence_signals(
        self, min_confidence: float = 0.75, skip: int = 0, limit: int = 50
    ) -> List[TradingSignal]:
        """
        Get signals with confidence above threshold.

        Args:
            min_confidence: Minimum confidence threshold (0.0-1.0).
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of high-confidence TradingSignal instances.

        Raises:
            ValueError: If min_confidence is not valid.
        """
        if not (0.0 <= min_confidence <= 1.0):
            logger.error(f"Invalid confidence threshold: {min_confidence}")
            raise ValueError("Confidence threshold must be between 0.0 and 1.0")

        return (
            self.db.query(TradingSignal)
            .filter(TradingSignal.confidence >= min_confidence)
            .order_by(desc(TradingSignal.confidence))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_signal_by_symbol_and_type(
        self, symbol: str, signal_type: str, skip: int = 0, limit: int = 50
    ) -> List[TradingSignal]:
        """
        Get signals for a specific symbol and type combination.

        Args:
            symbol: Trading pair symbol.
            signal_type: Signal type ('buy', 'sell', 'hold').
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of matching TradingSignal instances.
        """
        return (
            self.db.query(TradingSignal)
            .filter(
                and_(
                    TradingSignal.symbol == symbol,
                    TradingSignal.signal_type == signal_type,
                )
            )
            .order_by(desc(TradingSignal.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def mark_executed(self, id: UUID) -> Optional[TradingSignal]:
        """
        Mark a signal as executed (converted to order).

        Args:
            id: Signal UUID.

        Returns:
            Updated TradingSignal instance or None if not found.
        """
        signal = self.get(id)
        if not signal:
            logger.warning(f"Cannot mark non-existent signal as executed: {id}")
            return None

        try:
            signal.is_executed = True
            self.db.commit()
            self.db.refresh(signal)
            logger.info(f"Signal marked as executed: {id}")
            return signal
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to mark signal as executed: {str(e)}")
            raise

    def get_signal_statistics(self) -> dict:
        """
        Get overall statistics about signals in the system.

        Returns:
            Dictionary with signal statistics.
        """
        try:
            total_signals = self.db.query(TradingSignal).count()
            buy_signals = self.db.query(TradingSignal).filter(
                TradingSignal.signal_type == "buy"
            ).count()
            sell_signals = self.db.query(TradingSignal).filter(
                TradingSignal.signal_type == "sell"
            ).count()
            hold_signals = self.db.query(TradingSignal).filter(
                TradingSignal.signal_type == "hold"
            ).count()
            executed_signals = self.db.query(TradingSignal).filter(
                TradingSignal.is_executed == True  # noqa: E712
            ).count()

            avg_confidence = (
                self.db.query(TradingSignal).with_entities(
                    func.avg(TradingSignal.confidence)
                ).scalar()
                or 0.0
            )

            return {
                "total_signals": total_signals,
                "buy_signals": buy_signals,
                "sell_signals": sell_signals,
                "hold_signals": hold_signals,
                "executed_signals": executed_signals,
                "unexecuted_signals": total_signals - executed_signals,
                "avg_confidence": float(avg_confidence),
                "execution_rate": (
                    (executed_signals / total_signals) if total_signals > 0 else 0.0
                ),
            }
        except Exception as e:
            logger.error(f"Failed to get signal statistics: {str(e)}")
            raise

    def check_health(self) -> dict:
        """
        Check health of trading signal service and database connectivity.

        Returns:
            Health status dictionary.
        """
        try:
            count = self.db.query(TradingSignal).count()
            stats = self.get_signal_statistics()
            return {
                "status": "healthy",
                "message": f"Trading signal service operational ({count} signals)",
                "signals_count": count,
                "statistics": stats,
            }
        except Exception as e:
            logger.error(f"Trading signal service health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "message": f"Trading signal service error: {str(e)}",
                "signals_count": None,
            }
