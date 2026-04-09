"""Position management service for tracking open trades."""

import logging
from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.database import Position
from app.services.base import BaseService

logger = logging.getLogger(__name__)


class PositionService(BaseService[Position]):
    """Service for managing open trading positions."""

    def __init__(self, db: Session):
        """
        Initialize position service with database session.

        Args:
            db: SQLAlchemy database session.
        """
        self.db = db

    def create(self, obj_in: dict) -> Position:
        """
        Create a new position.

        Args:
            obj_in: Position data as dictionary.

        Returns:
            Created Position instance.

        Raises:
            ValueError: If position data is invalid.
        """
        try:
            # Check if position already exists for this symbol
            existing = (
                self.db.query(Position)
                .filter(Position.symbol == obj_in.get("symbol"))
                .first()
            )
            if existing:
                logger.warning(f"Position already exists for {obj_in.get('symbol')}")
                raise ValueError(f"Position already exists for {obj_in.get('symbol')}")

            position = Position(**obj_in)
            self.db.add(position)
            self.db.commit()
            self.db.refresh(position)
            logger.info(f"Position created: {position.symbol} {position.side}")
            return position
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create position: {str(e)}")
            raise

    def get(self, id: UUID) -> Optional[Position]:
        """
        Retrieve position by ID.

        Args:
            id: Position UUID.

        Returns:
            Position instance or None if not found.
        """
        position = self.db.query(Position).filter(Position.id == id).first()
        if not position:
            logger.warning(f"Position not found: {id}")
        return position

    def get_by_symbol(self, symbol: str) -> Optional[Position]:
        """
        Retrieve position by trading symbol.

        Args:
            symbol: Trading pair symbol (e.g., BTC/USD).

        Returns:
            Position instance or None if not found.
        """
        position = self.db.query(Position).filter(Position.symbol == symbol).first()
        if not position:
            logger.debug(f"No position found for symbol: {symbol}")
        return position

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Position]:
        """
        Retrieve all open positions.

        Args:
            skip: Number of positions to skip.
            limit: Maximum number of positions to return.

        Returns:
            List of Position instances.
        """
        return self.db.query(Position).offset(skip).limit(limit).all()

    def update(self, id: UUID, obj_in: dict) -> Optional[Position]:
        """
        Update an existing position.

        Args:
            id: Position UUID.
            obj_in: Updated position data as dictionary.

        Returns:
            Updated Position instance or None if not found.
        """
        position = self.get(id)
        if not position:
            logger.warning(f"Cannot update non-existent position: {id}")
            return None

        try:
            for key, value in obj_in.items():
                if hasattr(position, key) and key != "symbol":
                    setattr(position, key, value)
            self.db.commit()
            self.db.refresh(position)
            logger.info(f"Position updated: {id}")
            return position
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update position: {str(e)}")
            raise

    def delete(self, id: UUID) -> bool:
        """
        Close and delete a position (only if quantity is 0).

        Args:
            id: Position UUID.

        Returns:
            True if deleted, False if not found or cannot delete.

        Raises:
            ValueError: If position still has open quantity.
        """
        position = self.get(id)
        if not position:
            logger.warning(f"Cannot delete non-existent position: {id}")
            return False

        if position.quantity > 0:
            logger.error(
                f"Cannot close position {id} with open quantity: {position.quantity}"
            )
            raise ValueError("Cannot close position with open quantity")

        try:
            self.db.delete(position)
            self.db.commit()
            logger.info(f"Position closed and deleted: {id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete position: {str(e)}")
            raise

    def update_price(self, symbol: str, current_price: float) -> Optional[Position]:
        """
        Update current price and recalculate PnL for a position.

        Args:
            symbol: Trading pair symbol.
            current_price: Current market price.

        Returns:
            Updated Position instance or None if not found.
        """
        position = self.get_by_symbol(symbol)
        if not position:
            logger.warning(f"Cannot update price for non-existent position: {symbol}")
            return None

        try:
            position.current_price = current_price

            # Calculate unrealized PnL based on position side
            if position.side == "long":
                position.unrealized_pnl = position.quantity * (
                    current_price - position.entry_price
                )
            else:  # short
                position.unrealized_pnl = position.quantity * (
                    position.entry_price - current_price
                )

            self.db.commit()
            self.db.refresh(position)
            logger.debug(f"Position {symbol} price updated: {current_price}")
            return position
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update position price: {str(e)}")
            raise

    def adjust_quantity(self, symbol: str, quantity_change: float) -> Optional[Position]:
        """
        Adjust position quantity (for partial exits or additions).

        Args:
            symbol: Trading pair symbol.
            quantity_change: Amount to change quantity by (positive or negative).

        Returns:
            Updated Position instance or None if not found.

        Raises:
            ValueError: If adjustment would result in invalid quantity.
        """
        position = self.get_by_symbol(symbol)
        if not position:
            logger.warning(
                f"Cannot adjust quantity for non-existent position: {symbol}"
            )
            return None

        new_quantity = position.quantity + quantity_change
        if new_quantity < 0:
            logger.error(
                f"Adjustment would result in negative quantity: {new_quantity}"
            )
            raise ValueError("Adjustment would result in negative quantity")

        try:
            position.quantity = new_quantity
            self.db.commit()
            self.db.refresh(position)
            logger.info(
                f"Position {symbol} quantity adjusted: {quantity_change} (new: {new_quantity})"
            )
            return position
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to adjust position quantity: {str(e)}")
            raise

    def set_risk_levels(
        self, symbol: str, stop_loss_price: float, take_profit_price: float
    ) -> Optional[Position]:
        """
        Set stop loss and take profit prices for a position.

        Args:
            symbol: Trading pair symbol.
            stop_loss_price: Price level to automatically close position at loss.
            take_profit_price: Price level to automatically close position at profit.

        Returns:
            Updated Position instance or None if not found.

        Raises:
            ValueError: If prices are invalid.
        """
        position = self.get_by_symbol(symbol)
        if not position:
            logger.warning(f"Cannot set risk levels for non-existent position: {symbol}")
            return None

        # Validate prices based on position side
        if position.side == "long":
            if stop_loss_price >= position.entry_price:
                logger.error(
                    f"Stop loss price must be below entry price for long position"
                )
                raise ValueError(
                    "Stop loss price must be below entry price for long position"
                )
            if take_profit_price <= position.entry_price:
                logger.error(
                    f"Take profit price must be above entry price for long position"
                )
                raise ValueError(
                    "Take profit price must be above entry price for long position"
                )
        else:  # short
            if stop_loss_price <= position.entry_price:
                logger.error(
                    f"Stop loss price must be above entry price for short position"
                )
                raise ValueError(
                    "Stop loss price must be above entry price for short position"
                )
            if take_profit_price >= position.entry_price:
                logger.error(
                    f"Take profit price must be below entry price for short position"
                )
                raise ValueError(
                    "Take profit price must be below entry price for short position"
                )

        try:
            position.stop_loss_price = stop_loss_price
            position.take_profit_price = take_profit_price
            self.db.commit()
            self.db.refresh(position)
            logger.info(
                f"Risk levels set for {symbol}: SL={stop_loss_price}, TP={take_profit_price}"
            )
            return position
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to set risk levels: {str(e)}")
            raise

    def get_total_exposure(self) -> dict:
        """
        Calculate total portfolio exposure across all positions.

        Returns:
            Dictionary with long, short, and net exposure values.
        """
        try:
            positions = self.get_all(limit=10000)
            long_exposure = sum(
                p.quantity * p.current_price for p in positions if p.side == "long"
            )
            short_exposure = sum(
                p.quantity * p.current_price for p in positions if p.side == "short"
            )
            net_exposure = long_exposure - short_exposure

            return {
                "long_exposure": long_exposure,
                "short_exposure": short_exposure,
                "net_exposure": net_exposure,
                "total_positions": len(positions),
            }
        except Exception as e:
            logger.error(f"Failed to calculate exposure: {str(e)}")
            raise

    def check_health(self) -> dict:
        """
        Check health of position service and database connectivity.

        Returns:
            Health status dictionary.
        """
        try:
            count = self.db.query(Position).count()
            total_exposure = self.get_total_exposure()
            return {
                "status": "healthy",
                "message": f"Position service operational ({count} positions)",
                "positions_count": count,
                "total_exposure": total_exposure,
            }
        except Exception as e:
            logger.error(f"Position service health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "message": f"Position service error: {str(e)}",
                "positions_count": None,
            }
