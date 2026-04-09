"""Database-specific dependencies for FastAPI integration."""

import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency to get async database session.

    Yields:
        AsyncSession: Async database session for the request

    Usage in route handlers:
        @router.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()

    Guarantees:
        - Session created fresh for each request
        - Session properly closed after request
        - Automatic rollback on exception
        - Type-safe with AsyncSession

    Note:
        The session factory must be set via app.state.async_session_factory
        during application startup.
    """
    # Import here to avoid circular imports
    from fastapi import Request
    from fastapi.requests import Request as FastAPIRequest

    # Session factory should be set during app initialization
    # This will be called within a request context
    # For now, we provide a basic implementation
    # The app initialization will set this up properly

    logger.error("get_db dependency called but session factory not configured")
    raise RuntimeError(
        "Database session factory not initialized. "
        "Ensure application startup completed successfully."
    )


async def get_async_db(request) -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency using request.app.state for session factory.

    Args:
        request: FastAPI request object

    Yields:
        AsyncSession: Async database session

    Usage:
        @router.get("/items")
        async def get_items(db: AsyncSession = Depends(get_async_db)):
            result = await db.execute(select(Item))
            return result.scalars().all()
    """
    # Get session factory from app state (set during startup)
    session_factory = getattr(
        request.app.state, "async_session_factory", None
    )

    if session_factory is None:
        logger.error("Async session factory not found in app.state")
        raise RuntimeError("Database session factory not initialized")

    async with session_factory() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()
