"""Order management service for trading operations."""

import logging
from typing import List, Optional
from uuid import UUID

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.database import Order
from app.services.base import BaseService

logger = logging.getLogger(__name__)


class OrderService(BaseService[Order]):
    """Service for managing trading orders."""

    def __init__(self, db: Session):
        """
        Initialize order service with database session.

        Args:
            db: SQLAlchemy database session.
        """
        self.db = db

    def create(self, obj_in: dict) -> Order:
        """
        Create a new order.

        Args:
            obj_in: Order data as dictionary.

        Returns:
            Created Order instance.

        Raises:
            ValueError: If order data is invalid.
        """
        try:
            order = Order(**obj_in)
            self.db.add(order)
            self.db.commit()
            self.db.refresh(order)
            logger.info(f"Order created: {order.id} ({order.symbol} {order.order_type})")
            return order
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to create order: {str(e)}")
            raise

    def get(self, id: UUID) -> Optional[Order]:
        """
        Retrieve order by ID.

        Args:
            id: Order UUID.

        Returns:
            Order instance or None if not found.
        """
        order = self.db.query(Order).filter(Order.id == id).first()
        if not order:
            logger.warning(f"Order not found: {id}")
        return order

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        """
        Retrieve all orders with pagination.

        Args:
            skip: Number of orders to skip.
            limit: Maximum number of orders to return.

        Returns:
            List of Order instances.
        """
        return (
            self.db.query(Order)
            .order_by(desc(Order.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update(self, id: UUID, obj_in: dict) -> Optional[Order]:
        """
        Update an existing order.

        Args:
            id: Order UUID.
            obj_in: Updated order data as dictionary.

        Returns:
            Updated Order instance or None if not found.

        Raises:
            ValueError: If order is already filled.
        """
        order = self.get(id)
        if not order:
            logger.warning(f"Cannot update non-existent order: {id}")
            return None

        if order.status == "filled":
            logger.error(f"Cannot update filled order: {id}")
            raise ValueError("Cannot modify a filled order")

        try:
            for key, value in obj_in.items():
                if hasattr(order, key):
                    setattr(order, key, value)
            self.db.commit()
            self.db.refresh(order)
            logger.info(f"Order updated: {id}")
            return order
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to update order: {str(e)}")
            raise

    def delete(self, id: UUID) -> bool:
        """
        Delete an order (only if pending).

        Args:
            id: Order UUID.

        Returns:
            True if deleted, False if not found or cannot delete.

        Raises:
            ValueError: If order is already filled or partially filled.
        """
        order = self.get(id)
        if not order:
            logger.warning(f"Cannot delete non-existent order: {id}")
            return False

        if order.status != "pending":
            logger.error(
                f"Cannot delete non-pending order {id} (status: {order.status})"
            )
            raise ValueError(f"Cannot delete order with status: {order.status}")

        try:
            self.db.delete(order)
            self.db.commit()
            logger.info(f"Order deleted: {id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to delete order: {str(e)}")
            raise

    def get_by_symbol(self, symbol: str, skip: int = 0, limit: int = 100) -> List[Order]:
        """
        Get orders for a specific trading symbol.

        Args:
            symbol: Trading pair symbol (e.g., BTC/USD).
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of Order instances for the symbol.
        """
        return (
            self.db.query(Order)
            .filter(Order.symbol == symbol)
            .order_by(desc(Order.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_status(
        self, status: str, skip: int = 0, limit: int = 100
    ) -> List[Order]:
        """
        Get orders by status.

        Args:
            status: Order status (pending, filled, partially_filled, cancelled).
            skip: Number of records to skip.
            limit: Maximum number of records to return.

        Returns:
            List of Order instances with matching status.
        """
        return (
            self.db.query(Order)
            .filter(Order.status == status)
            .order_by(desc(Order.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def fill_order(
        self,
        id: UUID,
        filled_quantity: float,
        average_fill_price: float,
    ) -> Optional[Order]:
        """
        Mark order as filled or partially filled.

        Args:
            id: Order UUID.
            filled_quantity: Quantity that was filled.
            average_fill_price: Average price at which quantity was filled.

        Returns:
            Updated Order instance or None if not found.

        Raises:
            ValueError: If filled quantity exceeds order quantity.
        """
        order = self.get(id)
        if not order:
            logger.warning(f"Cannot fill non-existent order: {id}")
            return None

        if filled_quantity > order.quantity:
            logger.error(
                f"Fill quantity ({filled_quantity}) exceeds order quantity ({order.quantity})"
            )
            raise ValueError("Filled quantity cannot exceed order quantity")

        try:
            order.filled_quantity = filled_quantity
            order.average_fill_price = average_fill_price

            if filled_quantity >= order.quantity:
                order.status = "filled"
            else:
                order.status = "partially_filled"

            self.db.commit()
            self.db.refresh(order)
            logger.info(
                f"Order {id} filled: {filled_quantity}/{order.quantity} @ {average_fill_price}"
            )
            return order
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to fill order: {str(e)}")
            raise

    def cancel_order(self, id: UUID, reason: str = "User cancelled") -> Optional[Order]:
        """
        Cancel a pending order.

        Args:
            id: Order UUID.
            reason: Reason for cancellation.

        Returns:
            Updated Order instance or None if not found.

        Raises:
            ValueError: If order is already filled.
        """
        order = self.get(id)
        if not order:
            logger.warning(f"Cannot cancel non-existent order: {id}")
            return None

        if order.status == "filled":
            logger.error(f"Cannot cancel filled order: {id}")
            raise ValueError("Cannot cancel a filled order")

        try:
            order.status = "cancelled"
            self.db.commit()
            self.db.refresh(order)
            logger.info(f"Order cancelled: {id} - {reason}")
            return order
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to cancel order: {str(e)}")
            raise

    def check_health(self) -> dict:
        """
        Check health of order service and database connectivity.

        Returns:
            Health status dictionary.
        """
        try:
            # Try to count orders to verify database connection
            count = self.db.query(Order).count()
            return {
                "status": "healthy",
                "message": f"Order service operational ({count} orders in system)",
                "orders_count": count,
            }
        except Exception as e:
            logger.error(f"Order service health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "message": f"Order service error: {str(e)}",
                "orders_count": None,
            }
