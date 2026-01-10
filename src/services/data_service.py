"""
AI Viral Clipper - Data Service
Business-level data operations combining repositories.
"""
from typing import List, Optional

from core.models import Video, ViralClip, ClipSuggestion
from core.interfaces import VideoSourceMetadata
from db.session import unit_of_work
from shared import logger


class DataService:
    """
    High-level data service for Video and Clip management.
    Coordinates between repositories and external adapters.
    """
    
    def save_video_from_metadata(
        self,
        metadata: VideoSourceMetadata,
        local_path: Optional[str] = None
    ) -> Video:
        """
        Save a video record from YouTube metadata.
        Returns existing record if URL already exists.
        """
        with unit_of_work() as uow:
            # Check for existing
            existing = uow.videos.get_by_url(metadata.url)
            if existing:
                logger.info(f"Video already exists: {existing.id}")
                if local_path and not existing.local_path:
                    existing.local_path = local_path
                    uow.videos.update(existing)
                    uow.commit()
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
            created = uow.videos.create(video)
            uow.commit()
            return created
    
    def save_clips_for_video(
        self,
        video_id: str,
        suggestions: List[ClipSuggestion],
        style_template: str = "modern_tiktok"
    ) -> List[ViralClip]:
        """
        Convert AI suggestions to persisted ViralClip records.
        """
        with unit_of_work() as uow:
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
            
            result = uow.clips.create_many(clips)
            uow.commit()
            return result
    
    def get_video_with_clips(
        self,
        video_id: str
    ) -> tuple[Optional[Video], List[ViralClip]]:
        """Get a video and all its clips."""
        with unit_of_work() as uow:
            video = uow.videos.get_by_id(video_id)
            clips = uow.clips.get_by_video(video_id) if video else []
            return video, clips
    
    def get_recent_videos(self, limit: int = 10) -> List[Video]:
        """Get recently processed videos."""
        with unit_of_work() as uow:
            return uow.videos.get_recent(limit)
    
    def get_top_clips(
        self,
        limit: int = 20,
        min_score: int = 70
    ) -> List[ViralClip]:
        """Get top viral clips across all videos."""
        with unit_of_work() as uow:
            return uow.clips.get_top_clips(limit, min_score)
    
    def update_clip_timestamps(
        self,
        clip_id: int,
        start_time: float,
        end_time: float
    ) -> Optional[ViralClip]:
        """Update clip timing from editor."""
        with unit_of_work() as uow:
            updated = uow.clips.update_timestamps(clip_id, start_time, end_time)
            uow.commit()
            return updated
    
    def update_clip_output_path(
        self,
        clip_id: int,
        output_path: str
    ) -> Optional[ViralClip]:
        """Set the output path after clip is rendered."""
        with unit_of_work() as uow:
            clip = uow.clips.get_by_id(clip_id)
            if clip:
                clip.output_path = output_path
                uow.clips.update(clip)
                uow.commit()
                return clip
            return None
    
    def delete_video_and_clips(self, video_id: str) -> bool:
        """Delete a video and all its clips."""
        with unit_of_work() as uow:
            # Delete clips first (foreign key)
            uow.clips.delete_by_video(video_id)
            
            # Delete video
            result = uow.videos.delete(video_id)
            uow.commit()
            return result
    
    def get_stats(self) -> dict:
        """Get overall statistics."""
        with unit_of_work() as uow:
            return {
                "total_videos": uow.videos.count(),
                "total_clips": uow.clips.count(),
            }


# Global service instance
data_service = DataService()
