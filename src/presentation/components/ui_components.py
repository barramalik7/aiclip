"""
AI Viral Clipper - UI Components
Reusable Streamlit components for the dashboard.
"""
import streamlit as st
from typing import List, Optional, Dict, Any
from datetime import datetime

from presentation.styles import get_score_badge, get_clip_card_class, metric_card


def hero_section():
    """Render the hero/header section."""
    st.markdown("""
    <div style="text-align: center; padding: 40px 0 20px 0;" class="fade-in">
        <h1 style="font-size: 3rem; margin-bottom: 0; font-weight: 800;">
            AI <span class="gradient-text">VIRAL CLIPPER</span>
        </h1>
        <p style="color: #71717a; font-size: 1.1rem; margin-top: 8px;">
            Transform long-form content into viral shorts with AI precision
        </p>
    </div>
    """, unsafe_allow_html=True)


def url_input_section(style_options: List[str] = None) -> tuple[Optional[str], str]:
    """Render URL input and style selection, returning (url, selected_style)."""
    col1, col2, col3 = st.columns([1, 3, 1])
    
    with col2:
        url = st.text_input(
            "YouTube URL",
            placeholder="Paste a YouTube URL here...",
            label_visibility="collapsed",
            key="url_input"
        )
        
        # Style selection row (new)
        if style_options:
            st.markdown("<div style='margin-top: 10px; margin-bottom: 5px; font-weight: 500; font-size: 0.9rem; color: #a1a1aa;'>Caption Style Template</div>", unsafe_allow_html=True)
            selected_style = st.selectbox(
                "Caption Style",
                options=style_options,
                index=9 if "modern_tiktok" in style_options else 0,
                label_visibility="collapsed",
                key="style_input"
            )
        else:
            selected_style = "modern_tiktok"
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Generate button
        col_a, col_b, col_c = st.columns([1, 2, 1])
        with col_b:
            clicked = st.button(
                "✨ GENERATE VIRAL CLIPS",
                use_container_width=True,
                type="primary"
            )
        
        if clicked and url:
            return url, selected_style
        elif clicked and not url:
            st.toast("Please paste a YouTube URL first", icon="⚠️")
    
    return None, selected_style


def metrics_row(
    quality: str = "1080p",
    clips_count: int = 0,
    avg_score: float = 0,
    status: str = "Ready"
):
    """Render metrics overview row."""
    cols = st.columns(4)
    
    metrics_data = [
        ("quality", quality, "Source Quality", "📹"),
        ("clips", str(clips_count), "Clips Found", "🎬"),
        ("score", f"{avg_score:.0f}", "Avg Score", "📊"),
        ("status", status, "Status", "⚡"),
    ]
    
    for col, (key, value, label, icon) in zip(cols, metrics_data):
        with col:
            st.markdown(f'''
            <div class="glass-card" style="text-align: center; padding: 20px;">
                <div style="font-size: 28px; margin-bottom: 8px;">{icon}</div>
                <div class="metric-value" style="font-size: 24px;">{value}</div>
                <div class="metric-label">{label}</div>
            </div>
            ''', unsafe_allow_html=True)


def clip_card(
    clip_id: int,
    title: str,
    score: int,
    start_time: float,
    end_time: float,
    hook: str = "",
    trigger: str = "",
    on_preview: callable = None,
    on_edit: callable = None,
    on_export: callable = None
):
    """Render a single clip card with actions."""
    duration = end_time - start_time
    card_class = get_clip_card_class(score)
    badge = get_score_badge(score)
    
    # Format time
    def fmt_time(seconds: float) -> str:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"
    
    time_range = f"{fmt_time(start_time)} → {fmt_time(end_time)} ({duration:.0f}s)"
    
    st.markdown(f'''
    <div class="{card_class}">
        <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
            <div>
                <h4 style="margin: 0 0 8px 0; font-weight: 600; font-size: 1.1rem;">
                    {title}
                </h4>
                <div style="color: #a1a1aa; font-size: 0.9rem;">
                    ⏱️ {time_range}
                </div>
            </div>
            {badge}
        </div>
        <div style="margin-top: 12px;">
            <div style="color: #a1a1aa; font-size: 0.85rem; margin-bottom: 4px;">
                <strong style="color: #fafafa;">Hook:</strong> {hook}
            </div>
            <div style="color: #a1a1aa; font-size: 0.85rem;">
                <strong style="color: #fafafa;">Trigger:</strong> {trigger}
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("▶️ Preview", key=f"preview_{clip_id}", use_container_width=True):
            if on_preview:
                on_preview(clip_id)
    with col2:
        if st.button("✏️ Edit", key=f"edit_{clip_id}", use_container_width=True):
            if on_edit:
                on_edit(clip_id)
    with col3:
        if st.button("⬇️ Export", key=f"export_{clip_id}", use_container_width=True, type="primary"):
            if on_export:
                on_export(clip_id)


def clip_list(clips: List[Dict[str, Any]], callbacks: Dict = None):
    """Render a list of clip cards."""
    callbacks = callbacks or {}
    
    if not clips:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 40px;">
            <div style="font-size: 48px; margin-bottom: 16px;">🎬</div>
            <h3 style="margin: 0 0 8px 0;">No clips yet</h3>
            <p style="color: #71717a; margin: 0;">Paste a YouTube URL to get started</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    for clip in clips:
        clip_card(
            clip_id=clip.get("id", 0),
            title=clip.get("title", "Viral Segment"),
            score=clip.get("score", 0),
            start_time=clip.get("start_time", 0),
            end_time=clip.get("end_time", 0),
            hook=clip.get("hook", ""),
            trigger=clip.get("trigger", ""),
            on_preview=callbacks.get("preview"),
            on_edit=callbacks.get("edit"),
            on_export=callbacks.get("export")
        )


def video_info_card(title: str, channel: str, duration: int, thumbnail: str = None):
    """Render source video information card."""
    duration_fmt = f"{duration // 60}:{duration % 60:02d}"
    
    st.markdown(f'''
    <div class="glass-panel">
        <h3 style="margin: 0 0 16px 0;">📺 Source Video</h3>
        <div style="margin-bottom: 12px;">
            <div style="font-weight: 600; font-size: 1.1rem; margin-bottom: 8px;">
                {title}
            </div>
            <div style="color: #a1a1aa;">
                <span>👤 {channel}</span>
                <span style="margin-left: 16px;">⏱️ {duration_fmt}</span>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def empty_state(title: str = "Ready to Clip", description: str = "Paste a YouTube URL above to get started"):
    """Render empty state placeholder."""
    st.markdown(f'''
    <div style="text-align: center; padding: 80px 20px;">
        <div style="font-size: 64px; margin-bottom: 24px; opacity: 0.5;">🎬</div>
        <h2 style="margin: 0 0 12px 0; color: #52525b;">{title}</h2>
        <p style="color: #3f3f46; max-width: 400px; margin: 0 auto;">
            {description}
        </p>
    </div>
    ''', unsafe_allow_html=True)


def history_sidebar(videos: List[Dict[str, Any]], on_select: callable = None):
    """Render history sidebar with recent videos."""
    st.sidebar.markdown("### 📚 Recent Videos")
    
    if not videos:
        st.sidebar.markdown("*No history yet*")
        return
    
    for video in videos[:10]:
        title = video.get("title", "Unknown")[:30] + "..."
        created = video.get("created_at", "")
        
        if st.sidebar.button(f"📹 {title}", key=f"hist_{video.get('id')}", use_container_width=True):
            if on_select:
                on_select(video.get("id"))
