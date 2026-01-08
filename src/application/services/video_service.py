"""
AI Viral Clipper - Video Orchestration Service
Handles high-level coordination between UI, Data, and Pipeline layers.
"""
from typing import Optional, Dict, Any, List
from pathlib import Path

from domain import ProcessingContext, ProcessingStatus, ViralClip
from application.pipeline.engine import pipeline_engine
from .data_service import data_service
from infrastructure import youtube_adapter, gemini_adapter
from shared import logger, settings

class VideoService:
    """
    Orchestrator for video processing workflows.
    Decouples the UI from low-level infrastructure.
    """
    
    def process_video_pipeline(self, url: str, style: str = "modern_tiktok") -> Dict[str, Any]:
        """
        Run the full video processing pipeline.
        
        Args:
            url: YouTube video URL
            style: Caption style template name
            
        Returns:
            Dictionary containing results (video_info, clips, etc.)
        """
        logger.info(f"Starting video processing for URL: {url}")
        
        results = {
            "video_info": None,
            "clips": [],
            "clip_paths": [],
            "error": None
        }
        
        try:
            # 1. Metadata & Validation (Fast fail)
            metadata = youtube_adapter.get_metadata(url)
            
            results["video_info"] = {
                "id": metadata.id,
                "title": metadata.title,
                "channel": metadata.channel,
                "duration": metadata.duration,
                "url": url,
                "path": None  # Will be populated after download
            }
            
            # 2. Pipeline Execution
            # This handles download, analysis, cutting, cropping, stying
            ctx = pipeline_engine.run_sync(url, style=style)
            
            # TYPE-002 FIX: Use enum comparison instead of string
            if ctx.status == ProcessingStatus.FAILED:
                raise Exception(ctx.error_message or "Pipeline execution failed")
            
            # Populate path
            if ctx.video_path:
                results["video_info"]["path"] = str(ctx.video_path)
            
            # 3. Post-Processing & Result Formatting
            # Convert suggestions/files into UI-friendly format
            clips = []
            clip_paths = []
            
            for i, suggestion in enumerate(ctx.suggestions):
                # Check for cropped file first, then fallback to cut file
                # The pipeline tries to replace the original cut with the crop
                clip_filename = f"clip_{i}_{metadata.id}.mp4"
                clip_file = settings.temp_dir / clip_filename
                
                output_path_str = str(clip_file) if clip_file.exists() else None
                if output_path_str:
                    clip_paths.append(output_path_str)
                
                # Create typed Domain Entity
                clip = ViralClip(
                    id=i + 1,  # Transient ID for UI
                    video_id=metadata.id,
                    start_time=suggestion.start_time,
                    end_time=suggestion.end_time,
                    viral_score=suggestion.viral_score,
                    hook_description=suggestion.hook_description,
                    trigger_reason=suggestion.trigger_reason,
                    transcript=suggestion.transcript,
                    output_path=output_path_str,
                    style_template=style
                    # Note: 'title' is derived in UI or added to model later
                )
                clips.append(clip)
            
            results["clips"] = clips
            results["clip_paths"] = clip_paths
            
            # 4. Persistence
            # Save final results to DB
            data_service.save_video_from_metadata(metadata, ctx.video_path)
            if clips:
                data_service.save_clips_for_video(metadata.id, ctx.suggestions)
                
            return results
            
        except Exception as e:
            # SEC-001 FIX: Sanitize exception messages to prevent internal path exposure
            logger.exception("Video processing service failed")
            error_msg = str(e)
            # Remove any filesystem paths from error message
            if ":\\" in error_msg or ":/" in error_msg:
                error_msg = "An internal processing error occurred. Please try again."
            results["error"] = error_msg
            return results

    def get_ai_status(self) -> bool:
        """Check if AI service is configured."""
        return gemini_adapter.is_configured()

# Singleton instance
video_service = VideoService()
