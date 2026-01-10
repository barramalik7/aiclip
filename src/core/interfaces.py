"""
AI Viral Clipper - Domain Interfaces (Protocols)
Contracts for adapters and services to ensure loose coupling (FP-001/FP-005).
"""
from dataclasses import dataclass
from typing import Protocol, List, Optional, Any, Dict, runtime_checkable

from .models import Video, ClipSuggestion


@dataclass
class VideoSourceMetadata:
    """Metadata retrieved from video source."""
    id: str
    title: str
    channel: str
    duration: int
    thumbnail_url: str
    url: str


@runtime_checkable
class VideoSourceProtocol(Protocol):
    """Protocol for video fetching adapters (Youtube, etc)."""
    
    def validate_url(self, url: str) -> str:
        """Validate URL and return video ID."""
        ...
    
    def get_metadata(self, url: str) -> VideoSourceMetadata:
        """Fetch metadata without downloading."""
        ...
    
    def download_video(self, url: str, quality: int = 1080, output_template: Optional[str] = None) -> str:
        """Download video and return path."""
        ...
    
    def get_subtitles(self, url: str, lang: str = "en") -> Optional[str]:
        """Download subtitles and return path."""
        ...


@runtime_checkable
class AICuratorProtocol(Protocol):
    """Protocol for AI analysis adapters (Gemini, Claude, etc)."""
    
    def analyze_transcript(
        self, 
        transcript: str, 
        video_duration: int, 
        min_segment_length: float = 30.0, 
        max_segments: int = 5
    ) -> List[ClipSuggestion]:
        """Analyze transcript for viral segments."""
        ...
        
    def score_hook(self, text: str) -> Dict[str, Any]:
        """Score the hook strength of a text."""
        ...
        
    def is_configured(self) -> bool:
        """Check if AI service is configured."""
        ...


@runtime_checkable
class TranscriberProtocol(Protocol):
    """Protocol for transcription services (WhisperX, etc)."""
    
    def transcribe(self, audio_path: str) -> List[Dict[str, Any]]:
        """Transcribe audio to segments with timestamps."""
        ...


@runtime_checkable
class CropperProtocol(Protocol):
    """Protocol for smart cropping services."""
    
    def crop_clip(self, input_path: str, output_path: str) -> None:
        """Crop a clip to 9:16 vertical format."""
        ...


@runtime_checkable
class SubtitlerProtocol(Protocol):
    """Protocol for subtitle generation services."""
    
    def process_clip(
        self, 
        input_path: str, 
        output_path: str, 
        request_id: str, 
        style: str = "modern_tiktok"
    ) -> None:
        """Generate and burn subtitles into video."""
        ...
