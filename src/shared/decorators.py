"""
Shared decorators for error handling and logging.
"""
import functools
import logging
from typing import Type, Callable, Optional, Dict, Any, Union

from core.exceptions import ClipperError

logger = logging.getLogger(__name__)

def handle_errors(
    error_map: Optional[Dict[Type[Exception], Type[ClipperError]]] = None,
    default_message: str = "An unexpected error occurred",
    reraise: bool = True
):
    """
    Decorator to intercept exceptions, log them, and optionally map them to domain errors.
    
    Args:
        error_map: Dictionary mapping source Exception types to target Domain Error types.
        default_message: Message to log if unmapped error occurs.
        reraise: Whether to re-raise unmapped exceptions (True) or wrap them (False - Not implemented fully yet).
                 Currently always reraises mapped errors.
    """
    def decorator(func: Callable):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except ClipperError as e:
                # Expect domain errors to be raised intentionally, log as warning
                logger.warning(f"{func.__name__} failed: {str(e)}")
                raise e
            except Exception as e:
                # Unexpected error
                logger.exception(f"{func.__name__} unexpected error: {str(e)}")
                
                # Check for mapping
                if error_map:
                    for exc_type, domain_exc in error_map.items():
                        if isinstance(e, exc_type):
                            # Raise domain error with original cause
                            raise domain_exc(str(e)) from e
                
                # If no mapping matched or no map provided
                if reraise:
                    raise e
                # Fallback return None or behavior? For now re-raise is safe default.
                raise e
        return wrapper
    return decorator
