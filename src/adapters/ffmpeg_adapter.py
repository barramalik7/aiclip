"""
AI Viral Clipper - FFmpeg Media Processor
Precise video cutting, cropping, and subtitle burning.
"""
import subprocess
from pathlib import Path
from typing import Tuple

from core.exceptions import FFmpegError
from shared import logger, settings, handle_errors


class MediaProcessor:
    """FFmpeg-based video processing operations."""
    
    def __init__(self):
        self._ffmpeg_verified = False
    
    def _verify_ffmpeg(self) -> None:
        """Check if FFmpeg is available (lazy loaded)."""
        if self._ffmpeg_verified:
            return
            
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                raise FFmpegError("FFmpeg not found", "Please install FFmpeg.")
            self._ffmpeg_verified = True
        except FileNotFoundError:
            raise FFmpegError("FFmpeg not installed", "Please install FFmpeg.")
    
    def cut_video(
        self,
        input_path: str,
        output_path: str,
        start_time: float,
        end_time: float,
        buffer: float = 0.5
    ) -> str:
        """
        Cut a segment from video with optional buffer padding.
        
        Args:
            input_path: Source video file
            output_path: Destination file
            start_time: Start timestamp in seconds
            end_time: End timestamp in seconds
            buffer: Padding before/after in seconds
            
        Returns:
            Path to the cut video
        """
        self._verify_ffmpeg()
        # Apply buffer (don't go negative)
        actual_start = max(0, start_time - buffer)
        duration = (end_time + buffer) - actual_start
        
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(actual_start),  # Input seeking (fast)
            "-i", input_path,
            "-t", str(duration),
            "-c:v", "libx264",
            "-preset", settings.ffmpeg_preset,
            "-crf", settings.ffmpeg_crf,
            "-c:a", "aac",
            "-b:a", settings.ffmpeg_audio_bitrate,
            output_path
        ]
        
        logger.info(f"Cutting video: {start_time:.2f}s - {end_time:.2f}s")
        self._run_ffmpeg(cmd)
        
        return output_path
    
    def crop_to_vertical(
        self,
        input_path: str,
        output_path: str,
        center_x: int | None = None
    ) -> str:
        """
        Crop 16:9 video to 9:16 vertical format.
        
        Args:
            input_path: Source video (16:9)
            output_path: Destination file (9:16)
            center_x: Optional X coordinate to center crop on
            
        Returns:
            Path to cropped video
        """
        self._verify_ffmpeg()
        # Get video dimensions first
        width, height = self._get_video_dimensions(input_path)
        
        # Calculate crop dimensions for 9:16
        target_ratio = 9 / 16
        new_width = int(height * target_ratio)
        
        # Center or use provided center_x
        if center_x is None:
            x_offset = (width - new_width) // 2
        else:
            x_offset = max(0, min(center_x - new_width // 2, width - new_width))
        
        crop_filter = f"crop={new_width}:{height}:{x_offset}:0"
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", crop_filter,
            "-c:v", "libx264",
            "-preset", settings.ffmpeg_preset,
            "-crf", settings.ffmpeg_crf,
            "-c:a", "copy",
            output_path
        ]
        
        logger.info(f"Cropping to 9:16: {new_width}x{height}")
        self._run_ffmpeg(cmd)
        
        return output_path
    
    def burn_subtitles(
        self,
        input_path: str,
        output_path: str,
        subtitle_path: str
    ) -> str:
        """
        Burn ASS subtitles into video (hardsubs).
        
        Args:
            input_path: Source video
            output_path: Destination file
            subtitle_path: Path to .ass subtitle file
            
        Returns:
            Path to video with burned subtitles
        """
        self._verify_ffmpeg()
        # Escape Windows path for FFmpeg filter
        sub_path_escaped = subtitle_path.replace("\\", "/").replace(":", r"\:")
        
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf", f"ass='{sub_path_escaped}'",
            "-c:v", "libx264",
            "-preset", settings.ffmpeg_preset,
            "-crf", settings.ffmpeg_crf,
            "-c:a", "copy",
            output_path
        ]
        
        logger.info(f"Burning subtitles from: {subtitle_path}")
        self._run_ffmpeg(cmd)
        
        return output_path
    
    def _get_video_dimensions(self, video_path: str) -> Tuple[int, int]:
        """Get video width and height."""
        cmd = [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height",
            "-of", "csv=p=0",
            video_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise FFmpegError(f"Failed to get video dimensions: {result.stderr}")
        
        width, height = map(int, result.stdout.strip().split(","))
        return width, height
    
    @handle_errors()
    def _run_ffmpeg(self, cmd: list[str]) -> None:
        """Execute FFmpeg command with error handling."""
        logger.debug(f"Running: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            logger.error(f"FFmpeg error: {result.stderr}")
            raise FFmpegError(
                f"FFmpeg failed: {result.stderr[:200]}",
                "Video processing failed. Please try again."
            )


# Singleton instance
media_processor = MediaProcessor()
