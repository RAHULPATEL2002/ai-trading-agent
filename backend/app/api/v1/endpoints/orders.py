"""Trading orders API endpoints."""

import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.models import OrderCreateRequest, OrderSchema
from app.services.order import OrderService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/orders", tags=["orders"])


def get_order_service(db: AsyncSession = Depends(get_db)) -> OrderService:
    """Dependency to get order service."""
    return OrderService(db)


@router.post(
    "",
    response_model=OrderSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new trading order",
)
async def create_order(
    order_data: OrderCreateRequest,
    service: OrderService = Depends(get_order_service),
) -> OrderSchema:
    """
    Create a new trading order.

    Args:
        order_data: Order creation request data.
        service: Order service dependency.

    Returns:
        Created order with full details.

    Raises:
        HTTPException: If order creation fails.
    """
    try:
        order = service.create(order_data.dict())
        return OrderSchema.from_orm(order)
    except ValueError as e:
        logger.warning(f"Invalid order data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to create order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create order",
        )


@router.get(
    "",
    response_model=List[OrderSchema],
    summary="List all trading orders",
)
async def list_orders(
    skip: int = 0,
    limit: int = 50,
    service: OrderService = Depends(get_order_service),
) -> List[OrderSchema]:
    """
    List all trading orders with pagination.

    Args:
        skip: Number of orders to skip.
        limit: Maximum number of orders to return.
        service: Order service dependency.

    Returns:
        List of orders.
    """
    try:
        orders = service.get_all(skip=skip, limit=limit)
        return [OrderSchema.from_orm(order) for order in orders]
    except Exception as e:
        logger.error(f"Failed to list orders: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list orders",
        )


@router.get(
    "/{order_id}",
    response_model=OrderSchema,
    summary="Get order details",
)
async def get_order(
    order_id: UUID,
    service: OrderService = Depends(get_order_service),
) -> OrderSchema:
    """
    Retrieve a specific order by ID.

    Args:
        order_id: Order UUID.
        service: Order service dependency.

    Returns:
        Order details.

    Raises:
        HTTPException: If order not found.
    """
    order = service.get(order_id)
    if not order:
        logger.warning(f"Order not found: {order_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_id} not found",
        )
    return OrderSchema.from_orm(order)


@router.patch(
    "/{order_id}",
    response_model=OrderSchema,
    summary="Update order details",
)
async def update_order(
    order_id: UUID,
    order_data: OrderCreateRequest,
    service: OrderService = Depends(get_order_service),
) -> OrderSchema:
    """
    Update an existing order.

    Args:
        order_id: Order UUID.
        order_data: Updated order data.
        service: Order service dependency.

    Returns:
        Updated order.

    Raises:
        HTTPException: If order not found or cannot be updated.
    """
    try:
        order = service.update(order_id, order_data.dict())
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_id} not found",
            )
        return OrderSchema.from_orm(order)
    except ValueError as e:
        logger.warning(f"Cannot update order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to update order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update order",
        )


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancel an order",
)
async def delete_order(
    order_id: UUID,
    service: OrderService = Depends(get_order_service),
) -> None:
    """
    Delete/cancel an order.

    Args:
        order_id: Order UUID.
        service: Order service dependency.

    Raises:
        HTTPException: If order not found or cannot be cancelled.
    """
    try:
        if not service.delete(order_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_id} not found",
            )
    except ValueError as e:
        logger.warning(f"Cannot cancel order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to cancel order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel order",
        )


@router.get(
    "/by-symbol/{symbol}",
    response_model=List[OrderSchema],
    summary="Get orders for a symbol",
)
async def get_orders_by_symbol(
    symbol: str,
    skip: int = 0,
    limit: int = 50,
    service: OrderService = Depends(get_order_service),
) -> List[OrderSchema]:
    """
    Get all orders for a specific trading symbol.

    Args:
        symbol: Trading pair symbol (e.g., BTC/USD).
        skip: Number of orders to skip.
        limit: Maximum number of orders to return.
        service: Order service dependency.

    Returns:
        List of orders for the symbol.
    """
    try:
        orders = service.get_by_symbol(symbol, skip=skip, limit=limit)
        return [OrderSchema.from_orm(order) for order in orders]
    except Exception as e:
        logger.error(f"Failed to list orders by symbol: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list orders",
        )


@router.post(
    "/{order_id}/fill",
    response_model=OrderSchema,
    summary="Mark order as filled",
)
async def fill_order(
    order_id: UUID,
    filled_quantity: float,
    average_fill_price: float,
    service: OrderService = Depends(get_order_service),
) -> OrderSchema:
    """
    Mark an order as filled or partially filled.

    Args:
        order_id: Order UUID.
        filled_quantity: Quantity that was filled.
        average_fill_price: Average price at which quantity was filled.
        service: Order service dependency.

    Returns:
        Updated order.

    Raises:
        HTTPException: If order not found or fill data is invalid.
    """
    try:
        order = service.fill_order(order_id, filled_quantity, average_fill_price)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order {order_id} not found",
            )
        return OrderSchema.from_orm(order)
    except ValueError as e:
        logger.warning(f"Invalid fill data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to fill order: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fill order",
        )
