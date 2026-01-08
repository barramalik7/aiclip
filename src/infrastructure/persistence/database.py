"""
AI Viral Clipper - Database Setup
SQLModel-based SQLite persistence with connection management.
"""
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.engine import Engine

from shared import logger, settings


class Database:
    """SQLite database connection manager."""
    
    def __init__(self, db_path: str | Path | None = None):
        """
        Initialize database.
        
        Args:
            db_path: Path to SQLite file. Defaults to 'src/data/clipper.db'
        """
        if db_path is None:
            # Use absolute path relative to src directory
            _src_dir = Path(__file__).parent.parent.parent
            db_path = _src_dir / "data" / "clipper.db"
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # SQLite connection string
        self.url = f"sqlite:///{self.db_path}"
        
        # Create engine with SQLite optimizations
        self._engine: Engine = create_engine(
            self.url,
            echo=settings.debug,
            connect_args={"check_same_thread": False}  # Required for Streamlit
        )
        
        logger.info(f"Database initialized: {self.db_path}")
    
    def create_tables(self) -> None:
        """Create all database tables from SQLModel metadata."""
        # Import models to register them with SQLModel
        from domain.models import Video, ViralClip  # noqa: F401
        
        SQLModel.metadata.create_all(self._engine)
        logger.info("Database tables created")
    
    def drop_tables(self) -> None:
        """Drop all database tables (use with caution)."""
        SQLModel.metadata.drop_all(self._engine)
        logger.warning("Database tables dropped")
    
    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        """
        Get a database session context manager.
        
        Usage:
            with db.session() as session:
                session.add(video)
                session.commit()
        """
        session = Session(self._engine)
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_session(self) -> Session:
        """Get a new session (caller must close).
        
        .. deprecated::
            Use `with db.session() as session:` instead for proper cleanup.
        """
        import warnings
        warnings.warn(
            "get_session() is deprecated. Use 'with db.session() as session:' instead.",
            DeprecationWarning,
            stacklevel=2
        )
        return Session(self._engine)
    
    @property
    def engine(self) -> Engine:
        """Get the SQLAlchemy engine."""
        return self._engine


# Global database instance
database = Database()


def init_database() -> Database:
    """Initialize database and create tables."""
    database.create_tables()
    return database
