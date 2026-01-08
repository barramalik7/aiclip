"""
AI Viral Clipper - Atomic I/O Utilities
Safe file replacement operations for Windows.
"""
import shutil
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from shared.logging import logger


@contextmanager
def atomic_replace(target: Path) -> Generator[Path, None, None]:
    """
    Write to temp file, then atomically replace target.
    
    Usage:
        with atomic_replace(Path("output.mp4")) as temp_path:
            # Write to temp_path
            ffmpeg_process(input, str(temp_path))
        # On exit, temp_path is moved to target
    
    Args:
        target: Final destination path
        
    Yields:
        Path to temporary file to write to
    """
    # Insert .tmp before extension so tools like FFmpeg can still detect format
    # e.g. video.mp4 -> video.tmp.mp4
    temp = target.with_name(f"{target.stem}.tmp{target.suffix}")
    backup = target.with_suffix(target.suffix + '.bak')
    
    try:
        yield temp
        
        # Only proceed if temp was actually created
        if not temp.exists():
            logger.warning(f"Atomic replace: temp file not created for {target}")
            return
        
        # Backup existing file
        if target.exists():
            shutil.move(str(target), str(backup))
        
        # Move temp to target
        shutil.move(str(temp), str(target))
        
        # Clean up backup on success
        if backup.exists():
            backup.unlink()
            
        logger.debug(f"Atomic replace successful: {target}")
        
    except Exception as e:
        logger.error(f"Atomic replace failed for {target}: {e}")
        
        # Restore from backup if it exists
        if backup.exists() and not target.exists():
            shutil.move(str(backup), str(target))
            logger.info(f"Restored backup: {target}")
        
        # Clean up temp file
        if temp.exists():
            temp.unlink()
        
        raise
