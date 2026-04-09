"""Database configuration and session management for the trading platform."""

import logging
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings

logger = logging.getLogger(__name__)

# SQLAlchemy declarative base for ORM models
Base = declarative_base()


def get_database_engine(settings: Settings) -> Engine:
    """
    Create and configure SQLAlchemy database engine.

    Args:
        settings: Application settings containing database URL.

    Returns:
        Configured SQLAlchemy Engine instance.

    Raises:
        ValueError: If database URL is not configured.
    """
    if not settings.DATABASE_URL:
        raise ValueError("DATABASE_URL is required in settings")

    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.is_development(),
        pool_pre_ping=True,  # Test connections before using them
        pool_recycle=3600,  # Recycle connections after 1 hour
        connect_args={
            "connect_timeout": 10,
        }
        if settings.DATABASE_URL.startswith("postgresql")
        else {},
    )

    # Log database events in development
    if settings.is_development():

        @event.listens_for(Engine, "connect")
        def receive_connect(dbapi_conn, connection_record):  # type: ignore
            """Log when database connections are established."""
            logger.debug("Database connection established")

        @event.listens_for(Engine, "close")
        def receive_close(dbapi_conn, connection_record):  # type: ignore
            """Log when database connections are closed."""
            logger.debug("Database connection closed")

    return engine


def get_session_factory(engine: Engine) -> sessionmaker:
    """
    Create a session factory bound to the database engine.

    Args:
        engine: SQLAlchemy Engine instance.

    Returns:
        Session factory bound to the engine.
    """
    return sessionmaker(
        bind=engine,
        class_=Session,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )


def get_db_session(session_factory: sessionmaker) -> Generator[Session, None, None]:
    """
    Dependency function to get database session for FastAPI endpoints.

    Args:
        session_factory: SQLAlchemy session factory.

    Yields:
        Database session.

    Example:
        @router.get("/users")
        async def get_users(db: Session = Depends(get_db_session)):
            return db.query(User).all()
    """
    session = session_factory()
    try:
        yield session
    except Exception as e:
        logger.error(f"Database error: {str(e)}")
        session.rollback()
        raise
    finally:
        session.close()


def init_db(engine: Engine) -> None:
    """
    Initialize database by creating all tables.

    Should be called at application startup.

    Args:
        engine: SQLAlchemy Engine instance.
    """
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {str(e)}")
        raise


def drop_db(engine: Engine) -> None:
    """
    Drop all database tables.

    WARNING: This is destructive and should only be used in development/testing.

    Args:
        engine: SQLAlchemy Engine instance.
    """
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("Database tables dropped successfully")
    except Exception as e:
        logger.error(f"Failed to drop database tables: {str(e)}")
        raise
