"""Core package initialization."""

from app.core.config import Settings, get_settings
from app.core.database import (
    Base,
    drop_db,
    get_database_engine,
    get_db_session,
    get_db_session as get_db_session_factory,
    get_session_factory,
    init_db,
)
from app.core.db_init import initialize_database, shutdown_database
from app.core.db_dependencies import get_db, get_async_db
from app.core.exceptions import (
    AppException,
    ValidationException,
    AuthenticationException,
    AuthorizationException,
    ResourceNotFoundException,
    ConflictException,
    RateLimitException,
    ServiceUnavailableException,
    InternalServerException,
)
from app.core.dependencies import (
    Container,
    get_container,
    get_settings_dependency,
    get_container_dependency,
    get_redis_client,
)
from app.core.logging import setup_logging, get_logger

__all__ = [
    # Config
    "Settings",
    "get_settings",
    # Database - Legacy
    "Base",
    "get_database_engine",
    "get_session_factory",
    "get_db_session_factory",
    "init_db",
    "drop_db",
    # Database - Async
    "initialize_database",
    "shutdown_database",
    "get_db",
    "get_async_db",
    "get_db_session_factory",
    "get_db_session",
    "init_db",
    "drop_db",
    # Exceptions
    "AppException",
    "ValidationException",
    "AuthenticationException",
    "AuthorizationException",
    "ResourceNotFoundException",
    "ConflictException",
    "RateLimitException",
    "ServiceUnavailableException",
    "InternalServerException",
    # Dependencies
    "Container",
    "get_container",
    "get_settings_dependency",
    "get_container_dependency",
    "get_redis_client",
    # Logging
    "setup_logging",
    "get_logger",
]

__all__ = [
    # Config
    "Settings",
    "get_settings",
    # Database
    "Base",
    "get_database_engine",
    "get_session_factory",
    "get_db_session_factory",
    "init_db",
    "drop_db",
    # Exceptions
    "AppException",
    "ValidationException",
    "AuthenticationException",
    "AuthorizationException",
    "ResourceNotFoundException",
    "ConflictException",
    "RateLimitException",
    "ServiceUnavailableException",
    "InternalServerException",
    # Dependencies
    "Container",
    "get_container",
    "get_settings_dependency",
    "get_container_dependency",
    "get_db_session",
    "get_redis_client",
    # Logging
    "setup_logging",
    "get_logger",
]
