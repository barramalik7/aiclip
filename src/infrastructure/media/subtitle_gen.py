"""
AI Viral Clipper - ASS Subtitle Generator
Programmatic .ass file creation for karaoke-style captions.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import List

import pysubs2
from pysubs2 import SSAFile, SSAEvent, SSAStyle

from shared import logger


@dataclass
class SubtitleSegment:
    """A single subtitle segment with timing."""
    text: str
    start_ms: int  # Milliseconds
    end_ms: int


# === Caption Style Templates ===
# New styles matching the reference UI design

STYLE_TEMPLATES = {
    # Karaoke - Yellow text with word-by-word highlighting effect
    "karaoke": SSAStyle(
        fontname="Impact",
        fontsize=72,
        primarycolor=pysubs2.Color(255, 255, 255),  # White base
        secondarycolor=pysubs2.Color(255, 255, 0),  # Yellow highlight
        outlinecolor=pysubs2.Color(0, 0, 0),
        backcolor=pysubs2.Color(0, 0, 0, 128),
        bold=True,
        outline=4,
        shadow=0,
        alignment=5,
        marginv=80
    ),
    # Deep Diver - Black text on green highlight box
    "deep_diver": SSAStyle(
        fontname="Arial",
        fontsize=58,
        primarycolor=pysubs2.Color(0, 0, 0),  # Black text
        outlinecolor=pysubs2.Color(0, 0, 0),
        backcolor=pysubs2.Color(144, 238, 144, 220),  # Light green background
        bold=True,
        borderstyle=3,  # Opaque box
        outline=0,
        shadow=0,
        alignment=5,
        marginv=70
    ),
    # Pod P - Purple gradient clean text
    "pod_p": SSAStyle(
        fontname="Montserrat",
        fontsize=64,
        primarycolor=pysubs2.Color(138, 43, 226),  # Purple
        outlinecolor=pysubs2.Color(0, 0, 0),
        bold=True,
        outline=3,
        shadow=0,
        alignment=5,
        marginv=70
    ),
    # Popline - White/cyan dual-color style with border
    "popline": SSAStyle(
        fontname="Bebas Neue",
        fontsize=68,
        primarycolor=pysubs2.Color(255, 255, 255),  # White
        secondarycolor=pysubs2.Color(0, 255, 255),  # Cyan
        outlinecolor=pysubs2.Color(0, 200, 200),  # Cyan outline
        bold=True,
        outline=4,
        shadow=0,
        alignment=5,
        marginv=60
    ),
    # Seamless Bounce - Orange/yellow gradient with animation feel
    "seamless_bounce": SSAStyle(
        fontname="Outfit",
        fontsize=56,
        primarycolor=pysubs2.Color(255, 165, 0),  # Orange
        secondarycolor=pysubs2.Color(255, 255, 0),  # Yellow
        outlinecolor=pysubs2.Color(0, 0, 0),
        bold=True,
        outline=3,
        shadow=0,
        alignment=5,
        marginv=70
    ),
    # Beasty - Simple white minimal text
    "beasty": SSAStyle(
        fontname="Arial",
        fontsize=52,
        primarycolor=pysubs2.Color(255, 255, 255),
        outlinecolor=pysubs2.Color(0, 0, 0),
        bold=False,
        outline=2,
        shadow=0,
        alignment=5,
        marginv=80
    ),
    # Youshaei - White outline professional style
    "youshaei": SSAStyle(
        fontname="Inter",
        fontsize=54,
        primarycolor=pysubs2.Color(255, 255, 255),
        outlinecolor=pysubs2.Color(0, 0, 0),
        bold=True,
        outline=3,
        shadow=0,
        alignment=5,
        marginv=70
    ),
    # Mozi - Bold white/green two-color style
    "mozi": SSAStyle(
        fontname="Impact",
        fontsize=70,
        primarycolor=pysubs2.Color(255, 255, 255),  # White
        secondarycolor=pysubs2.Color(0, 255, 0),    # Green
        outlinecolor=pysubs2.Color(0, 0, 0),
        bold=True,
        outline=4,
        shadow=0,
        alignment=5,
        marginv=60
    ),
    # Glitch Infinite - Orange/yellow glitch effect style
    "glitch_infinite": SSAStyle(
        fontname="Roboto",
        fontsize=58,
        primarycolor=pysubs2.Color(255, 165, 0),  # Orange
        secondarycolor=pysubs2.Color(255, 255, 0),  # Yellow
        outlinecolor=pysubs2.Color(0, 0, 0),
        bold=True,
        outline=3,
        shadow=2,
        alignment=5,
        marginv=70
    ),
    # Baby Earthquake - Italic yellow handwritten style
    "baby_earthquake": SSAStyle(
        fontname="Georgia",
        fontsize=52,
        primarycolor=pysubs2.Color(255, 255, 0),  # Yellow
        outlinecolor=pysubs2.Color(0, 0, 0),
        italic=True,
        bold=False,
        outline=2,
        shadow=1,
        alignment=5,
        marginv=80
    ),
    # Modern TikTok - Classic bold white text (Restored Default)
    "modern_tiktok": SSAStyle(
        fontname="Proxima Nova",
        fontsize=60,
        primarycolor=pysubs2.Color(255, 255, 255),
        outlinecolor=pysubs2.Color(0, 0, 0),
        backcolor=pysubs2.Color(0, 0, 0, 128),
        bold=True,
        outline=2,
        shadow=0,
        alignment=5,
        marginv=60
    )
}


class SubtitleGenerator:
    """Generate styled ASS subtitle files."""
    
    def __init__(self):
        self.available_styles = list(STYLE_TEMPLATES.keys())
    
    def create_ass_file(
        self,
        segments: List[SubtitleSegment],
        output_path: str,
        style_name: str = "modern_tiktok",
        video_width: int = 1080,
        video_height: int = 1920
    ) -> str:
        """
        Create an ASS subtitle file from segments.
        
        Args:
            segments: List of subtitle segments with timing
            output_path: Where to save the .ass file
            style_name: Template name from STYLE_TEMPLATES
            video_width: Target video width
            video_height: Target video height
            
        Returns:
            Path to created .ass file
        """
        subs = SSAFile()
        
        # Set video resolution
        subs.info["PlayResX"] = str(video_width)
        subs.info["PlayResY"] = str(video_height)
        
        # Get or default style
        style = STYLE_TEMPLATES.get(style_name, STYLE_TEMPLATES["modern_tiktok"])
        subs.styles["Default"] = style
        
        # Add subtitle events
        for segment in segments:
            event = SSAEvent(
                start=segment.start_ms,
                end=segment.end_ms,
                text=segment.text.upper() if style_name in ["hormozi", "hype"] else segment.text,
                style="Default"
            )
            subs.events.append(event)
        
        # Save file
        subs.save(output_path)
        logger.info(f"Created ASS file: {output_path} with style '{style_name}'")
        
        return output_path
    
    def create_karaoke_ass(
        self,
        words: List[tuple[str, int, int]],  # (word, start_ms, end_ms)
        output_path: str,
        style_name: str = "kinetic",
        video_width: int = 1080,
        video_height: int = 1920
    ) -> str:
        """
        Create word-by-word karaoke style ASS file.
        
        Args:
            words: List of (word, start_ms, end_ms) tuples
            output_path: Where to save the .ass file
            style_name: Template name
            video_width: Target video width
            video_height: Target video height
            
        Returns:
            Path to created .ass file
        """
        subs = SSAFile()
        subs.info["PlayResX"] = str(video_width)
        subs.info["PlayResY"] = str(video_height)
        
        style = STYLE_TEMPLATES.get(style_name, STYLE_TEMPLATES["kinetic"])
        subs.styles["Default"] = style
        
        # Each word gets its own event for "pop-in" effect
        for word, start_ms, end_ms in words:
            event = SSAEvent(
                start=start_ms,
                end=end_ms,
                text=word.upper(),
                style="Default"
            )
            subs.events.append(event)
        
        subs.save(output_path)
        logger.info(f"Created karaoke ASS: {output_path}")
        
        return output_path


# Singleton
subtitle_generator = SubtitleGenerator()
