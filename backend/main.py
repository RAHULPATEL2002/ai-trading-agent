"""
FastAPI application entry point.

This module serves as the main entry point for running the application.
Run with: uvicorn main:app --reload
"""

import logging
from contextlib import asynccontextmanager

from app import create_app

# Create the FastAPI application
app = create_app()

# Get logger
logger = logging.getLogger(__name__)


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint.
    
    Returns:
        Welcome message and API information
    """
    from app.core import get_settings
    settings = get_settings()
    
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "api_docs": "/docs",
        "api_v1": settings.API_V1_STR,
    }


if __name__ == "__main__":
    """
    Run the application directly.
    
    Note: For production, use uvicorn from command line:
        uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
    
    For development:
        uvicorn main:app --reload
    """
    import uvicorn
    from app.core import get_settings
    
    settings = get_settings()
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level=settings.LOG_LEVEL.lower(),
    )
