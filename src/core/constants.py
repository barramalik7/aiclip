"""
AI Viral Clipper - Domain Constants
Centralized constants to eliminate magic strings and ensure DRY.
"""
from enum import Enum


class DefaultStyle(str, Enum):
    """Default caption style constant."""
    MODERN_TIKTOK = "modern_tiktok"
    KARAOKE = "karaoke"


class VideoQuality(int, Enum):
    """Video quality presets."""
    HD_720 = 720
    FULL_HD_1080 = 1080
    QHD_1440 = 1440
    UHD_4K = 2160


class AspectRatio(str, Enum):
    """Aspect ratio presets for social media platforms."""
    VERTICAL_9_16 = "9:16"      # TikTok, Reels, Shorts
    HORIZONTAL_16_9 = "16:9"   # YouTube, Twitter
    SQUARE_1_1 = "1:1"         # Instagram Feed
    PORTRAIT_4_5 = "4:5"       # Instagram Portrait


# Aspect ratio dimensions mapping
ASPECT_RATIO_DIMENSIONS = {
    AspectRatio.VERTICAL_9_16: {"width": 1080, "height": 1920, "label": "9:16 (TikTok/Reels)"},
    AspectRatio.HORIZONTAL_16_9: {"width": 1920, "height": 1080, "label": "16:9 (YouTube)"},
    AspectRatio.SQUARE_1_1: {"width": 1080, "height": 1080, "label": "1:1 (Instagram)"},
    AspectRatio.PORTRAIT_4_5: {"width": 1080, "height": 1350, "label": "4:5 (Instagram)"},
}


# Default video dimensions for vertical content
DEFAULT_VIDEO_WIDTH = 1080
DEFAULT_VIDEO_HEIGHT = 1920


class ProcessingStage(int, Enum):
    """Pipeline processing stages."""
    INGEST = 1
    EXTRACT = 2
    ANALYZE = 3
    CUT = 4
    CROP = 5
    SUBTITLE = 6
    STYLIZE = 7
    EXPORT = 8
