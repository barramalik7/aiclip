"""
AI Viral Clipper - Video Orchestration Service
Handles high-level coordination between UI, Data, and Pipeline layers.
"""
from typing import Optional, Dict, Any, List
from pathlib import Path

from core.models import ProcessingContext, ProcessingStatus, ViralClip
from core.engine import pipeline_engine
from services.data_service import data_service
from adapters import youtube_adapter, gemini_adapter
from shared import logger, settings, handle_errors
from core.exceptions import ClipperError

class VideoService:
    """
    Orchestrator for video processing workflows.
    Decouples the UI from low-level infrastructure.
    """
    
    @handle_errors(reraise=True)
    def process_video_pipeline(self, url: str, style: str = "modern_tiktok") -> Dict[str, Any]:
        """
        Run the full video processing pipeline.
        
        Args:
            url: YouTube video URL
            style: Caption style template name
            
        Returns:
            Dictionary containing results (video_info, clips, etc.)
            
        Raises:
            ClipperError: On any processing failure.
        """
        logger.info(f"Starting video processing for URL: {url}")
        
        # 1. Metadata & Validation (Fast fail)
        metadata = youtube_adapter.get_metadata(url)
        
        results = {
            "video_info": {
                "id": metadata.id,
                "title": metadata.title,
                "channel": metadata.channel,
                "duration": metadata.duration,
                "url": url,
                "path": None
            },
            "clips": [],
            "clip_paths": []
        }
        
        # 2. Pipeline Execution
        ctx = pipeline_engine.run_sync(url, style=style)
        
        if ctx.status == ProcessingStatus.FAILED:
            raise ClipperError(ctx.error_message or "Pipeline execution failed")
        
        # Populate path
        if ctx.video_path:
            results["video_info"]["path"] = str(ctx.video_path)
        
        # 3. Post-Processing & Result Formatting
        clips = []
        clip_paths = []
        
        for i, suggestion in enumerate(ctx.suggestions):
            clip_filename = f"clip_{i}_{metadata.id}.mp4"
            clip_file = settings.temp_dir / clip_filename
            
            output_path_str = str(clip_file) if clip_file.exists() else None
            if output_path_str:
                clip_paths.append(output_path_str)
            
            clip = ViralClip(
                id=i + 1,
                video_id=metadata.id,
                start_time=suggestion.start_time,
                end_time=suggestion.end_time,
                viral_score=suggestion.viral_score,
                hook_description=suggestion.hook_description,
                trigger_reason=suggestion.trigger_reason,
                transcript=suggestion.transcript,
                output_path=output_path_str,
                style_template=style
            )
            clips.append(clip)
        
        results["clips"] = clips
        results["clip_paths"] = clip_paths
        
        # 4. Persistence
        data_service.save_video_from_metadata(metadata, ctx.video_path)
        if clips:
            data_service.save_clips_for_video(metadata.id, ctx.suggestions)
            
        return results

    def get_ai_status(self) -> bool:
        """Check if AI service is configured."""
        return gemini_adapter.is_configured()

    @handle_errors(reraise=True)
    def export_clip(self, clip_path: str, clip_id: int) -> str:
        """
        Export a clip file to the output directory.
        
        Args:
            clip_path: Path to the source clip
            clip_id: ID of the clip (for naming)
            
        Returns:
            Path to exported file
        """
        import shutil
        from datetime import datetime
        
        src_path = Path(clip_path)
        if not src_path.exists():
            raise ClipperError(f"Source clip file not found: {clip_path}")
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"viral_clip_{timestamp}_{clip_id}.mp4"
        dest_path = settings.output_dir / filename
        
        settings.output_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_path, dest_path)
        
        return str(dest_path)

# Singleton instance
video_service = VideoService()
