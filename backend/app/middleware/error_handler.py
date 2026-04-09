"""
Error handling middleware for FastAPI application.

Provides:
- Centralized exception handling
- Structured error responses
- Logging of errors
- HTTP status code mapping
"""

import logging
from typing import Callable

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


async def exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    Handle application exceptions.
    
    Args:
        request: HTTP request
        exc: Application exception
        
    Returns:
        JSONResponse with error details
    """
    logger.error(
        f"Application error",
        extra={
            "status_code": exc.status_code,
            "message": exc.message,
            "path": request.url.path,
            "method": request.method,
            "context": exc.context,
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "message": exc.message,
                "detail": exc.detail,
                "status_code": exc.status_code,
            }
        },
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle Pydantic validation errors.
    
    Args:
        request: HTTP request
        exc: Validation error
        
    Returns:
        JSONResponse with validation errors
    """
    logger.warning(
        f"Validation error",
        extra={
            "path": request.url.path,
            "method": request.method,
            "errors": exc.errors(),
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "message": "Validation error",
                "detail": "Request validation failed",
                "status_code": 422,
                "errors": exc.errors(),
            }
        },
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Handle unexpected exceptions.
    
    Args:
        request: HTTP request
        exc: Unexpected exception
        
    Returns:
        JSONResponse with error details
    """
    logger.exception(
        f"Unexpected error",
        extra={
            "path": request.url.path,
            "method": request.method,
            "error_type": type(exc).__name__,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "message": "Internal server error",
                "detail": "An unexpected error occurred",
                "status_code": 500,
            }
        },
    )
