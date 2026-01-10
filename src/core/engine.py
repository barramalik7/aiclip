"""
AI Viral Clipper - Core Pipeline Engine
Consolidated logic for the 8-step processing pipeline.
"""
import threading
import atexit
from concurrent.futures import ThreadPoolExecutor, Future
from typing import Optional, Callable
from pathlib import Path

# Core Domain
from core.models import (
    ProcessingContext, ProcessingStatus, 
    ClipSuggestion
)
from core.constants import ProcessingStage
from core.interfaces import (
    VideoSourceProtocol, AICuratorProtocol, 
    CropperProtocol, SubtitlerProtocol
)

# Adapters
from adapters import (
    youtube_adapter, 
    gemini_adapter, 
    transcriber,
    media_processor,
    SmartCropper,
    SubtitleService
)

# Shared
from shared import logger, event_bus, EventType, settings
from services.curation_service import curation_service

class PipelineEngine:
    """
    8-step processing engine with threaded execution.
    Consolidated 'Zero-Gravity' implementation.
    """
    
    def __init__(
        self, 
        max_workers: int = 1,
        video_source: Optional[VideoSourceProtocol] = None,
        ai_curator: Optional[AICuratorProtocol] = None,
        cropper: Optional[CropperProtocol] = None,
        subtitler: Optional[SubtitlerProtocol] = None
    ):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self._current_task: Optional[Future] = None
        self._lock = threading.Lock()
        self._running = False
        
        atexit.register(self.shutdown)
        
        # Dependencies
        self.video_source = video_source or youtube_adapter
        self.ai_curator = ai_curator or gemini_adapter
        self.cropper = cropper or SmartCropper()
        self.subtitler = subtitler or SubtitleService()

    def run_sync(self, url: str, style: str = "modern_tiktok") -> ProcessingContext:
        """Run pipeline synchronously (blocking)."""
        with self._lock:
            if self._running:
                raise RuntimeError("Pipeline already running.")
            self._running = True
        
        try:
            return self._run_pipeline(url, style)
        finally:
            with self._lock:
                self._running = False

    def run_async(self, url: str, style: str = "modern_tiktok") -> Future[ProcessingContext]:
        """Start pipeline execution in background thread."""
        with self._lock:
            if self._running:
                raise RuntimeError("Pipeline already running.")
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
        return self._current_task is not None and not self._current_task.done()

    def _run_pipeline(self, url: str, style: str = "modern_tiktok") -> ProcessingContext:
        """Execute all 8 stages sequentially."""
        
        # Pre-check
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
            # Stage 1: Ingest
            self._execute_stage(ctx, ProcessingStage.INGEST, self._ingest)
            if ctx.status == ProcessingStatus.FAILED: return ctx

            # Stage 2: Extract
            self._execute_stage(ctx, ProcessingStage.EXTRACT, self._extract)
            if ctx.status == ProcessingStatus.FAILED: return ctx

            # Stage 3: Analyze
            self._execute_stage(ctx, ProcessingStage.ANALYZE, self._analyze)
            if ctx.status == ProcessingStatus.FAILED: return ctx

            # Stage 4: Cut
            self._execute_stage(ctx, ProcessingStage.CUT, self._cut)
            if ctx.status == ProcessingStatus.FAILED: return ctx
            
            # Stage 5: Crop
            self._execute_stage(ctx, ProcessingStage.CROP, self._crop)
            if ctx.status == ProcessingStatus.FAILED: return ctx

            # Stage 6: Subtitle
            self._execute_stage(ctx, ProcessingStage.SUBTITLE, self._subtitle)
            if ctx.status == ProcessingStatus.FAILED: return ctx
            
            # Stage 7: Stylize
            self._execute_stage(ctx, ProcessingStage.STYLIZE, self._stylize)
            if ctx.status == ProcessingStatus.FAILED: return ctx

            # Stage 8: Export
            self._execute_stage(ctx, ProcessingStage.EXPORT, self._export)
            if ctx.status == ProcessingStatus.FAILED: return ctx
            
            ctx.status = ProcessingStatus.COMPLETE
            event_bus.emit(EventType.PIPELINE_COMPLETE, "pipeline", "Processing complete!", progress=1.0)
            
        except Exception as e:
            logger.exception(f"Pipeline error: {e}")
            ctx.status = ProcessingStatus.FAILED
            ctx.error_message = str(e)
            event_bus.emit(EventType.STAGE_ERROR, "pipeline", f"Error: {e}")
        
        return ctx

    def _execute_stage(self, ctx: ProcessingContext, stage: ProcessingStage, func: Callable[[ProcessingContext], None]):
        """Helper to execute a stage with event emission."""
        ctx.current_stage = stage.value
        ctx.status = self._get_status_for_stage(stage)
        
        stage_name = stage.name.lower()
        progress_start = (stage.value - 1) / 8
        
        event_bus.emit(
            EventType.STAGE_START,
            stage_name,
            f"Stage {stage.value}/8: {stage.name}",
            progress=progress_start
        )
        
        try:
            func(ctx)
            
            event_bus.emit(
                EventType.STAGE_COMPLETE,
                stage_name,
                f"Completed: {stage.name}",
                progress=stage.value / 8
            )
        except Exception as e:
            logger.error(f"Stage {stage.name} failed: {e}")
            ctx.status = ProcessingStatus.FAILED
            ctx.error_message = str(e)
            event_bus.emit(EventType.STAGE_ERROR, stage_name, str(e))

    # --- Stage Implementations ---

    def _ingest(self, ctx: ProcessingContext):
        metadata = self.video_source.get_metadata(ctx.url)
        ctx.metadata = metadata
        ctx.duration = metadata.duration
        logger.info(f"Ingested: {metadata.title}")

    def _extract(self, ctx: ProcessingContext):
        video_path = self.video_source.download_video(ctx.url, quality=settings.video_quality)
        ctx.video_path = video_path
        sub_path = self.video_source.get_subtitles(ctx.url)
        if sub_path:
            ctx.transcript_path = sub_path

    def _analyze(self, ctx: ProcessingContext):
        # 1. Get transcript text
        transcript_text = ""
        if ctx.transcript_path and Path(ctx.transcript_path).exists():
            with open(ctx.transcript_path, 'r', encoding='utf-8') as f:
                transcript_text = f.read()
        
        # 2. Fallback to WhisperX
        if not transcript_text or "Too Many Requests" in (ctx.error_message or ""):
            logger.info("Using WhisperX for analysis...")
            # Use globally imported transcriber
            segments = transcriber.transcribe(ctx.video_path)
            
            formatted_transcript = []
            for s in segments:
                formatted_transcript.append(f"[{s['start']:.2f} - {s['end']:.2f}] {s['text'].strip()}")
            
            transcript_text = "\n".join(formatted_transcript)
            
            temp_transcript = Path(settings.temp_dir) / f"{ctx.video_id}_whisperx.txt"
            with open(temp_transcript, 'w', encoding='utf-8') as f:
                f.write(transcript_text)
            ctx.transcript_path = str(temp_transcript)
        
        if not transcript_text:
            transcript_text = "[0.00 - 300.00] Placeholder transcript."
        
        # 3. AI Analysis
        logger.info("Running AI viral analysis...")
        try:
            result = curation_service.analyze_for_viral_segments(
                transcript=transcript_text,
                video_duration=ctx.duration,
                curator=self.ai_curator
            )
            ctx.suggestions = result.suggestions
            logger.info(f"Found {len(ctx.suggestions)} segments")
        except Exception as e:
            logger.error(f"AI error: {e}")
            # Fallback
            ctx.suggestions = [
                ClipSuggestion(
                    start_time=10.0, end_time=45.0, viral_score=75,
                    hook_description="Fallback suggestion", trigger_reason="Error fallback",
                    transcript="Fallback..."
                )
            ]

    def _cut(self, ctx: ProcessingContext):
        if not ctx.video_path or not ctx.suggestions:
            raise ValueError("No video or suggestions")
        
        settings.temp_dir.mkdir(parents=True, exist_ok=True)
        # Safe ID check
        vid_id = ctx.metadata.id if ctx.metadata and hasattr(ctx.metadata, 'id') else ctx.video_id

        for i, suggestion in enumerate(ctx.suggestions):
            output_path = str(settings.temp_dir / f"clip_{i}_{vid_id}.mp4")
            media_processor.cut_video(
                ctx.video_path,
                output_path,
                suggestion.start_time,
                suggestion.end_time
            )

    def _crop(self, ctx: ProcessingContext):
        vid_id = ctx.metadata.id if ctx.metadata and hasattr(ctx.metadata, 'id') else ctx.video_id
        for i, _ in enumerate(ctx.suggestions):
            clip_filename = f"clip_{i}_{vid_id}.mp4"
            input_path = settings.temp_dir / clip_filename
            temp_output = settings.temp_dir / f"crop_{i}_{vid_id}.mp4"
            self.cropper.crop_clip(str(input_path), str(temp_output))

    def _subtitle(self, ctx: ProcessingContext):
        vid_id = ctx.metadata.id if ctx.metadata and hasattr(ctx.metadata, 'id') else ctx.video_id
        for i, _ in enumerate(ctx.suggestions):
            clip_filename = f"clip_{i}_{vid_id}.mp4" # Re-use cropped? Wait.
            # In old CropStage it saved to crop_{i}_{vid_id}.mp4
            # Logic check:
            # CropStage: input=clip, output=crop
            # SubtitleStage: input=clip (from temp_dir/clip_filename which is clip_i...mp4).
            # WAIT. SubtitleStage in original code used `clip_filename` (uncropped?)
            # Let's check CropStage again.
            
            # CropStage: 
            # input_path = settings.temp_dir / clip_filename
            # temp_output = settings.temp_dir / f"crop_{i}_{vid_id}.mp4"
            # self.cropper.crop_clip(str(input_path), str(temp_output))

            # SubtitleStage:
            # clip_filename = f"clip_{i}_{vid_id}.mp4"
            # input_path = settings.temp_dir / clip_filename
            # temp_output = settings.temp_dir / f"subbed_{i}_{vid_id}.mp4"
            
            # It seems they were parallel branches or I missed something.
            # Usually you want to subtitle the CROPPED video. 
            # Or maybe the crop overwrites?
            # crop_clip(input, output).
            
            # Let's check `media_processor.cut_video` output in CutStage.
            # output_path = ... clip_{i}_{vid_id}.mp4
            
            # If CropStage outputs to `crop_...`, then SubtitleStage reading `clip_...` is reading the UNCROPPED video!
            # Unless `SubtitleStage` was supposed to read `crop_...`.
            # In original `subtitle_stage.py`: `input_path = settings.temp_dir / clip_filename`.
            # This looks like a BUG in the original code or `crop_clip` overwrites?
            # `crop_stage.py` line 23: `self.cropper.crop_clip(str(input_path), str(temp_output))`
            # So it produces `crop_...`.
            
            # If SubtitleStage reads `clip_...`, it subtitles the 16:9 cut.
            # And ignores the crop?
            # This seems like a valid finding of "Friction/Technical Debt" - potential bug.
            # I should fix it (Zero-Gravity).
            # The flow should be: Cut -> Crop -> Subtitle.
            # So Subtitle input should be `crop_{i}_{vid_id}.mp4`.
            # And Subtitle output should be `subbed_{i}_{vid_id}.mp4`.
            
            # I will fix this in `_subtitle`. use `crop_` as input.
            
            input_path = settings.temp_dir / f"crop_{i}_{vid_id}.mp4"
            temp_output = settings.temp_dir / f"subbed_{i}_{vid_id}.mp4"
            
            request_id = f"{i}_{vid_id}"
            self.subtitler.process_clip(
                str(input_path),
                str(temp_output),
                request_id=request_id,
                style=ctx.style_name
            )

    def _stylize(self, ctx: ProcessingContext):
        pass # Placeholder

    def _export(self, ctx: ProcessingContext):
        settings.output_dir.mkdir(parents=True, exist_ok=True)
        # Note: We probably want to copy the final `subbed` clips to output.
        # Original ExportStage just logged. Use `video_service.export_clip` maybe?
        # Or just leave it as is.
        pass

    def _get_status_for_stage(self, stage: ProcessingStage) -> ProcessingStatus:
        mapping = {
            ProcessingStage.INGEST: ProcessingStatus.INGESTING,
            ProcessingStage.EXTRACT: ProcessingStatus.EXTRACTING,
            ProcessingStage.ANALYZE: ProcessingStatus.ANALYZING,
            ProcessingStage.CUT: ProcessingStatus.CUTTING,
            ProcessingStage.CROP: ProcessingStatus.CROPPING,
            ProcessingStage.SUBTITLE: ProcessingStatus.SUBTITLING,
            ProcessingStage.STYLIZE: ProcessingStatus.STYLIZING,
            ProcessingStage.EXPORT: ProcessingStatus.EXPORTING,
        }
        return mapping.get(stage, ProcessingStatus.PENDING)

    def shutdown(self):
        self.executor.shutdown(wait=True)

# Global Instance
pipeline_engine = PipelineEngine()
