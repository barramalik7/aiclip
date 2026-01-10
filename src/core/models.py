"""
AI Viral Clipper - Domain Models
Pure Pydantic/SQLModel entities with no external dependencies.
"""
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field
from sqlmodel import SQLModel, Field as SQLField


# === Enums ===

class ProcessingStatus(str, Enum):
    """Pipeline processing states."""
    PENDING = "pending"
    INGESTING = "ingesting"
    EXTRACTING = "extracting"
    ANALYZING = "analyzing"
    CUTTING = "cutting"
    CROPPING = "cropping"
    SUBTITLING = "subtitling"
    STYLIZING = "stylizing"
    EXPORTING = "exporting"
    COMPLETE = "complete"
    FAILED = "failed"


# === Database Models (SQLModel) ===

class Video(SQLModel, table=True):
    """Source video entity."""
    __table_args__ = {"extend_existing": True}
    
    id: str = SQLField(primary_key=True)
    url: str
    title: str
    channel: Optional[str] = None
    duration: int  # seconds
    local_path: Optional[str] = None
    thumbnail_url: Optional[str] = None
    created_at: datetime = SQLField(default_factory=datetime.now)


class ViralClip(SQLModel, table=True):
    """Generated viral clip entity."""
    __table_args__ = {"extend_existing": True}
    
    id: int = SQLField(default=None, primary_key=True)
    video_id: str = SQLField(foreign_key="video.id")
    
    # Timestamps
    start_time: float
    end_time: float
    
    # AI Analysis
    viral_score: int = 0  # 0-100
    hook_description: Optional[str] = None
    trigger_reason: Optional[str] = None
    
    # Content
    transcript: Optional[str] = None
    
    # Output
    output_path: Optional[str] = None
    style_template: str = "modern_tiktok"
    
    created_at: datetime = SQLField(default_factory=datetime.now)
    
    @property
    def duration(self) -> float:
        """Clip duration in seconds."""
        return self.end_time - self.start_time


# === Data Transfer Objects (Pydantic) ===

class ClipSuggestion(BaseModel):
    """AI-generated clip suggestion (not persisted)."""
    start_time: float
    end_time: float
    viral_score: int = Field(ge=0, le=100)
    hook_description: str
    trigger_reason: str
    transcript: str


class ProcessingContext(BaseModel):
    """Pipeline execution context."""
    video_id: str
    url: str
    status: ProcessingStatus = ProcessingStatus.PENDING
    current_stage: int = 0
    total_stages: int = 8
    error_message: Optional[str] = None
    duration: int = 0
    
    # Intermediate data
    video_path: Optional[str] = None
    transcript_path: Optional[str] = None
    suggestions: list[ClipSuggestion] = Field(default_factory=list)
    metadata: Optional[Video] = None
    style_name: str = "modern_tiktok"
    
    def progress_percent(self) -> float:
        """Calculate overall progress percentage."""
        return (self.current_stage / self.total_stages) * 100
