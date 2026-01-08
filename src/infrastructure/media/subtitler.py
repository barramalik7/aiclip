"""
AI Viral Clipper - Subtitle Service
Handles transcription, subtitle generation, and burning for video clips.
"""
import shutil
from pathlib import Path
from typing import List, Optional

from shared import logger
from infrastructure.ai.transcriber import transcriber
from infrastructure.media.processors import media_processor
from infrastructure.media.subtitle_gen import subtitle_generator, SubtitleSegment


class SubtitleService:
    """Service for generating and burning subtitles."""

    def process_clip(self, input_path: str, output_path: str, request_id: str, style: str = "modern_tiktok") -> None:
        """
        Transcribe audio, generate subtitles, and burn them into the video.
        
        Args:
            input_path: Path to source video clip
            output_path: Path to save processed video (usually temp filename)
            request_id: Unique ID for naming temp artifacts (e.g. clip_index_video_id)
            style: Name of the caption style template to use
        """
        path_in = Path(input_path)
        path_out = Path(output_path)
        
        if not path_in.exists():
            logger.warning(f"Clip not found for subtitling: {input_path}")
            return

        # 1. Transcribe Audio
        logger.info(f"Transcribing audio for: {path_in.name}")
        segments_raw = transcriber.transcribe(str(path_in))
        
        # Convert to Domain Segments
        segments = [
            SubtitleSegment(
                text=seg["text"].strip(),
                start_ms=int(seg["start"] * 1000),
                end_ms=int(seg["end"] * 1000)
            )
            for seg in segments_raw
        ]
        
        # 2. Generate ASS File
        # Use parent dir of input for temp artifacts (usually src/temp)
        work_dir = path_in.parent
        ass_path = work_dir / f"subs_{request_id}.ass"
        
        subtitle_generator.create_ass_file(
            segments=segments,
            output_path=str(ass_path),
            style_name=style
        )
        
        # 3. Burn Subtitles
        media_processor.burn_subtitles(
            input_path=str(path_in),
            output_path=str(path_out),
            subtitle_path=str(ass_path)
        )
        
        # 4. Commit (Overwrite original or keep as new file)
        # Similar compatibility logic to SmartCropper
        if path_out.exists():
            shutil.move(str(path_out), str(path_in))
            logger.info(f"Subtitles burned successfully: {path_in.name}")
