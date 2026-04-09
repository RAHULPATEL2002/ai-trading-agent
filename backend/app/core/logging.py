"""
Structured logging configuration with rotation and formatting.

Provides:
- Console logging with color support
- File logging with rotation
- Structured JSON logging for production
- Request/response logging middleware compatibility
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from datetime import datetime

from app.core.config import Settings


class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support for console output."""
    
    COLORS = {
        "DEBUG": "\033[36m",      # Cyan
        "INFO": "\033[32m",       # Green
        "WARNING": "\033[33m",    # Yellow
        "ERROR": "\033[31m",      # Red
        "CRITICAL": "\033[41m",   # Red background
        "RESET": "\033[0m",       # Reset
    }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors."""
        log_level = record.levelname
        log_color = self.COLORS.get(log_level, self.COLORS["RESET"])
        
        # Format the message
        log_message = super().format(record)
        
        # Add color
        colored_message = f"{log_color}{log_message}{self.COLORS['RESET']}"
        return colored_message


def setup_logging(settings: Settings) -> None:
    """
    Configure application logging with console and file handlers.
    
    Args:
        settings: Application settings containing logging configuration
        
    Features:
        - Console handler with colors
        - File handler with rotation
        - Structured formatting
        - Appropriate levels per environment
    """
    
    # Create logs directory if it doesn't exist
    if settings.LOG_FILE:
        log_dir = Path(settings.LOG_FILE).parent
        log_dir.mkdir(parents=True, exist_ok=True)
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(settings.LOG_LEVEL)
    
    # Remove existing handlers to prevent duplicates
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Define format strings
    if settings.is_production:
        # Production: minimal info
        fmt = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    else:
        # Development: detailed info
        fmt = (
            "%(asctime)s | %(name)s:%(lineno)d | "
            "%(levelname)s | %(funcName)s | %(message)s"
        )
    
    date_fmt = "%Y-%m-%d %H:%M:%S"
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(settings.LOG_LEVEL)
    
    if settings.is_development:
        console_formatter = ColoredFormatter(fmt, datefmt=date_fmt)
    else:
        console_formatter = logging.Formatter(fmt, datefmt=date_fmt)
    
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler with rotation
    if settings.LOG_FILE:
        file_handler = logging.handlers.RotatingFileHandler(
            filename=settings.LOG_FILE,
            maxBytes=settings.LOG_FILE_MAX_BYTES,
            backupCount=settings.LOG_FILE_BACKUP_COUNT,
            encoding="utf-8"
        )
        file_handler.setLevel(settings.LOG_LEVEL)
        file_formatter = logging.Formatter(fmt, datefmt=date_fmt)
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
    
    # Log startup info
    root_logger = logging.getLogger(__name__)
    root_logger.info(
        f"Logging configured | "
        f"Level: {settings.LOG_LEVEL} | "
        f"Environment: {settings.ENVIRONMENT}"
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for a module.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        logging.Logger: Configured logger instance
        
    Example:
        logger = get_logger(__name__)
        logger.info("Something happened")
    """
    return logging.getLogger(name)
