"""
AI Viral Clipper - Domain Exceptions
Custom exception hierarchy for context-aware error handling.
"""


class ClipperError(Exception):
    """Base exception for all application errors."""
    def __init__(self, message: str, user_message: str | None = None):
        super().__init__(message)
        self.user_message = user_message or message


# === Infrastructure Errors ===

class DownloadError(ClipperError):
    """Failed to download video from YouTube."""
    pass


class TranscriptionError(ClipperError):
    """Failed to transcribe audio."""
    pass


class FFmpegError(ClipperError):
    """FFmpeg processing failed."""
    pass


class AIError(ClipperError):
    """AI/Gemini API error."""
    pass


class DatabaseError(ClipperError):
    """Database operation failed."""
    pass


# === Domain Errors ===

class ValidationError(ClipperError):
    """Input validation failed."""
    pass


class InvalidURLError(ValidationError):
    """Invalid YouTube URL provided."""
    def __init__(self, url: str):
        super().__init__(
            f"Invalid YouTube URL: {url}",
            "Please provide a valid YouTube video URL."
        )


class ClipTooShortError(ValidationError):
    """Clip duration is below minimum threshold."""
    def __init__(self, duration: float, minimum: float = 15.0):
        super().__init__(
            f"Clip duration {duration}s is below minimum {minimum}s",
            f"Clips must be at least {minimum} seconds long."
        )


class NoViralSegmentsError(ClipperError):
    """AI found no viral segments in the video."""
    def __init__(self):
        super().__init__(
            "No viral segments identified",
            "The AI couldn't find any viral-worthy segments in this video. Try a different video with more engaging content."
        )
