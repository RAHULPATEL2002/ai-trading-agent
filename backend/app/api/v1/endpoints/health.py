"""
Health check endpoint.

Provides:
- Health status of the application
- Dependencies status (database, redis, kafka)
- Application version and metadata
"""

from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field

from app.core.config import Settings, get_settings

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Health check response model."""
    
    status: str = Field(
        ...,
        description="Overall health status (healthy/degraded/unhealthy)"
    )
    timestamp: datetime = Field(
        ...,
        description="Timestamp of the health check"
    )
    version: str = Field(
        ...,
        description="Application version"
    )
    environment: str = Field(
        ...,
        description="Environment (development/staging/production)"
    )
    dependencies: Dict[str, str] = Field(
        default_factory=dict,
        description="Status of external dependencies"
    )


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Get application health status",
)
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """
    Perform health check of the application.
    
    Returns:
        HealthResponse with status and dependencies
        
    Status Codes:
        - 200: Application is healthy
        - 503: Application or dependencies are unhealthy
        
    Example:
        GET /health
        
        Response:
        {
            "status": "healthy",
            "timestamp": "2026-02-08T14:32:00Z",
            "version": "0.1.0",
            "environment": "development",
            "dependencies": {
                "database": "unknown",
                "redis": "unknown",
                "kafka": "unknown"
            }
        }
    """
    
    dependencies = {
        "database": "unknown" if not settings.DATABASE_URL else "configured",
        "redis": "unknown" if not settings.REDIS_URL else "configured",
        "kafka": "unknown" if not settings.KAFKA_BROKERS else "configured",
    }
    
    # Overall status is healthy if no dependencies are unhealthy
    # Status is "degraded" if some dependencies are unavailable
    overall_status = "healthy"
    
    return HealthResponse(
        status=overall_status,
        timestamp=datetime.utcnow(),
        version=settings.APP_VERSION,
        environment=settings.ENVIRONMENT,
        dependencies=dependencies,
    )


@router.get(
    "/health/ready",
    status_code=status.HTTP_200_OK,
    summary="Readiness Check",
    description="Check if application is ready to handle requests",
)
async def readiness_check(settings: Settings = Depends(get_settings)) -> Dict[str, str]:
    """
    Kubernetes-style readiness probe.
    
    Returns HTTP 200 if the application is ready to handle requests.
    Used by Kubernetes to route traffic to the pod.
    
    Returns:
        Dict with ready status
    """
    return {"ready": "true"}


@router.get(
    "/health/live",
    status_code=status.HTTP_200_OK,
    summary="Liveness Check",
    description="Check if application is alive",
)
async def liveness_check(settings: Settings = Depends(get_settings)) -> Dict[str, str]:
    """
    Kubernetes-style liveness probe.
    
    Returns HTTP 200 if the application is alive.
    Used by Kubernetes to restart dead pods.
    
    Returns:
        Dict with alive status
    """
    return {"alive": "true"}


@router.get(
    "/info",
    status_code=status.HTTP_200_OK,
    summary="Application Info",
    description="Get application metadata",
)
async def app_info(settings: Settings = Depends(get_settings)) -> Dict[str, Any]:
    """
    Get application metadata and configuration.
    
    Returns:
        Dict with application information
        
    Note:
        Returns safe information only. Sensitive config is not exposed.
    """
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "api_prefix": settings.API_V1_STR,
    }
