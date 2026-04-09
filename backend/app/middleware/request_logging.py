"""
Request/response logging middleware.

Provides:
- Request logging with method, path, and user agent
- Response logging with status code and duration
- Request ID tracking for correlation
"""

import logging
import time
import uuid
from typing import Callable

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging incoming requests and outgoing responses."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and log timing information.
        
        Args:
            request: HTTP request
            call_next: Next middleware/endpoint handler
            
        Returns:
            Response with timing headers added
        """
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        # Log incoming request
        logger.info(
            f"Request started",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "query": dict(request.query_params) if request.query_params else None,
                "user_agent": request.headers.get("user-agent"),
                "client_ip": request.client.host if request.client else None,
            }
        )
        
        # Measure processing time
        start_time = time.time()
        
        try:
            response = await call_next(request)
        except Exception as exc:
            # Log exception
            duration = time.time() - start_time
            logger.error(
                f"Request failed with exception",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": int(duration * 1000),
                    "error": str(exc),
                },
                exc_info=True
            )
            raise
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Log response
        logger.info(
            f"Request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": int(duration * 1000),
            }
        )
        
        # Add custom headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(duration)
        
        return response


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware for adding request ID to all requests."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Add request ID from headers or generate new one.
        
        Args:
            request: HTTP request
            call_next: Next middleware/endpoint handler
            
        Returns:
            Response with request ID header
        """
        # Get request ID from header or generate new
        request_id = request.headers.get(
            "X-Request-ID",
            str(uuid.uuid4())
        )
        
        request.state.request_id = request_id
        
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        
        return response
