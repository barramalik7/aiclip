"""
AI Viral Clipper - Shared Error Utilities
CONN-006 FIX: Centralized error sanitization for user-facing messages.
"""
from typing import Optional
import re


def sanitize_error_message(error: Exception, fallback: Optional[str] = None) -> str:
    """
    Sanitize exception message for user display.
    Removes filesystem paths, stack traces, and internal details.
    
    Args:
        error: The exception to sanitize
        fallback: Custom fallback message (default: generic error)
        
    Returns:
        User-safe error message
    """
    msg = str(error)
    default_fallback = fallback or "An internal processing error occurred. Please try again."
    
    # Remove Windows paths (C:\..., D:\...)
    if re.search(r'[A-Za-z]:\\', msg):
        return default_fallback
    
    # Remove Unix paths (/home/..., /usr/...)
    if re.search(r'(?:^|[^:])/', msg) and ('/' in msg and len(msg.split('/')) > 2):
        return default_fallback
    
    # Remove stack traces
    if "Traceback" in msg or "File \"" in msg or "line " in msg:
        return default_fallback
    
    # If message is too long, truncate for user display
    if len(msg) > 200:
        return msg[:150] + "..."
    
    return msg


def safe_video_path(path: Optional[str]) -> Optional[str]:
    """
    CONN-007 FIX: Validate video path exists before returning.
    
    Args:
        path: Path string to validate
        
    Returns:
        Path if file exists, None otherwise
    """
    if path:
        from pathlib import Path
        p = Path(path)
        if p.exists() and p.is_file():
            return str(p)
    return None
