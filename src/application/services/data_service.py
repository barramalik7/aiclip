"""
AI Viral Clipper - Data Service
Business-level data operations combining repositories.
"""
from typing import List, Optional
from contextlib import contextmanager

from domain.models import Video, ViralClip, ClipSuggestion
from infrastructure.persistence import database, VideoRepository, ClipRepository
from infrastructure.tube import youtube_adapter, VideoMetadata
from shared import logger


class DataService:
    """
    High-level data service for Video and Clip management.
    Coordinates between repositories and external adapters.
    """
    
    def save_video_from_metadata(
        self,
        metadata: VideoMetadata,
        local_path: Optional[str] = None
    ) -> Video:
        """
        Save a video record from YouTube metadata.
        Returns existing record if URL already exists.
        """
        with database.session() as session:
            repo = VideoRepository(session)
            
            # Check for existing
            existing = repo.get_by_url(metadata.url)
            if existing:
                logger.info(f"Video already exists: {existing.id}")
                if local_path and not existing.local_path:
                    existing.local_path = local_path
                    return repo.update(existing)
                return existing
            
            # Create new video
            video = Video(
                id=metadata.id,
                url=metadata.url,
                title=metadata.title,
                channel=metadata.channel,
                duration=metadata.duration,
                local_path=local_path,
                thumbnail_url=metadata.thumbnail_url
            )
            return repo.create(video)
    
    def save_clips_for_video(
        self,
        video_id: str,
        suggestions: List[ClipSuggestion],
        style_template: str = "modern_tiktok"
    ) -> List[ViralClip]:
        """
        Convert AI suggestions to persisted ViralClip records.
        """
        with database.session() as session:
            repo = ClipRepository(session)
            
            clips = []
            for suggestion in suggestions:
                clip = ViralClip(
                    video_id=video_id,
                    start_time=suggestion.start_time,
                    end_time=suggestion.end_time,
                    viral_score=suggestion.viral_score,
                    hook_description=suggestion.hook_description,
                    trigger_reason=suggestion.trigger_reason,
                    transcript=suggestion.transcript,
                    style_template=style_template
                )
                clips.append(clip)
            
            return repo.create_many(clips)
    
    def get_video_with_clips(
        self,
        video_id: str
    ) -> tuple[Optional[Video], List[ViralClip]]:
        """Get a video and all its clips."""
        with database.session() as session:
            video_repo = VideoRepository(session)
            clip_repo = ClipRepository(session)
            
            video = video_repo.get_by_id(video_id)
            clips = clip_repo.get_by_video(video_id) if video else []
            
            return video, clips
    
    def get_recent_videos(self, limit: int = 10) -> List[Video]:
        """Get recently processed videos."""
        with database.session() as session:
            repo = VideoRepository(session)
            return repo.get_recent(limit)
    
    def get_top_clips(
        self,
        limit: int = 20,
        min_score: int = 70
    ) -> List[ViralClip]:
        """Get top viral clips across all videos."""
        with database.session() as session:
            repo = ClipRepository(session)
            return repo.get_top_clips(limit, min_score)
    
    def update_clip_timestamps(
        self,
        clip_id: int,
        start_time: float,
        end_time: float
    ) -> Optional[ViralClip]:
        """Update clip timing from editor."""
        with database.session() as session:
            repo = ClipRepository(session)
            return repo.update_timestamps(clip_id, start_time, end_time)
    
    def update_clip_output_path(
        self,
        clip_id: int,
        output_path: str
    ) -> Optional[ViralClip]:
        """Set the output path after clip is rendered."""
        with database.session() as session:
            repo = ClipRepository(session)
            clip = repo.get_by_id(clip_id)
            if clip:
                clip.output_path = output_path
                return repo.update(clip)
            return None
    
    def delete_video_and_clips(self, video_id: str) -> bool:
        """Delete a video and all its clips."""
        with database.session() as session:
            clip_repo = ClipRepository(session)
            video_repo = VideoRepository(session)
            
            # Delete clips first (foreign key)
            clip_repo.delete_by_video(video_id)
            
            # Delete video
            return video_repo.delete(video_id)
    
    def get_stats(self) -> dict:
        """Get overall statistics."""
        with database.session() as session:
            video_repo = VideoRepository(session)
            clip_repo = ClipRepository(session)
            
            return {
                "total_videos": video_repo.count(),
                "total_clips": clip_repo.count(),
            }


# Global service instance
data_service = DataService()
