"""Application package initialization."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI


def create_app() -> FastAPI:
    """
    Factory function to create and configure the FastAPI application.
    
    Returns:
        FastAPI: Configured application instance
    """
    from app.core import setup_logging, get_settings
    from app.core.db_init import initialize_database, shutdown_database
    from app.core.dependencies import get_container
    from app.middleware import (
        add_cors_middleware,
        exception_handler,
        validation_exception_handler,
        general_exception_handler,
        RequestLoggingMiddleware,
        RequestIDMiddleware,
    )
    from app.core.exceptions import AppException
    from fastapi.exceptions import RequestValidationError
    from app.api import api_v1_router
    
    # Get logger
    logger = logging.getLogger(__name__)
    
    # Get settings
    settings = get_settings()
    
    # Setup logging
    setup_logging(settings)
    
    # Define lifespan context manager for startup/shutdown
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        """
        FastAPI lifespan context manager for startup and shutdown events.
        
        Handles:
        - Database initialization
        - Connection setup
        - Cleanup on shutdown
        """
        # Startup
        logger.info(f"Starting {settings.APP_NAME} ({settings.ENVIRONMENT})")
        
        try:
            # Initialize async database
            engine, async_session_factory = await initialize_database()
            
            # Store in app state for access throughout application
            app.state.async_engine = engine
            app.state.async_session_factory = async_session_factory
            app.state.container = get_container()
            
            logger.info(f"{settings.APP_NAME} started successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize application: {e}")
            raise
        
        # Yield to application runtime
        yield
        
        # Shutdown
        logger.info(f"Shutting down {settings.APP_NAME}")
        
        try:
            if hasattr(app.state, "async_engine"):
                await shutdown_database(app.state.async_engine)
            logger.info(f"{settings.APP_NAME} shutdown complete")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    # Create app with lifespan
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        docs_url="/docs" if settings.ENABLE_DOCS else None,
        redoc_url="/redoc" if settings.ENABLE_DOCS else None,
        openapi_url="/openapi.json" if settings.ENABLE_DOCS else None,
        lifespan=lifespan,
    )
    
    # Add middleware
    add_cors_middleware(app, settings)
    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    
    # Add exception handlers
    app.add_exception_handler(AppException, exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
    
    # Include routers
    app.include_router(api_v1_router)
    
    return app
