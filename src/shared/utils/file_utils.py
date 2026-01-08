"""
AI Viral Clipper - File Utilities
Utility functions for file and directory management.
"""
import shutil
import time
from pathlib import Path
from typing import Tuple, Optional

from shared.config import settings
from shared.logging import logger


def clean_temp_directory(age_hours: Optional[int] = None) -> Tuple[int, int]:
    """
    Clean files in the temp directory.
    
    Args:
        age_hours: Only delete files older than this many hours. If None, delete all.
        
    Returns:
        Tuple of (files_deleted, bytes_freed)
    """
    return _clean_directory(settings.temp_dir, age_hours=age_hours)


def clean_output_directory(age_hours: Optional[int] = None) -> Tuple[int, int]:
    """
    Clean files in the output directory.
    
    Args:
        age_hours: Only delete files older than this many hours. If None, delete all.
        
    Returns:
        Tuple of (files_deleted, bytes_freed)
    """
    return _clean_directory(settings.output_dir, age_hours=age_hours)


def clean_logs_directory(age_hours: Optional[int] = None) -> Tuple[int, int]:
    """
    Clean log files.
    
    Args:
        age_hours: Only delete files older than this many hours. If None, delete all.
        
    Returns:
        Tuple of (files_deleted, bytes_freed)
    """
    return _clean_directory(settings.logs_dir, age_hours=age_hours)


def clean_all() -> Tuple[int, int]:
    """
    Clean temp, output, and logs directories (all files, no age filter).
    
    Returns:
        Tuple of (total_files_deleted, total_bytes_freed)
    """
    temp_files, temp_bytes = clean_temp_directory()
    output_files, output_bytes = clean_output_directory()
    logs_files, logs_bytes = clean_logs_directory()
    return (temp_files + output_files + logs_files, temp_bytes + output_bytes + logs_bytes)


def run_scheduled_cleanup() -> Tuple[int, int]:
    """
    Run cleanup with predefined retention policies.
    - Temp: 24 hours
    - Logs: 24 hours  
    - Output: 72 hours (3 days)
    
    Returns:
        Tuple of (total_files_deleted, total_bytes_freed)
    """
    temp_files, temp_bytes = clean_temp_directory(age_hours=24)
    logs_files, logs_bytes = clean_logs_directory(age_hours=24)
    output_files, output_bytes = clean_output_directory(age_hours=72)
    
    total_files = temp_files + logs_files + output_files
    total_bytes = temp_bytes + logs_bytes + output_bytes
    
    if total_files > 0:
        logger.info(f"Scheduled cleanup: removed {total_files} old files")
    
    return (total_files, total_bytes)


def _clean_directory(directory: Path, age_hours: Optional[int] = None) -> Tuple[int, int]:
    """
    Remove files in a directory (preserves the directory itself).
    
    Args:
        directory: Path to directory to clean
        age_hours: Only delete files older than this many hours. If None, delete all.
        
    Returns:
        Tuple of (files_deleted, bytes_freed)
    """
    if not directory.exists():
        return (0, 0)
    
    files_deleted = 0
    bytes_freed = 0
    now = time.time()
    age_seconds = age_hours * 3600 if age_hours else None
    
    for item in directory.iterdir():
        try:
            # Check age if specified
            if age_seconds is not None:
                mtime = item.stat().st_mtime
                if (now - mtime) < age_seconds:
                    continue  # Skip files newer than age threshold
            
            if item.is_file():
                size = item.stat().st_size
                item.unlink()
                files_deleted += 1
                bytes_freed += size
            elif item.is_dir():
                size = sum(f.stat().st_size for f in item.rglob('*') if f.is_file())
                shutil.rmtree(item)
                files_deleted += 1
                bytes_freed += size
        except Exception as e:
            logger.debug(f"Could not process {item}: {e}")  # Log but continue
    
    return (files_deleted, bytes_freed)


def get_directory_stats(directory: Path) -> Tuple[int, int]:
    """
    Get file count and total size of a directory.
    
    Args:
        directory: Path to directory
        
    Returns:
        Tuple of (file_count, total_bytes)
    """
    if not directory.exists():
        return (0, 0)
    
    file_count = 0
    total_bytes = 0
    
    for item in directory.rglob('*'):
        if item.is_file():
            file_count += 1
            try:
                total_bytes += item.stat().st_size
            except Exception:
                pass
    
    return (file_count, total_bytes)


def format_bytes(size: int) -> str:
    """Format bytes to human-readable string."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def get_temp_stats() -> Tuple[int, int]:
    """Get temp directory statistics."""
    return get_directory_stats(settings.temp_dir)


def get_output_stats() -> Tuple[int, int]:
    """Get output directory statistics."""
    return get_directory_stats(settings.output_dir)


def get_logs_stats() -> Tuple[int, int]:
    """Get logs directory statistics."""
    return get_directory_stats(settings.logs_dir)
