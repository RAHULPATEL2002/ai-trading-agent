"""Trading positions API endpoints."""

import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.models import PositionCreateRequest, PositionSchema
from app.services.position import PositionService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/positions", tags=["positions"])


def get_position_service(db: AsyncSession = Depends(get_db)) -> PositionService:
    """Dependency to get position service."""
    return PositionService(db)


@router.post(
    "",
    response_model=PositionSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Open a new trading position",
)
async def create_position(
    position_data: PositionCreateRequest,
    service: PositionService = Depends(get_position_service),
) -> PositionSchema:
    """
    Open a new trading position.

    Args:
        position_data: Position creation request data.
        service: Position service dependency.

    Returns:
        Created position with full details.

    Raises:
        HTTPException: If position creation fails.
    """
    try:
        position = service.create(position_data.dict())
        return PositionSchema.from_orm(position)
    except ValueError as e:
        logger.warning(f"Invalid position data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to create position: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create position",
        )


@router.get(
    "",
    response_model=List[PositionSchema],
    summary="List all open positions",
)
async def list_positions(
    skip: int = 0,
    limit: int = 50,
    service: PositionService = Depends(get_position_service),
) -> List[PositionSchema]:
    """
    List all open trading positions with pagination.

    Args:
        skip: Number of positions to skip.
        limit: Maximum number of positions to return.
        service: Position service dependency.

    Returns:
        List of positions.
    """
    try:
        positions = service.get_all(skip=skip, limit=limit)
        return [PositionSchema.from_orm(position) for position in positions]
    except Exception as e:
        logger.error(f"Failed to list positions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list positions",
        )


@router.get(
    "/{position_id}",
    response_model=PositionSchema,
    summary="Get position details",
)
async def get_position(
    position_id: UUID,
    service: PositionService = Depends(get_position_service),
) -> PositionSchema:
    """
    Retrieve a specific position by ID.

    Args:
        position_id: Position UUID.
        service: Position service dependency.

    Returns:
        Position details.

    Raises:
        HTTPException: If position not found.
    """
    position = service.get(position_id)
    if not position:
        logger.warning(f"Position not found: {position_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Position {position_id} not found",
        )
    return PositionSchema.from_orm(position)


@router.patch(
    "/{position_id}",
    response_model=PositionSchema,
    summary="Update position details",
)
async def update_position(
    position_id: UUID,
    position_data: PositionCreateRequest,
    service: PositionService = Depends(get_position_service),
) -> PositionSchema:
    """
    Update an existing position.

    Args:
        position_id: Position UUID.
        position_data: Updated position data.
        service: Position service dependency.

    Returns:
        Updated position.

    Raises:
        HTTPException: If position not found.
    """
    try:
        position = service.update(position_id, position_data.dict())
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Position {position_id} not found",
            )
        return PositionSchema.from_orm(position)
    except Exception as e:
        logger.error(f"Failed to update position: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update position",
        )


@router.delete(
    "/{position_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Close a position",
)
async def delete_position(
    position_id: UUID,
    service: PositionService = Depends(get_position_service),
) -> None:
    """
    Close and delete a position.

    Args:
        position_id: Position UUID.
        service: Position service dependency.

    Raises:
        HTTPException: If position not found or cannot be closed.
    """
    try:
        if not service.delete(position_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Position {position_id} not found",
            )
    except ValueError as e:
        logger.warning(f"Cannot close position: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to close position: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to close position",
        )


@router.get(
    "/symbol/{symbol}",
    response_model=PositionSchema,
    summary="Get position for symbol",
)
async def get_position_by_symbol(
    symbol: str,
    service: PositionService = Depends(get_position_service),
) -> PositionSchema:
    """
    Get position for a specific trading symbol.

    Args:
        symbol: Trading pair symbol (e.g., BTC/USD).
        service: Position service dependency.

    Returns:
        Position for the symbol.

    Raises:
        HTTPException: If position not found.
    """
    position = service.get_by_symbol(symbol)
    if not position:
        logger.warning(f"Position not found for symbol: {symbol}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No position found for {symbol}",
        )
    return PositionSchema.from_orm(position)


@router.post(
    "/{position_id}/price",
    response_model=PositionSchema,
    summary="Update position price",
)
async def update_position_price(
    position_id: UUID,
    current_price: float,
    service: PositionService = Depends(get_position_service),
) -> PositionSchema:
    """
    Update current price and recalculate PnL for a position.

    Args:
        position_id: Position UUID.
        current_price: Current market price.
        service: Position service dependency.

    Returns:
        Updated position with new PnL.

    Raises:
        HTTPException: If position not found.
    """
    try:
        # Get position and update its symbol
        position = service.get(position_id)
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Position {position_id} not found",
            )
        
        updated_position = service.update_price(position.symbol, current_price)
        if not updated_position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Position not found",
            )
        return PositionSchema.from_orm(updated_position)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update position price: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update position price",
        )


@router.post(
    "/{position_id}/risk-levels",
    response_model=PositionSchema,
    summary="Set stop loss and take profit",
)
async def set_risk_levels(
    position_id: UUID,
    stop_loss_price: float,
    take_profit_price: float,
    service: PositionService = Depends(get_position_service),
) -> PositionSchema:
    """
    Set stop loss and take profit prices for a position.

    Args:
        position_id: Position UUID.
        stop_loss_price: Stop loss price level.
        take_profit_price: Take profit price level.
        service: Position service dependency.

    Returns:
        Updated position with risk levels.

    Raises:
        HTTPException: If position not found or prices are invalid.
    """
    try:
        position = service.get(position_id)
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Position {position_id} not found",
            )
        
        updated_position = service.set_risk_levels(
            position.symbol, stop_loss_price, take_profit_price
        )
        if not updated_position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Position not found",
            )
        return PositionSchema.from_orm(updated_position)
    except ValueError as e:
        logger.warning(f"Invalid risk levels: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to set risk levels: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to set risk levels",
        )


@router.get(
    "/exposure/summary",
    summary="Get portfolio exposure summary",
)
async def get_exposure_summary(
    service: PositionService = Depends(get_position_service),
) -> dict:
    """
    Get total portfolio exposure across all positions.

    Args:
        service: Position service dependency.

    Returns:
        Portfolio exposure summary.
    """
    try:
        exposure = service.get_total_exposure()
        return exposure
    except Exception as e:
        logger.error(f"Failed to get exposure summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get exposure summary",
        )
