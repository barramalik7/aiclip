"""
AI Viral Clipper - Clip Grid Component
OpusClip-style grid layout for displaying generated clips.
"""
import streamlit as st
from typing import List, Dict, Any, Callable, Optional
from pathlib import Path
from domain import ViralClip


def _format_duration(seconds: float) -> str:
    """Format seconds to MM:SS."""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


def clip_grid_card(
    clip: ViralClip,
    index: int,
    on_select: Optional[Callable[[int], None]] = None
):
    """
    Render a single clip card in the grid.
    
    Displays:
    - Video thumbnail/preview placeholder
    - Duration overlay
    Args:
        clip: ViralClip domain entity
        index: int
        on_select: Optional[Callable[[int], None]] = None
    """
    clip_id = clip.id
    title = f"Viral Segment #{clip.id}"  # Fallback title
    score = clip.viral_score
    start_time = clip.start_time
    end_time = clip.end_time
    duration = end_time - start_time
    hook = clip.hook_description
    clip_path = clip.output_path
    
    # Score color
    if score >= 80:
        score_color = "#22c55e"  # Green
        score_bg = "rgba(34, 197, 94, 0.15)"
    elif score >= 60:
        score_color = "#eab308"  # Yellow
        score_bg = "rgba(234, 179, 8, 0.15)"
    else:
        score_color = "#ef4444"  # Red
        score_bg = "rgba(239, 68, 68, 0.15)"
    
    # Card HTML
    st.markdown(f'''
    <div class="clip-grid-card" style="
        background: rgba(39, 39, 42, 0.6);
        border: 1px solid rgba(63, 63, 70, 0.5);
        border-radius: 12px;
        overflow: hidden;
        transition: all 0.2s ease;
        cursor: pointer;
    ">
        <!-- Thumbnail Area -->
        <div style="
            position: relative;
            background: linear-gradient(135deg, #18181b 0%, #27272a 100%);
            aspect-ratio: 9/16;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        ">
            <!-- Play Icon Overlay -->
            <div style="
                width: 48px;
                height: 48px;
                background: rgba(255,255,255,0.15);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                backdrop-filter: blur(4px);
            ">
                <span style="font-size: 20px; margin-left: 4px;">▶</span>
            </div>
            
            <!-- Duration Badge -->
            <div style="
                position: absolute;
                top: 8px;
                right: 8px;
                background: rgba(0,0,0,0.7);
                padding: 2px 8px;
                border-radius: 4px;
                font-size: 0.75rem;
                font-weight: 500;
            ">
                00:00 {_format_duration(duration)}
            </div>
            
            <!-- Score Badge -->
            <div style="
                position: absolute;
                bottom: 8px;
                right: 8px;
                background: {score_bg};
                color: {score_color};
                padding: 4px 10px;
                border-radius: 6px;
                font-size: 0.8rem;
                font-weight: 600;
                border: 1px solid {score_color};
            ">
                {score}
            </div>
        </div>
        
        <!-- Info Area -->
        <div style="padding: 12px;">
            <div style="
                font-weight: 600;
                font-size: 0.9rem;
                line-height: 1.3;
                margin-bottom: 8px;
                display: -webkit-box;
                -webkit-line-clamp: 2;
                -webkit-box-orient: vertical;
                overflow: hidden;
            ">
                {title}
            </div>
            
            <!-- Tags -->
            <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                <span style="
                    background: rgba(139, 92, 246, 0.2);
                    color: #a78bfa;
                    padding: 2px 8px;
                    border-radius: 4px;
                    font-size: 0.7rem;
                    font-weight: 500;
                ">
                    Viral Hook
                </span>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Select button (Streamlit native for interactivity)
    if st.button("🔍 View Details", key=f"grid_select_{clip_id}", use_container_width=True):
        if on_select:
            on_select(clip_id)


def clip_grid(
    clips: List[ViralClip],
    columns: int = 3,
    on_select: Optional[Callable[[int], None]] = None
):
    """
    Render a grid of clip cards.
    
    Args:
        clips: List of clip dictionaries
        columns: Number of columns (default 3)
        on_select: Callback when a clip is selected
    """
    if not clips:
        st.markdown('''
        <div style="
            text-align: center;
            padding: 60px 20px;
            background: rgba(39, 39, 42, 0.4);
            border-radius: 16px;
            border: 1px dashed rgba(63, 63, 70, 0.5);
        ">
            <div style="font-size: 48px; margin-bottom: 16px; opacity: 0.5;">🎬</div>
            <h3 style="margin: 0 0 8px 0; color: #a1a1aa;">No Clips Generated</h3>
            <p style="color: #71717a; margin: 0;">Process a video to see viral clips here</p>
        </div>
        ''', unsafe_allow_html=True)
        return
    
    # Header
    st.markdown(f'''
    <div style="
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
    ">
        <h3 style="margin: 0;">🔥 {len(clips)} Viral Clips Found</h3>
        <span style="color: #71717a; font-size: 0.9rem;">Click a clip to view details</span>
    </div>
    ''', unsafe_allow_html=True)
    
    # Grid layout using Streamlit columns
    cols = st.columns(columns)
    
    for idx, clip in enumerate(clips):
        with cols[idx % columns]:
            clip_grid_card(clip, idx, on_select)
