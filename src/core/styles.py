"""
AI Viral Clipper - Unified Caption Style Registry
Single source of truth for all caption styles (FP-002 fix).

This consolidates:
- SSAStyle definitions (previously in infrastructure/media/subtitle_gen.py)
- UI metadata (previously in presentation/components/caption_style_selector.py)
"""
from dataclasses import dataclass
from typing import Dict, Optional

import pysubs2
from pysubs2 import SSAStyle


@dataclass(frozen=True)
class CaptionStyle:
    """
    Complete caption style definition combining rendering and UI metadata.
    
    Attributes:
        key: Unique identifier for the style
        display_name: Human-readable name for UI
        description: Short description for UI tooltips
        primary_color: Hex color for UI preview
        secondary_color: Hex color for UI preview (gradients/highlights)
        is_new: Whether to show "NEW" badge in UI
        ssa_style: pysubs2 SSAStyle for subtitle rendering
        uppercase: Whether to render text in uppercase
    """
    key: str
    display_name: str
    description: str
    primary_color: str
    secondary_color: str
    is_new: bool
    ssa_style: SSAStyle
    uppercase: bool = False


def _create_ssa_style(
    fontname: str,
    fontsize: int,
    primary_rgb: tuple,
    outline_rgb: tuple = (0, 0, 0),
    secondary_rgb: Optional[tuple] = None,
    back_rgba: Optional[tuple] = None,
    bold: bool = True,
    italic: bool = False,
    outline: int = 3,
    shadow: int = 0,
    alignment: int = 5,
    marginv: int = 70,
    borderstyle: int = 1
) -> SSAStyle:
    """Factory function to create SSAStyle with cleaner syntax."""
    style = SSAStyle(
        fontname=fontname,
        fontsize=fontsize,
        primarycolor=pysubs2.Color(*primary_rgb),
        outlinecolor=pysubs2.Color(*outline_rgb),
        bold=bold,
        italic=italic,
        outline=outline,
        shadow=shadow,
        alignment=alignment,
        marginv=marginv,
        borderstyle=borderstyle
    )
    
    if secondary_rgb:
        style.secondarycolor = pysubs2.Color(*secondary_rgb)
    
    if back_rgba:
        style.backcolor = pysubs2.Color(*back_rgba)
    
    return style


# === Unified Style Registry ===
# Single source of truth for all caption styles

CAPTION_STYLES: Dict[str, CaptionStyle] = {
    "karaoke": CaptionStyle(
        key="karaoke",
        display_name="Karaoke",
        description="Word-by-word highlight",
        primary_color="#FFFFFF",
        secondary_color="#FFFF00",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Impact",
            fontsize=72,
            primary_rgb=(255, 255, 255),
            secondary_rgb=(255, 255, 0),
            back_rgba=(0, 0, 0, 128),
            outline=4,
            marginv=80
        )
    ),
    
    "deep_diver": CaptionStyle(
        key="deep_diver",
        display_name="Deep Diver",
        description="Black text, green highlight box",
        primary_color="#000000",
        secondary_color="#90EE90",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Arial",
            fontsize=58,
            primary_rgb=(0, 0, 0),
            back_rgba=(144, 238, 144, 220),
            outline=0,
            borderstyle=3,
            marginv=70
        )
    ),
    
    "pod_p": CaptionStyle(
        key="pod_p",
        display_name="Pod P",
        description="Purple gradient clean text",
        primary_color="#8A2BE2",
        secondary_color="#8A2BE2",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Montserrat",
            fontsize=64,
            primary_rgb=(138, 43, 226),
            marginv=70
        )
    ),
    
    "popline": CaptionStyle(
        key="popline",
        display_name="Popline",
        description="White/cyan dual-color with border",
        primary_color="#FFFFFF",
        secondary_color="#00FFFF",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Bebas Neue",
            fontsize=68,
            primary_rgb=(255, 255, 255),
            secondary_rgb=(0, 255, 255),
            outline_rgb=(0, 200, 200),
            outline=4,
            marginv=60
        )
    ),
    
    "seamless_bounce": CaptionStyle(
        key="seamless_bounce",
        display_name="Seamless Bounce",
        description="Orange/yellow gradient animation",
        primary_color="#FFA500",
        secondary_color="#FFFF00",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Outfit",
            fontsize=56,
            primary_rgb=(255, 165, 0),
            secondary_rgb=(255, 255, 0),
            marginv=70
        )
    ),
    
    "beasty": CaptionStyle(
        key="beasty",
        display_name="Beasty",
        description="Simple minimal white",
        primary_color="#FFFFFF",
        secondary_color="#FFFFFF",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Arial",
            fontsize=52,
            primary_rgb=(255, 255, 255),
            bold=False,
            outline=2,
            marginv=80
        )
    ),
    
    "youshaei": CaptionStyle(
        key="youshaei",
        display_name="Youshaei",
        description="Professional outline style",
        primary_color="#FFFFFF",
        secondary_color="#FFFFFF",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Inter",
            fontsize=54,
            primary_rgb=(255, 255, 255),
            marginv=70
        )
    ),
    
    "mozi": CaptionStyle(
        key="mozi",
        display_name="Mozi",
        description="White/green bold style",
        primary_color="#FFFFFF",
        secondary_color="#00FF00",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Impact",
            fontsize=70,
            primary_rgb=(255, 255, 255),
            secondary_rgb=(0, 255, 0),
            outline=4,
            marginv=60
        )
    ),
    
    "glitch_infinite": CaptionStyle(
        key="glitch_infinite",
        display_name="Glitch Infinite",
        description="Glitch effect style",
        primary_color="#FFA500",
        secondary_color="#FFFF00",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Roboto",
            fontsize=58,
            primary_rgb=(255, 165, 0),
            secondary_rgb=(255, 255, 0),
            shadow=2,
            marginv=70
        )
    ),
    
    "baby_earthquake": CaptionStyle(
        key="baby_earthquake",
        display_name="Baby Earthquake",
        description="Handwritten italic style",
        primary_color="#FFFF00",
        secondary_color="#FFFF00",
        is_new=True,
        ssa_style=_create_ssa_style(
            fontname="Georgia",
            fontsize=52,
            primary_rgb=(255, 255, 0),
            bold=False,
            italic=True,
            outline=2,
            shadow=1,
            marginv=80
        )
    ),
    
    "modern_tiktok": CaptionStyle(
        key="modern_tiktok",
        display_name="Modern TikTok",
        description="Classic bold white text",
        primary_color="#FFFFFF",
        secondary_color="#FFFFFF",
        is_new=False,
        ssa_style=_create_ssa_style(
            fontname="Proxima Nova",
            fontsize=60,
            primary_rgb=(255, 255, 255),
            back_rgba=(0, 0, 0, 128),
            outline=2,
            marginv=60
        )
    ),
}


# === Convenience Accessors ===

def get_style(key: str) -> CaptionStyle:
    """Get a caption style by key, with fallback to default."""
    return CAPTION_STYLES.get(key, CAPTION_STYLES["modern_tiktok"])


def get_ssa_style(key: str) -> SSAStyle:
    """Get the SSAStyle for rendering subtitles."""
    return get_style(key).ssa_style


def get_style_keys() -> list[str]:
    """Get all available style keys."""
    return list(CAPTION_STYLES.keys())


def get_style_display_name(key: str) -> str:
    """Get the display name for a style."""
    return get_style(key).display_name


# Legacy compatibility - maps to old STYLE_TEMPLATES format
STYLE_TEMPLATES: Dict[str, SSAStyle] = {
    key: style.ssa_style for key, style in CAPTION_STYLES.items()
}
