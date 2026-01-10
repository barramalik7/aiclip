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

# Import unified style registry from domain layer (FP-002: Single source of truth)
from core.styles import STYLE_TEMPLATES, get_ssa_style


@dataclass
class SubtitleSegment:
    """A single subtitle segment with timing."""
    text: str
    start_ms: int  # Milliseconds
    end_ms: int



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
