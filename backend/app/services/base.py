"""Business logic service classes."""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional

T = TypeVar("T")


class BaseService(ABC, Generic[T]):
    """
    Base service class for business logic.
    
    Provides common CRUD operations interface that can be implemented
    by specific services. Designed for dependency injection.
    """
    
    @abstractmethod
    async def get_by_id(self, item_id: int) -> Optional[T]:
        """Get item by ID."""
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 10) -> List[T]:
        """Get all items with pagination."""
        pass
    
    @abstractmethod
    async def create(self, obj_in: T) -> T:
        """Create new item."""
        pass
    
    @abstractmethod
    async def update(self, item_id: int, obj_in: T) -> Optional[T]:
        """Update existing item."""
        pass
    
    @abstractmethod
    async def delete(self, item_id: int) -> bool:
        """Delete item."""
        pass


class BaseHealthService(BaseService):
    """
    Base service for health checks and system status.
    
    Can be extended to check actual dependencies like database, redis, etc.
    """
    
    async def get_by_id(self, item_id: int) -> Optional[dict]:
        """Not applicable for health service."""
        return None
    
    async def get_all(self, skip: int = 0, limit: int = 10) -> List[dict]:
        """Not applicable for health service."""
        return []
    
    async def create(self, obj_in) -> dict:
        """Not applicable for health service."""
        return {}
    
    async def update(self, item_id: int, obj_in) -> Optional[dict]:
        """Not applicable for health service."""
        return None
    
    async def delete(self, item_id: int) -> bool:
        """Not applicable for health service."""
        return False
    
    async def check_health(self) -> dict:
        """
        Check application and dependencies health.
        
        Returns:
            dict: Health status information
        """
        return {
            "status": "healthy",
            "dependencies": {}
        }
