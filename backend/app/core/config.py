"""
Application configuration management using Pydantic.

This module provides the centralized configuration for the entire application,
supporting different environments (dev, staging, prod) with environment-based
overrides.
"""

from typing import Optional, List
from functools import lru_cache

from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class Settings(BaseSettings):
    """
    Application settings with support for environment variable overrides.
    
    Environment variables take precedence over default values.
    Use .env file for development or environment variables in production.
    """
    
    # Application
    APP_NAME: str = Field(
        default="Trading Platform API",
        description="Application name"
    )
    APP_VERSION: str = Field(
        default="0.1.0",
        description="Application version"
    )
    DEBUG: bool = Field(
        default=False,
        description="Enable debug mode"
    )
    ENVIRONMENT: str = Field(
        default="development",
        description="Environment (development, staging, production)",
        pattern="^(development|staging|production)$"
    )
    
    # Server
    HOST: str = Field(
        default="0.0.0.0",
        description="Server host"
    )
    PORT: int = Field(
        default=8000,
        description="Server port",
        ge=1,
        le=65535
    )
    RELOAD: bool = Field(
        default=True,
        description="Enable auto-reload (dev only)"
    )
    WORKERS: int = Field(
        default=4,
        description="Number of worker processes",
        ge=1,
        le=64
    )
    
    # API
    API_V1_STR: str = Field(
        default="/api/v1",
        description="API v1 prefix"
    )
    ALLOWED_ORIGINS: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:8000",
        ],
        description="CORS allowed origins"
    )
    
    # Database (placeholder - will be configured later)
    DATABASE_URL: Optional[str] = Field(
        default=None,
        description="Database connection URL"
    )
    DATABASE_POOL_SIZE: int = Field(
        default=20,
        description="Database connection pool size",
        ge=5,
        le=100
    )
    DATABASE_MAX_OVERFLOW: int = Field(
        default=10,
        description="Database max overflow connections",
        ge=1,
        le=50
    )
    
    # Redis (placeholder - will be configured later)
    REDIS_URL: Optional[str] = Field(
        default=None,
        description="Redis connection URL"
    )
    REDIS_DB: int = Field(
        default=0,
        description="Redis database number",
        ge=0,
        le=15
    )
    REDIS_TIMEOUT: int = Field(
        default=5,
        description="Redis connection timeout seconds",
        ge=1,
        le=60
    )
    
    # Kafka (placeholder - will be configured later)
    KAFKA_BROKERS: Optional[str] = Field(
        default=None,
        description="Kafka brokers (comma-separated)"
    )
    KAFKA_CONSUMER_GROUP: str = Field(
        default="trading-platform",
        description="Kafka consumer group"
    )
    
    # Logging
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level",
        pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$"
    )
    LOG_FILE: Optional[str] = Field(
        default="logs/app.log",
        description="Log file path"
    )
    LOG_FILE_MAX_BYTES: int = Field(
        default=10485760,  # 10MB
        description="Log file max size in bytes",
        ge=1048576,  # 1MB minimum
        le=104857600  # 100MB maximum
    )
    LOG_FILE_BACKUP_COUNT: int = Field(
        default=10,
        description="Number of backup log files",
        ge=1,
        le=30
    )
    
    # Security (placeholder - will be configured later)
    SECRET_KEY: Optional[str] = Field(
        default=None,
        description="Secret key for JWT signing"
    )
    ALGORITHM: str = Field(
        default="HS256",
        description="JWT algorithm"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        description="Access token expiration in minutes",
        ge=5,
        le=1440
    )
    
    # Features
    ENABLE_DOCS: bool = Field(
        default=True,
        description="Enable API documentation endpoints"
    )
    ENABLE_HEALTH_CHECK: bool = Field(
        default=True,
        description="Enable health check endpoint"
    )
    
    # Performance
    REQUEST_TIMEOUT: int = Field(
        default=30,
        description="Request timeout in seconds",
        ge=1,
        le=300
    )
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # Ignore extra environment variables
    )
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"
    
    @property
    def is_staging(self) -> bool:
        """Check if running in staging environment."""
        return self.ENVIRONMENT == "staging"
    
    def get_database_url(self) -> str:
        """Get database URL or raise error if not configured."""
        if not self.DATABASE_URL:
            raise ValueError(
                "DATABASE_URL not configured. Set environment variable or .env file."
            )
        return self.DATABASE_URL
    
    def get_redis_url(self) -> str:
        """Get Redis URL or raise error if not configured."""
        if not self.REDIS_URL:
            raise ValueError(
                "REDIS_URL not configured. Set environment variable or .env file."
            )
        return self.REDIS_URL
    
    def get_kafka_brokers(self) -> List[str]:
        """Get Kafka brokers list."""
        if not self.KAFKA_BROKERS:
            return []
        return [broker.strip() for broker in self.KAFKA_BROKERS.split(",")]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Returns:
        Settings: Cached settings instance
        
    Note:
        Uses @lru_cache for efficient singleton pattern.
        In tests, clear cache with get_settings.cache_clear()
    """
    return Settings()

# Create module-level settings instance for direct imports
settings = get_settings()

__all__ = ["Settings", "settings", "get_settings"]