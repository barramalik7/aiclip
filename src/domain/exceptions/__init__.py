"""Domain Exceptions Module"""
from .errors import (
    ClipperError,
    DownloadError,
    TranscriptionError,
    FFmpegError,
    AIError,
    DatabaseError,
    ValidationError,
    InvalidURLError,
    ClipTooShortError,
    NoViralSegmentsError
)

__all__ = [
    "ClipperError",
    "DownloadError",
    "TranscriptionError",
    "FFmpegError",
    "AIError",
    "DatabaseError",
    "ValidationError",
    "InvalidURLError",
    "ClipTooShortError",
    "NoViralSegmentsError"
]
