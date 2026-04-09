"""Trading signals API endpoints."""

import logging
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_db
from app.models import TradingSignalCreateRequest, TradingSignalSchema
from app.services.signal import TradingSignalService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/signals", tags=["signals"])


def get_signal_service(db: AsyncSession = Depends(get_db)) -> TradingSignalService:
    """Dependency to get trading signal service."""
    return TradingSignalService(db)


@router.post(
    "",
    response_model=TradingSignalSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new trading signal",
)
async def create_signal(
    signal_data: TradingSignalCreateRequest,
    service: TradingSignalService = Depends(get_signal_service),
) -> TradingSignalSchema:
    """
    Create a new ML-generated trading signal.

    Args:
        signal_data: Signal creation request data.
        service: Trading signal service dependency.

    Returns:
        Created signal with full details.

    Raises:
        HTTPException: If signal creation fails.
    """
    try:
        signal = service.create(signal_data.dict())
        return TradingSignalSchema.from_orm(signal)
    except ValueError as e:
        logger.warning(f"Invalid signal data: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to create signal: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create signal",
        )


@router.get(
    "",
    response_model=List[TradingSignalSchema],
    summary="List all trading signals",
)
async def list_signals(
    skip: int = 0,
    limit: int = 50,
    service: TradingSignalService = Depends(get_signal_service),
) -> List[TradingSignalSchema]:
    """
    List all trading signals with pagination.

    Args:
        skip: Number of signals to skip.
        limit: Maximum number of signals to return.
        service: Trading signal service dependency.

    Returns:
        List of signals.
    """
    try:
        signals = service.get_all(skip=skip, limit=limit)
        return [TradingSignalSchema.from_orm(signal) for signal in signals]
    except Exception as e:
        logger.error(f"Failed to list signals: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list signals",
        )


@router.get(
    "/{signal_id}",
    response_model=TradingSignalSchema,
    summary="Get signal details",
)
async def get_signal(
    signal_id: UUID,
    service: TradingSignalService = Depends(get_signal_service),
) -> TradingSignalSchema:
    """
    Retrieve a specific signal by ID.

    Args:
        signal_id: Signal UUID.
        service: Trading signal service dependency.

    Returns:
        Signal details.

    Raises:
        HTTPException: If signal not found.
    """
    signal = service.get(signal_id)
    if not signal:
        logger.warning(f"Signal not found: {signal_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Signal {signal_id} not found",
        )
    return TradingSignalSchema.from_orm(signal)


@router.delete(
    "/{signal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a signal",
)
async def delete_signal(
    signal_id: UUID,
    service: TradingSignalService = Depends(get_signal_service),
) -> None:
    """
    Delete a trading signal.

    Args:
        signal_id: Signal UUID.
        service: Trading signal service dependency.

    Raises:
        HTTPException: If signal not found.
    """
    try:
        if not service.delete(signal_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Signal {signal_id} not found",
            )
    except Exception as e:
        logger.error(f"Failed to delete signal: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete signal",
        )


@router.get(
    "/by-symbol/{symbol}",
    response_model=List[TradingSignalSchema],
    summary="Get signals for a symbol",
)
async def get_signals_by_symbol(
    symbol: str,
    skip: int = 0,
    limit: int = 50,
    service: TradingSignalService = Depends(get_signal_service),
) -> List[TradingSignalSchema]:
    """
    Get all signals for a specific trading symbol.

    Args:
        symbol: Trading pair symbol (e.g., BTC/USD).
        skip: Number of signals to skip.
        limit: Maximum number of signals to return.
        service: Trading signal service dependency.

    Returns:
        List of signals for the symbol.
    """
    try:
        signals = service.get_by_symbol(symbol, skip=skip, limit=limit)
        return [TradingSignalSchema.from_orm(signal) for signal in signals]
    except Exception as e:
        logger.error(f"Failed to list signals by symbol: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list signals",
        )


@router.get(
    "/by-type/{signal_type}",
    response_model=List[TradingSignalSchema],
    summary="Get signals by type",
)
async def get_signals_by_type(
    signal_type: str,
    skip: int = 0,
    limit: int = 50,
    service: TradingSignalService = Depends(get_signal_service),
) -> List[TradingSignalSchema]:
    """
    Get signals by type (buy, sell, hold).

    Args:
        signal_type: Signal type ('buy', 'sell', or 'hold').
        skip: Number of signals to skip.
        limit: Maximum number of signals to return.
        service: Trading signal service dependency.

    Returns:
        List of signals with matching type.
    """
    if signal_type not in ["buy", "sell", "hold"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid signal type. Must be 'buy', 'sell', or 'hold'",
        )

    try:
        signals = service.get_by_type(signal_type, skip=skip, limit=limit)
        return [TradingSignalSchema.from_orm(signal) for signal in signals]
    except Exception as e:
        logger.error(f"Failed to list signals by type: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list signals",
        )


@router.get(
    "/unexecuted/pending",
    response_model=List[TradingSignalSchema],
    summary="Get unexecuted signals",
)
async def get_unexecuted_signals(
    skip: int = 0,
    limit: int = 50,
    service: TradingSignalService = Depends(get_signal_service),
) -> List[TradingSignalSchema]:
    """
    Get signals that haven't been executed as orders yet.

    Args:
        skip: Number of signals to skip.
        limit: Maximum number of signals to return.
        service: Trading signal service dependency.

    Returns:
        List of unexecuted signals.
    """
    try:
        signals = service.get_unexecuted_signals(skip=skip, limit=limit)
        return [TradingSignalSchema.from_orm(signal) for signal in signals]
    except Exception as e:
        logger.error(f"Failed to list unexecuted signals: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list signals",
        )


@router.get(
    "/recent/by-hours",
    response_model=List[TradingSignalSchema],
    summary="Get recent signals",
)
async def get_recent_signals(
    hours: int = Query(24, ge=1, le=720),
    skip: int = 0,
    limit: int = 50,
    service: TradingSignalService = Depends(get_signal_service),
) -> List[TradingSignalSchema]:
    """
    Get signals generated within the last N hours.

    Args:
        hours: Number of hours to look back (1-720).
        skip: Number of signals to skip.
        limit: Maximum number of signals to return.
        service: Trading signal service dependency.

    Returns:
        List of recent signals.
    """
    try:
        signals = service.get_recent_signals(hours=hours, skip=skip, limit=limit)
        return [TradingSignalSchema.from_orm(signal) for signal in signals]
    except Exception as e:
        logger.error(f"Failed to list recent signals: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list signals",
        )


@router.get(
    "/confidence/high-confidence",
    response_model=List[TradingSignalSchema],
    summary="Get high-confidence signals",
)
async def get_high_confidence_signals(
    min_confidence: float = Query(0.75, ge=0.0, le=1.0),
    skip: int = 0,
    limit: int = 50,
    service: TradingSignalService = Depends(get_signal_service),
) -> List[TradingSignalSchema]:
    """
    Get signals with confidence above threshold.

    Args:
        min_confidence: Minimum confidence threshold (0.0-1.0).
        skip: Number of signals to skip.
        limit: Maximum number of signals to return.
        service: Trading signal service dependency.

    Returns:
        List of high-confidence signals.
    """
    try:
        signals = service.get_high_confidence_signals(
            min_confidence=min_confidence, skip=skip, limit=limit
        )
        return [TradingSignalSchema.from_orm(signal) for signal in signals]
    except ValueError as e:
        logger.warning(f"Invalid confidence threshold: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Failed to list high-confidence signals: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list signals",
        )


@router.post(
    "/{signal_id}/mark-executed",
    response_model=TradingSignalSchema,
    summary="Mark signal as executed",
)
async def mark_signal_executed(
    signal_id: UUID,
    service: TradingSignalService = Depends(get_signal_service),
) -> TradingSignalSchema:
    """
    Mark a signal as executed (converted to order).

    Args:
        signal_id: Signal UUID.
        service: Trading signal service dependency.

    Returns:
        Updated signal marked as executed.

    Raises:
        HTTPException: If signal not found.
    """
    try:
        signal = service.mark_executed(signal_id)
        if not signal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Signal {signal_id} not found",
            )
        return TradingSignalSchema.from_orm(signal)
    except Exception as e:
        logger.error(f"Failed to mark signal as executed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark signal as executed",
        )


@router.get(
    "/stats/summary",
    summary="Get signal statistics",
)
async def get_signal_statistics(
    service: TradingSignalService = Depends(get_signal_service),
) -> dict:
    """
    Get overall statistics about signals in the system.

    Args:
        service: Trading signal service dependency.

    Returns:
        Signal statistics dictionary.
    """
    try:
        stats = service.get_signal_statistics()
        return stats
    except Exception as e:
        logger.error(f"Failed to get signal statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get statistics",
        )
