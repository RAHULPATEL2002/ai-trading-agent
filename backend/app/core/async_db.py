"""
Async database configuration and session management.

This module provides async SQLAlchemy setup for PostgreSQL with:
- Async engine with connection pooling
- AsyncSession factory for request-scoped sessions
- Base declarative model for ORM models
- FastAPI dependency injection
"""

import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import settings

logger = logging.getLogger(__name__)

# Base class for all ORM models
Base = declarative_base()


def _construct_database_url() -> str:
    """
    Construct database URL from settings with async driver.

    Returns:
        str: Complete async database URL

    Note:
        Converts standard postgresql:// to postgresql+asyncpg://
    """
    db_url = settings.DATABASE_URL
    
    if db_url.startswith("postgresql://"):
        # Convert to async driver
        db_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif db_url.startswith("sqlite://"):
        # Convert to async SQLite driver
        db_url = db_url.replace("sqlite://", "sqlite+aiosqlite://", 1)
    
    return db_url


async def get_async_engine():
    """
    Create and configure async SQLAlchemy engine.

    Returns:
        AsyncEngine: Configured async database engine

    Configuration:
        - echo: Log SQL statements in debug mode
        - pool_size: Number of connections to maintain
        - max_overflow: Additional overflow connections
        - pool_pre_ping: Test connections before use
        - pool_recycle: Recycle stale connections
        - NullPool for testing, QueuePool for production
    """
    db_url = _construct_database_url()
    
    # Determine pool class
    pool_class = NullPool if "sqlite" in db_url else QueuePool
    
    engine = create_async_engine(
        url=db_url,
        echo=settings.DEBUG,
        future=True,
        pool_class=pool_class,
        pool_size=20,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=3600,  # Recycle connections every hour
    )
    
    logger.info(f"Async database engine created: {settings.ENVIRONMENT}")
    return engine


# Create async session factory (will be initialized on app startup)
async_session_factory: async_sessionmaker = None


async def init_async_db(engine) -> None:
    """
    Initialize async database by creating all tables.

    Args:
        engine: AsyncEngine instance

    Note:
        Should be called during application startup event.
    """
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")
        raise


async def drop_async_db(engine) -> None:
    """
    Drop all database tables.

    Args:
        engine: AsyncEngine instance

    WARNING:
        This is destructive and should only be used in development/testing.
    """
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        logger.warning("Database tables dropped")
    except Exception as e:
        logger.error(f"Failed to drop database tables: {e}")
        raise


async def close_async_db(engine) -> None:
    """
    Close database engine and dispose of connections.

    Args:
        engine: AsyncEngine instance

    Note:
        Should be called during application shutdown event.
    """
    try:
        await engine.dispose()
        logger.info("Database engine closed")
    except Exception as e:
        logger.error(f"Error closing database: {e}")
        raise


async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI to get async database session.

    Yields:
        AsyncSession: Database session for the request

    Usage:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_async_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()

    Guarantees:
        - Session is properly closed after use
        - Rollback on exception
        - Safe async context handling
    """
    if async_session_factory is None:
        raise RuntimeError("Async session factory not initialized. Call setup_async_db first.")
    
    async with async_session_factory() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


async def setup_async_db(engine) -> async_sessionmaker:
    """
    Setup async database session factory.

    Args:
        engine: AsyncEngine instance

    Returns:
        async_sessionmaker: Session factory for use in the application

    Note:
        This should be called during application initialization.
    """
    global async_session_factory
    
    async_session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )
    
    logger.info("Async session factory initialized")
    return async_session_factory
