"""API routes configuration for v1."""

from fastapi import APIRouter

from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.orders import router as orders_router
from app.api.v1.endpoints.positions import router as positions_router
from app.api.v1.endpoints.signals import router as signals_router
from app.api.v1.endpoints.backtest import router as backtest_router

# Create API router
router = APIRouter(prefix="/api/v1")

# Include all endpoint routers
router.include_router(health_router)
router.include_router(orders_router)
router.include_router(positions_router)
router.include_router(signals_router)
router.include_router(backtest_router)

__all__ = ["router"]
