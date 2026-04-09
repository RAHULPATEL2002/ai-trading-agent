"""
CORS (Cross-Origin Resource Sharing) middleware configuration.

Provides:
- CORS headers configuration
- Origin whitelist management
- Method and header allowlists
"""

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from app.core.config import Settings


def add_cors_middleware(app: FastAPI, settings: Settings) -> None:
    """
    Configure CORS middleware for the FastAPI application.
    
    Args:
        app: FastAPI application instance
        settings: Application settings
        
    Note:
        In development, allows localhost origins.
        In production, uses configured ALLOWED_ORIGINS.
    """
    
    origins = settings.ALLOWED_ORIGINS
    
    # In development, add more permissive origins
    if settings.is_development:
        origins.extend([
            "http://localhost",
            "http://localhost:3000",
            "http://localhost:5173",  # Vite default
            "http://127.0.0.1:3000",
        ])
    
    # Remove duplicates
    origins = list(set(origins))
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=[
            "Content-Type",
            "Authorization",
            "Accept",
            "Origin",
            "User-Agent",
            "DNT",
            "Cache-Control",
            "X-Requested-With",
        ],
        expose_headers=[
            "Content-Length",
            "Content-Type",
            "X-Request-ID",
            "X-Process-Time",
        ],
        max_age=600,  # 10 minutes
    )
