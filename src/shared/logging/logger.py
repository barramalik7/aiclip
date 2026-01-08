"""
AI Viral Clipper - Centralized Logging
Loguru-based logging with automatic file rotation.
"""
import sys
from loguru import logger

from shared.config import settings


def setup_logging() -> None:
    """Configure Loguru for the application."""
    # Ensure logs directory exists
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Remove default handler
    logger.remove()
    
    # Console output (colorized)
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    logger.add(
        sys.stderr,
        format=log_format,
        level="DEBUG" if settings.debug else "INFO",
        colorize=True
    )
    
    # File output (with rotation) - use absolute path
    log_file = settings.logs_dir / "app_{time:YYYY-MM-DD}.log"
    logger.add(
        str(log_file),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip"
    )
    
    logger.info(f"Logging initialized for {settings.app_name}")


# Export the configured logger
__all__ = ["logger", "setup_logging"]
