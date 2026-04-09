"""
Database initialization utilities for application startup and shutdown.

This module provides functions to initialize and cleanup the database
during FastAPI application lifecycle events.
"""

import logging
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, async_sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)


async def initialize_database() -> tuple[AsyncEngine, async_sessionmaker]:
    """
    Initialize async database engine and session factory.

    Returns:
        tuple: (AsyncEngine, async_sessionmaker) instances

    Raises:
        ValueError: If DATABASE_URL is not configured

    Note:
        This should be called during application startup.
    """
    if not settings.DATABASE_URL:
        raise ValueError("DATABASE_URL must be configured in environment")

    # Convert sync URL to async URL if needed
    db_url = settings.DATABASE_URL
    if db_url.startswith("postgresql://"):
        db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif db_url.startswith("sqlite://"):
        db_url = db_url.replace("sqlite://", "sqlite+aiosqlite://", 1)

    logger.info(f"Initializing database: {settings.ENVIRONMENT}")

    # Determine if using SQLite (which doesn't support pool_size/max_overflow)
    is_sqlite = "sqlite" in db_url.lower()
    
    # Create async engine with conditional pool parameters
    engine_kwargs = {
        "url": db_url,
        "echo": settings.DEBUG,
        "future": True,
        "pool_pre_ping": True,
        "pool_recycle": 3600,
    }
    
    # Only add pool parameters for non-SQLite databases
    if not is_sqlite:
        engine_kwargs["pool_size"] = settings.DATABASE_POOL_SIZE
        engine_kwargs["max_overflow"] = settings.DATABASE_MAX_OVERFLOW
    
    engine: AsyncEngine = create_async_engine(**engine_kwargs)

    # Create session factory
    async_session_factory = async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )

    # Create tables
    from app.db.base import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database initialized successfully")
    return engine, async_session_factory


async def shutdown_database(engine: AsyncEngine) -> None:
    """
    Shutdown database engine and close connections.

    Args:
        engine: AsyncEngine instance to close

    Note:
        This should be called during application shutdown.
    """
    try:
        logger.info("Closing database connections")
        await engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error during database shutdown: {e}")
        raise
