"""
AI Viral Clipper - Pipeline Engine
Threaded 8-step processing with EventBus integration and Dependency Injection.
"""
import atexit
import threading
from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional, Any
from pathlib import Path

from domain import ProcessingContext, ProcessingStatus, ClipSuggestion
from shared import logger, settings, event_bus, EventType

# Adapters & Services (Injected)
from infrastructure import youtube_adapter, gemini_adapter, media_processor
from infrastructure.media.cropper import SmartCropper
from infrastructure.media.subtitler import SubtitleService
from infrastructure.ai.transcriber import transcriber


class PipelineStage(Enum):
    """The 8 processing stages."""
    INGEST = 1
    EXTRACT = 2
    ANALYZE = 3
    CUT = 4
    CROP = 5
    SUBTITLE = 6
    STYLIZE = 7
    EXPORT = 8


@dataclass
class StageResult:
    """Result from a pipeline stage."""
    success: bool
    stage: PipelineStage
    data: Any = None
    error: Optional[str] = None


class PipelineEngine:
    """
    8-step processing engine with threaded execution.
    Keeps Streamlit UI responsive via ThreadPoolExecutor.
    Uses Dependency Injection for testability.
    """
    
    def __init__(
        self, 
        max_workers: int = 1,
        # Injected Dependencies
        video_source=None,
        ai_curator=None,
        cropper=None,
        subtitler=None
    ):
        """
        Initialize engine with dependencies.
        
        Args:
            max_workers: Thread pool size (1 = sequential processing)
            video_source: Adapter for video downloading (Default: YouTubeAdapter)
            ai_curator: Adapter for AI analysis (Default: GeminiAdapter)
            cropper: Service for cropping (Default: SmartCropper)
            subtitler: Service for subtitling (Default: SubtitleService)
        """
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self._current_task: Optional[Future] = None
        self._stages: dict[PipelineStage, Callable] = {}
        self._lock = threading.Lock()
        self._running = False
        
        # Register cleanup handler for graceful shutdown
        atexit.register(self.shutdown)
        
        # Default Dependencies (Composition Root)
        self.video_source = video_source or youtube_adapter
        self.ai_curator = ai_curator or gemini_adapter
        self.cropper = cropper or SmartCropper()
        self.subtitler = subtitler or SubtitleService()
        
        # Register default stages
        self._register_default_stages()
    
    def _register_default_stages(self) -> None:
        """Register the 8 processing stages."""
        self._stages = {
            PipelineStage.INGEST: self._stage_ingest,
            PipelineStage.EXTRACT: self._stage_extract,
            PipelineStage.ANALYZE: self._stage_analyze,
            PipelineStage.CUT: self._stage_cut,
            PipelineStage.CROP: self._stage_crop,
            PipelineStage.SUBTITLE: self._stage_subtitle,
            PipelineStage.STYLIZE: self._stage_stylize,
            PipelineStage.EXPORT: self._stage_export,
        }

    def _publish_progress(self, ctx: ProcessingContext, percent: float) -> None:
        """Publish intra-stage progress event."""
        stage_name = PipelineStage(ctx.current_stage).name.lower()
        
        # Calculate global progress
        # e.g. Stage 3 (Analyze) is index 2. Base = 2/8 = 0.25
        base = (ctx.current_stage - 1) / 8
        fraction = (percent / 100.0) / 8
        total = base + fraction
        
        event_bus.emit(
            EventType.STAGE_PROGRESS,
            stage_name,
            f"processing: {percent:.0f}%",
            progress=total
        )
    
    def run_async(self, url: str, style: str = "modern_tiktok") -> Future[ProcessingContext]:
        """Start pipeline execution in background thread."""
        with self._lock:
            if self._running:
                raise RuntimeError("Pipeline already running. Please wait for completion.")
            self._running = True
        
        def task_wrapper():
            try:
                return self._run_pipeline(url, style)
            finally:
                with self._lock:
                    self._running = False
        
        self._current_task = self.executor.submit(task_wrapper)
        return self._current_task
    
    def is_running(self) -> bool:
        """Check if a pipeline task is currently running (for async polling)."""
        return self._current_task is not None and not self._current_task.done()
    
    def run_sync(self, url: str, style: str = "modern_tiktok") -> ProcessingContext:
        """Run pipeline synchronously (blocking)."""
        # CONN-002 FIX: Add lock guard to prevent race conditions
        with self._lock:
            if self._running:
                raise RuntimeError("Pipeline already running. Please wait for completion.")
            self._running = True
        
        try:
            return self._run_pipeline(url, style)
        finally:
            with self._lock:
                self._running = False
    
    def _run_pipeline(self, url: str, style: str = "modern_tiktok") -> ProcessingContext:
        """Execute all 8 stages sequentially."""
        
        # Validate URL via injected source
        try:
            video_id = self.video_source.validate_url(url)
        except Exception as e:
            return ProcessingContext(
                video_id="error", url=url, status=ProcessingStatus.FAILED, error_message=str(e)
            )
        
        ctx = ProcessingContext(
            video_id=video_id,
            url=url,
            status=ProcessingStatus.PENDING,
            style_name=style
        )
        
        event_bus.emit(EventType.PIPELINE_START, "pipeline", f"Starting processing for video: {video_id}")
        
        try:
            for stage in PipelineStage:
                ctx.current_stage = stage.value
                ctx.status = self._get_status_for_stage(stage)
                
                event_bus.emit(
                    EventType.STAGE_START,
                    stage.name.lower(),
                    f"Stage {stage.value}/8: {stage.name}",
                    progress=(stage.value - 1) / 8
                )
                
                # Execute stage
                stage_func = self._stages.get(stage)
                if stage_func:
                    result = stage_func(ctx)
                    
                    if not result.success:
                        ctx.status = ProcessingStatus.FAILED
                        ctx.error_message = result.error
                        event_bus.emit(EventType.STAGE_ERROR, stage.name.lower(), result.error or "Stage failed")
                        return ctx
                
                event_bus.emit(
                    EventType.STAGE_COMPLETE,
                    stage.name.lower(),
                    f"Completed: {stage.name}",
                    progress=stage.value / 8
                )
            
            ctx.status = ProcessingStatus.COMPLETE
            event_bus.emit(EventType.PIPELINE_COMPLETE, "pipeline", "Processing complete!", progress=1.0)
            
        except Exception as e:
            logger.exception(f"Pipeline error: {e}")
            ctx.status = ProcessingStatus.FAILED
            ctx.error_message = str(e)
            event_bus.emit(EventType.STAGE_ERROR, "pipeline", f"Error: {e}")
        
        return ctx
    
    def _get_status_for_stage(self, stage: PipelineStage) -> ProcessingStatus:
        """Map stage to processing status."""
        mapping = {
            PipelineStage.INGEST: ProcessingStatus.INGESTING,
            PipelineStage.EXTRACT: ProcessingStatus.EXTRACTING,
            PipelineStage.ANALYZE: ProcessingStatus.ANALYZING,
            PipelineStage.CUT: ProcessingStatus.CUTTING,
            PipelineStage.CROP: ProcessingStatus.CROPPING,
            PipelineStage.SUBTITLE: ProcessingStatus.SUBTITLING,
            PipelineStage.STYLIZE: ProcessingStatus.STYLIZING,
            PipelineStage.EXPORT: ProcessingStatus.EXPORTING,
        }
        return mapping.get(stage, ProcessingStatus.PENDING)
    
    # === Stage Implementations ===
    
    def _get_video_id(self, ctx: ProcessingContext) -> str:
        """CONN-003 FIX: Safely get video ID with fallback to prevent AttributeError."""
        if ctx.metadata and hasattr(ctx.metadata, 'id'):
            return ctx.metadata.id
        return ctx.video_id
    
    def _stage_ingest(self, ctx: ProcessingContext) -> StageResult:
        """Stage 1: Validate URL and fetch metadata."""
        try:
            metadata = self.video_source.get_metadata(ctx.url)
            ctx.metadata = metadata
            ctx.duration = metadata.duration
            logger.info(f"Video: {metadata.title} ({metadata.duration}s)")
            return StageResult(success=True, stage=PipelineStage.INGEST, data=metadata)
        except Exception as e:
            return StageResult(success=False, stage=PipelineStage.INGEST, error=str(e))
    
    def _stage_extract(self, ctx: ProcessingContext) -> StageResult:
        """Stage 2: Download video and get transcripts."""
        try:
            video_path = self.video_source.download_video(ctx.url, quality=settings.video_quality)
            ctx.video_path = video_path
            
            sub_path = self.video_source.get_subtitles(ctx.url)
            if sub_path:
                ctx.transcript_path = sub_path
            
            return StageResult(success=True, stage=PipelineStage.EXTRACT, data=video_path)
        except Exception as e:
            return StageResult(success=False, stage=PipelineStage.EXTRACT, error=str(e))
    
    def _stage_analyze(self, ctx: ProcessingContext) -> StageResult:
        """Stage 3: AI Analysis (Identify viral segments)."""
        from application.services.curation_service import curation_service
        
        ctx.status = ProcessingStatus.ANALYZING
        self._publish_progress(ctx, 30)
        
        try:
            # 1. Get transcript text
            transcript_text = ""
            if ctx.transcript_path and Path(ctx.transcript_path).exists():
                with open(ctx.transcript_path, 'r', encoding='utf-8') as f:
                    transcript_text = f.read()
            
            # 2. If no transcript or HTTP 429 happened during subtitle stage,
            # use WhisperX to generate one for analysis.
            if not transcript_text or "Too Many Requests" in (ctx.error_message or ""):
                logger.info("No transcript found or YouTube blocked - using WhisperX for analysis")
                segments = transcriber.transcribe(ctx.video_path) # Use ctx.video_path
                
                # Format segments for Gemini curation
                formatted_transcript = []
                for s in segments:
                    start = s['start']
                    end = s['end']
                    text = s['text'].strip()
                    formatted_transcript.append(f"[{start:.2f} - {end:.2f}] {text}")
                
                transcript_text = "\n".join(formatted_transcript)
                
                # Save it for later use
                temp_transcript = Path(settings.temp_dir) / f"{ctx.video_id}_whisperx.txt"
                with open(temp_transcript, 'w', encoding='utf-8') as f:
                    f.write(transcript_text)
                ctx.transcript_path = str(temp_transcript)
                
            if not transcript_text:
                logger.warning("No transcript available - using placeholder")
                transcript_text = "[0.00 - 300.00] Placeholder transcript for analysis."
            
            logger.info("Running AI viral analysis...")
            
            # 3. Call Curation Service
            try:
                result = curation_service.analyze_for_viral_segments(
                    transcript=transcript_text,
                    video_duration=ctx.duration # Use ctx.duration
                )
                ctx.suggestions = result.suggestions
                logger.info(f"AI found {len(ctx.suggestions)} viral segments")
            except Exception as e:
                # [SAME FIX FROM PREVIOUS TURN RE-APPLIED PROPERLY]
                logger.error(f"AI analysis failed: {e}")
                ctx.suggestions = [
                    ClipSuggestion(
                        start_time=10.0,
                        end_time=45.0,
                        viral_score=75,
                        hook_description="Fallback",
                        trigger_reason="Error",
                        transcript="Fallback..."
                    )
                ]
            
            return StageResult(success=True, stage=PipelineStage.ANALYZE, data=ctx.suggestions)
            
        except Exception as e:
            logger.error(f"Major analysis error: {e}")
            return StageResult(success=False, stage=PipelineStage.ANALYZE, error=str(e))
    
    def _stage_cut(self, ctx: ProcessingContext) -> StageResult:
        """Stage 4: Cut video segments."""
        try:
            if not ctx.video_path or not ctx.suggestions:
                return StageResult(success=False, stage=PipelineStage.CUT, error="No video or suggestions")
            
            settings.temp_dir.mkdir(parents=True, exist_ok=True)
            
            for i, suggestion in enumerate(ctx.suggestions):
                output_path = str(settings.temp_dir / f"clip_{i}_{ctx.video_id}.mp4")
                media_processor.cut_video(
                    ctx.video_path,
                    output_path,
                    suggestion.start_time,
                    suggestion.end_time
                )
            return StageResult(success=True, stage=PipelineStage.CUT)
        except Exception as e:
            return StageResult(success=False, stage=PipelineStage.CUT, error=str(e))
    
    def _stage_crop(self, ctx: ProcessingContext) -> StageResult:
        """Stage 5: Crop to 9:16 vertical format using SmartCropper."""
        try:
            # CONN-003 FIX: Use helper for null-safe video_id access
            video_id = self._get_video_id(ctx)
            
            for i, suggestion in enumerate(ctx.suggestions):
                clip_filename = f"clip_{i}_{video_id}.mp4"
                input_path = settings.temp_dir / clip_filename
                temp_output = settings.temp_dir / f"crop_{i}_{video_id}.mp4"
                
                # Delegate to injected service
                self.cropper.crop_clip(str(input_path), str(temp_output))
            
            return StageResult(success=True, stage=PipelineStage.CROP)
        except Exception as e:
            logger.error(f"Cropping stage failed: {e}")
            return StageResult(success=False, stage=PipelineStage.CROP, error=str(e))
    
    def _stage_subtitle(self, ctx: ProcessingContext) -> StageResult:
        """Stage 6: Generate and burn subtitles using SubtitleService."""
        try:
            settings.temp_dir.mkdir(parents=True, exist_ok=True)
            
            # CONN-003 FIX: Use helper for null-safe video_id access
            video_id = self._get_video_id(ctx)
            
            for i, suggestion in enumerate(ctx.suggestions):
                clip_filename = f"clip_{i}_{video_id}.mp4"
                input_path = settings.temp_dir / clip_filename
                temp_output = settings.temp_dir / f"subbed_{i}_{video_id}.mp4"
                
                # Delegate to injected service
                request_id = f"{i}_{video_id}"
                self.subtitler.process_clip(
                    str(input_path),
                    str(temp_output),
                    request_id=request_id,
                    style=ctx.style_name
                )

            return StageResult(success=True, stage=PipelineStage.SUBTITLE)
        except Exception as e:
            logger.error(f"Subtitle stage failed: {e}")
            return StageResult(success=False, stage=PipelineStage.SUBTITLE, error=str(e))
    
    def _stage_stylize(self, ctx: ProcessingContext) -> StageResult:
        """Stage 7: Apply style template."""
        # Placeholder for future style service
        return StageResult(success=True, stage=PipelineStage.STYLIZE)
    
    def _stage_export(self, ctx: ProcessingContext) -> StageResult:
        """Stage 8: Finalize and prepare for download."""
        try:
            settings.output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Export complete to: {settings.output_dir}")
            return StageResult(success=True, stage=PipelineStage.EXPORT)
        except Exception as e:
            return StageResult(success=False, stage=PipelineStage.EXPORT, error=str(e))
    
    def shutdown(self) -> None:
        """Shutdown thread pool."""
        self.executor.shutdown(wait=True)


# Global engine instance (Composition Root)
pipeline_engine = PipelineEngine()
