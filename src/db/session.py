"""
AI Viral Clipper - Unit of Work Pattern
Unified session management for database operations (FP-003 fix).

This consolidates session creation and repository instantiation into a single
context manager, eliminating the need to create sessions per-method.
"""
from contextlib import contextmanager
from typing import Generator

from db.database import database
from db.repository import VideoRepository, ClipRepository


class UnitOfWork:
    """
    Unit of Work pattern for coordinated database operations.
    
    Provides a single session context with pre-instantiated repositories,
    eliminating the repetitive pattern of:
        with database.session() as session:
            repo = SomeRepository(session)
            ...
    
    Usage:
        with UnitOfWork() as uow:
            video = uow.videos.get_by_id("abc123")
            clips = uow.clips.get_by_video("abc123")
            uow.commit()
    """
    
    def __init__(self):
        self._session = None
        self.videos: VideoRepository = None
        self.clips: ClipRepository = None
    
    def __enter__(self) -> "UnitOfWork":
        """Start the unit of work context."""
        from sqlmodel import Session
        self._session = Session(database.engine)
        self.videos = VideoRepository(self._session)
        self.clips = ClipRepository(self._session)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Close the session on context exit.
        
        Note: Does NOT auto-commit. Call commit() explicitly for writes.
        This prevents accidental commits on read-only operations.
        """
        if self._session:
            self._session.close()
            self._session = None
    
    def commit(self):
        """Commit all pending changes."""
        if self._session:
            self._session.commit()
    
    def rollback(self):
        """Rollback all pending changes."""
        if self._session:
            self._session.rollback()
    
    def refresh(self, entity):
        """Refresh an entity from the database."""
        if self._session:
            self._session.refresh(entity)


@contextmanager
def unit_of_work() -> Generator[UnitOfWork, None, None]:
    """
    Context manager factory for Unit of Work.
    
    Alternative to using `with UnitOfWork() as uow:` directly.
    Useful for dependency injection scenarios.
    
    Usage:
        with unit_of_work() as uow:
            video = uow.videos.get_by_id("abc123")
    """
    uow = UnitOfWork()
    try:
        yield uow.__enter__()
    finally:
        uow.__exit__(None, None, None)
