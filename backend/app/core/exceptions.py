"""
Custom exception classes for the application.

Provides structured exception handling with HTTP status codes and detail messages.
"""

from typing import Any, Optional


class AppException(Exception):
    """Base exception for all application exceptions."""
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        detail: Optional[str] = None,
        **kwargs: Any
    ):
        """
        Initialize application exception.
        
        Args:
            message: Main error message
            status_code: HTTP status code
            detail: Additional detail message
            **kwargs: Additional context data
        """
        self.message = message
        self.status_code = status_code
        self.detail = detail or message
        self.context = kwargs
        super().__init__(self.message)


class ValidationException(AppException):
    """Raised when input validation fails."""
    
    def __init__(self, message: str, detail: Optional[str] = None, **kwargs: Any):
        super().__init__(
            message=message,
            status_code=422,  # Unprocessable Entity
            detail=detail,
            **kwargs
        )


class AuthenticationException(AppException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str = "Authentication failed", **kwargs: Any):
        super().__init__(
            message=message,
            status_code=401,  # Unauthorized
            **kwargs
        )


class AuthorizationException(AppException):
    """Raised when user lacks required permissions."""
    
    def __init__(self, message: str = "Insufficient permissions", **kwargs: Any):
        super().__init__(
            message=message,
            status_code=403,  # Forbidden
            **kwargs
        )


class ResourceNotFoundException(AppException):
    """Raised when a requested resource is not found."""
    
    def __init__(
        self,
        resource_type: str,
        resource_id: Any,
        **kwargs: Any
    ):
        message = f"{resource_type} with id '{resource_id}' not found"
        super().__init__(
            message=message,
            status_code=404,  # Not Found
            **kwargs
        )


class ConflictException(AppException):
    """Raised when there's a conflict (e.g., duplicate resource)."""
    
    def __init__(self, message: str, **kwargs: Any):
        super().__init__(
            message=message,
            status_code=409,  # Conflict
            **kwargs
        )


class RateLimitException(AppException):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded", **kwargs: Any):
        super().__init__(
            message=message,
            status_code=429,  # Too Many Requests
            **kwargs
        )


class ServiceUnavailableException(AppException):
    """Raised when a service is temporarily unavailable."""
    
    def __init__(self, service: str, **kwargs: Any):
        message = f"Service '{service}' is temporarily unavailable"
        super().__init__(
            message=message,
            status_code=503,  # Service Unavailable
            **kwargs
        )


class InternalServerException(AppException):
    """Raised for unhandled internal errors."""
    
    def __init__(
        self,
        message: str = "An unexpected error occurred",
        **kwargs: Any
    ):
        super().__init__(
            message=message,
            status_code=500,  # Internal Server Error
            **kwargs
        )
