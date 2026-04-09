"""
Dependency injection container and utilities.

Provides:
- Service container for managing dependencies
- Database session dependency
- Configuration dependency
- Utility functions for common dependencies
"""

from typing import Generator, Optional, Any
from functools import lru_cache

from app.core.config import Settings, get_settings


class Container:
    """
    Dependency injection container for managing application services.
    
    This class provides centralized management of all application dependencies
    like database sessions, redis clients, external services, etc.
    
    Can be extended to add service instances like:
    - Database connections
    - Redis clients
    - External API clients
    - Business logic services
    """
    
    def __init__(self):
        """Initialize the dependency container."""
        self._settings: Optional[Settings] = None
        self._services: dict[str, Any] = {}
    
    @property
    def settings(self) -> Settings:
        """
        Get application settings.
        
        Returns:
            Settings: Application configuration
        """
        if self._settings is None:
            self._settings = get_settings()
        return self._settings
    
    def register(self, name: str, service: Any) -> None:
        """
        Register a service in the container.
        
        Args:
            name: Service name/key
            service: Service instance or factory function
            
        Example:
            container.register("db", Database())
            container.register("cache", lambda: Redis())
        """
        self._services[name] = service
    
    def get(self, name: str) -> Any:
        """
        Get a service from the container.
        
        Args:
            name: Service name
            
        Returns:
            Any: Service instance
            
        Raises:
            KeyError: If service not found
        """
        if name not in self._services:
            raise KeyError(f"Service '{name}' not registered in container")
        
        service = self._services[name]
        
        # If it's a callable (factory), call it
        if callable(service) and not isinstance(service, type):
            return service()
        
        return service
    
    def has(self, name: str) -> bool:
        """Check if a service is registered."""
        return name in self._services
    
    def clear(self) -> None:
        """Clear all registered services."""
        self._services.clear()


# Global container instance
@lru_cache(maxsize=1)
def get_container() -> Container:
    """
    Get the global dependency container.
    
    Returns:
        Container: Global dependency injection container
    """
    return Container()


# Common dependency functions for FastAPI Depends()

def get_settings_dependency() -> Settings:
    """
    Dependency for getting application settings.
    
    Usage in FastAPI:
        @app.get("/")
        async def example(settings: Settings = Depends(get_settings_dependency)):
            return {"version": settings.APP_VERSION}
    """
    return get_settings()


async def get_container_dependency() -> Container:
    """
    Dependency for getting the service container.
    
    Usage in FastAPI:
        @app.get("/")
        async def example(container: Container = Depends(get_container_dependency)):
            service = container.get("my_service")
    """
    return get_container()


# Placeholder dependencies for future database/cache integration

async def get_db_session() -> Generator:
    """
    Dependency for database session.
    
    Returns a generator that yields a database session.
    FastAPI will automatically cleanup after request.
    
    TODO: Implement with SQLAlchemy once database is configured
    
    Usage in FastAPI:
        @app.get("/")
        async def example(db = Depends(get_db_session)):
            # Use db session
            pass
    """
    # Placeholder - will be implemented with actual database
    yield None


async def get_redis_client():
    """
    Dependency for Redis client.
    
    TODO: Implement once Redis is configured
    
    Usage in FastAPI:
        @app.get("/")
        async def example(redis = Depends(get_redis_client)):
            # Use redis client
            pass
    """
    # Placeholder - will be implemented with actual Redis
    yield None
