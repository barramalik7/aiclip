"""Infrastructure Module - External Adapters"""
from .media import media_processor, subtitle_generator, STYLE_TEMPLATES
from .tube import youtube_adapter
from .persistence import database, init_database, VideoRepository, ClipRepository
from .ai import gemini_adapter, GeminiAdapter

__all__ = [
    "media_processor",
    "subtitle_generator", 
    "STYLE_TEMPLATES",
    "youtube_adapter",
    "database",
    "init_database",
    "VideoRepository",
    "ClipRepository",
    "gemini_adapter",
    "GeminiAdapter"
]
