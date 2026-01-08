"""
AI Viral Clipper - Video Repository
Data access layer for Video and ViralClip entities.
"""
from typing import List, Optional
from datetime import datetime

from sqlmodel import Session, select

from domain.models import Video, ViralClip
from shared import logger


class VideoRepository:
    """Repository for Video CRUD operations."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, video: Video) -> Video:
        """Create a new video record."""
        self.session.add(video)
        self.session.commit()
        self.session.refresh(video)
        logger.debug(f"Created video: {video.id}")
        return video
    
    def get_by_id(self, video_id: str) -> Optional[Video]:
        """Get video by ID."""
        return self.session.get(Video, video_id)
    
    def get_by_url(self, url: str) -> Optional[Video]:
        """Get video by URL (for duplicate detection)."""
        statement = select(Video).where(Video.url == url)
        return self.session.exec(statement).first()
    
    def get_all(self, limit: int = 50, offset: int = 0) -> List[Video]:
        """Get all videos with pagination."""
        statement = select(Video).order_by(Video.created_at.desc()).offset(offset).limit(limit)
        return list(self.session.exec(statement).all())
    
    def get_recent(self, limit: int = 10) -> List[Video]:
        """Get most recent videos."""
        statement = select(Video).order_by(Video.created_at.desc()).limit(limit)
        return list(self.session.exec(statement).all())
    
    def update(self, video: Video) -> Video:
        """Update an existing video."""
        self.session.add(video)
        self.session.commit()
        self.session.refresh(video)
        return video
    
    def delete(self, video_id: str) -> bool:
        """Delete a video by ID."""
        video = self.get_by_id(video_id)
        if video:
            self.session.delete(video)
            self.session.commit()
            logger.debug(f"Deleted video: {video_id}")
            return True
        return False
    
    def exists(self, video_id: str) -> bool:
        """Check if video exists."""
        return self.get_by_id(video_id) is not None
    
    def count(self) -> int:
        """Get total video count."""
        statement = select(Video)
        return len(list(self.session.exec(statement).all()))


class ClipRepository:
    """Repository for ViralClip CRUD operations."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def create(self, clip: ViralClip) -> ViralClip:
        """Create a new clip record."""
        self.session.add(clip)
        self.session.commit()
        self.session.refresh(clip)
        logger.debug(f"Created clip: {clip.id} for video {clip.video_id}")
        return clip
    
    def create_many(self, clips: List[ViralClip]) -> List[ViralClip]:
        """Create multiple clips at once."""
        for clip in clips:
            self.session.add(clip)
        self.session.commit()
        for clip in clips:
            self.session.refresh(clip)
        return clips
    
    def get_by_id(self, clip_id: int) -> Optional[ViralClip]:
        """Get clip by ID."""
        return self.session.get(ViralClip, clip_id)
    
    def get_by_video(self, video_id: str) -> List[ViralClip]:
        """Get all clips for a video."""
        statement = select(ViralClip).where(
            ViralClip.video_id == video_id
        ).order_by(ViralClip.viral_score.desc())
        return list(self.session.exec(statement).all())
    
    def get_top_clips(self, limit: int = 20, min_score: int = 70) -> List[ViralClip]:
        """Get top viral clips across all videos."""
        statement = select(ViralClip).where(
            ViralClip.viral_score >= min_score
        ).order_by(ViralClip.viral_score.desc()).limit(limit)
        return list(self.session.exec(statement).all())
    
    def get_recent(self, limit: int = 10) -> List[ViralClip]:
        """Get most recently created clips."""
        statement = select(ViralClip).order_by(ViralClip.created_at.desc()).limit(limit)
        return list(self.session.exec(statement).all())
    
    def update(self, clip: ViralClip) -> ViralClip:
        """Update an existing clip."""
        self.session.add(clip)
        self.session.commit()
        self.session.refresh(clip)
        return clip
    
    def update_timestamps(
        self,
        clip_id: int,
        start_time: float,
        end_time: float
    ) -> Optional[ViralClip]:
        """Update clip timestamps (for editor)."""
        clip = self.get_by_id(clip_id)
        if clip:
            clip.start_time = start_time
            clip.end_time = end_time
            return self.update(clip)
        return None
    
    def delete(self, clip_id: int) -> bool:
        """Delete a clip by ID."""
        clip = self.get_by_id(clip_id)
        if clip:
            self.session.delete(clip)
            self.session.commit()
            logger.debug(f"Deleted clip: {clip_id}")
            return True
        return False
    
    def delete_by_video(self, video_id: str) -> int:
        """Delete all clips for a video. Returns count deleted."""
        clips = self.get_by_video(video_id)
        count = len(clips)
        for clip in clips:
            self.session.delete(clip)
        self.session.commit()
        return count
    
    def count(self) -> int:
        """Get total clip count."""
        statement = select(ViralClip)
        return len(list(self.session.exec(statement).all()))
    
    def count_by_video(self, video_id: str) -> int:
        """Get clip count for a specific video."""
        return len(self.get_by_video(video_id))
