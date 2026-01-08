"""
AI Viral Clipper - Clip Detail Component
OpusClip-style detail view for a single clip (Video + Transcript + Actions).
"""
import streamlit as st
from typing import Dict, Any, Callable, Optional, List
from pathlib import Path
from domain import ViralClip


def _format_timestamp(seconds: float) -> str:
    """Format seconds to MM:SS."""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


def clip_detail_view(
    clip: ViralClip,
    transcript_segments: Optional[List[Dict[str, Any]]] = None,
    on_back: Optional[Callable[[], None]] = None,
    on_export: Optional[Callable[[int], None]] = None,
    on_edit: Optional[Callable[[int], None]] = None
):
    """
    Render the full detail view for a single clip.
    
    Layout:
    - Header with back button and title
    - Left: Video player (vertical 9:16)
    - Right: Scene analysis, transcript, action buttons
    
    Args:
    Args:
        clip: ViralClip domain entity
        transcript_segments: Optional list of transcript segments with timestamps
        on_back: Callback to return to grid view
        on_export: Callback for export action
        on_edit: Callback for edit action
    """
    clip_id = clip.id
    # Title fallback logic since title isn't in DB model yet
    title = f"Viral Moment #{clip.id}" 
    score = clip.viral_score
    start_time = clip.start_time
    end_time = clip.end_time
    clip_path = clip.output_path
    hook = clip.hook_description
    trigger = clip.trigger_reason
    
    duration = end_time - start_time
    
    # === Header ===
    col_back, col_title, col_spacer = st.columns([1, 6, 3])
    
    with col_back:
        if st.button("← Back", key="detail_back", use_container_width=True):
            if on_back:
                on_back()
    
    with col_title:
        st.markdown(f'''
        <h2 style="margin: 0; font-weight: 700; line-height: 1.2;">
            {title}
        </h2>
        ''', unsafe_allow_html=True)
    
    st.markdown("<hr style='border: none; border-top: 1px solid rgba(63,63,70,0.5); margin: 16px 0;'>", unsafe_allow_html=True)
    
    # === Main Layout ===
    col_video, col_info = st.columns([1.2, 2])
    
    # --- Left Column: Video Player ---
    with col_video:
        # Like/Dislike buttons (visual only)
        like_col, dislike_col, spacer = st.columns([1, 1, 4])
        with like_col:
            st.button("👍", key="detail_like", use_container_width=True)
        with dislike_col:
            st.button("👎", key="detail_dislike", use_container_width=True)
        
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        
        # Low-res preview label
        st.markdown(f'''
        <div style="
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(39,39,42,0.8);
            padding: 4px 12px;
            border-radius: 6px;
            font-size: 0.75rem;
            margin-bottom: 8px;
        ">
            <span style="color: #22c55e;">●</span>
            <span>LOW-RES PREVIEW</span>
            <span style="color: #71717a;">00:00</span>
            <span style="color: #a1a1aa;">{_format_timestamp(duration)}</span>
        </div>
        ''', unsafe_allow_html=True)
        
        # Video player
        if clip_path and Path(clip_path).exists():
            st.video(clip_path)
        else:
            st.markdown('''
            <div style="
                aspect-ratio: 9/16;
                max-height: 500px;
                background: linear-gradient(135deg, #18181b 0%, #27272a 100%);
                border-radius: 12px;
                display: flex;
                align-items: center;
                justify-content: center;
                border: 1px solid rgba(63,63,70,0.5);
            ">
                <div style="text-align: center; color: #71717a;">
                    <div style="font-size: 48px; margin-bottom: 12px;">🎬</div>
                    <div>Video preview not available</div>
                </div>
            </div>
            ''', unsafe_allow_html=True)
    
    # --- Right Column: Analysis + Transcript + Actions ---
    with col_info:
        # Scene Analysis Header
        analysis_col, transcript_toggle = st.columns([3, 2])
        
        with analysis_col:
            st.markdown("<h4 style='margin: 0;'>Scene analysis</h4>", unsafe_allow_html=True)
        
        with transcript_toggle:
            show_transcript = st.checkbox("Transcript only", value=False, key="transcript_toggle")
        
        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        
        # Tags
        st.markdown(f'''
        <div style="
            display: inline-block;
            background: rgba(39,39,42,0.8);
            border: 1px solid rgba(63,63,70,0.5);
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 0.85rem;
            font-weight: 500;
            margin-bottom: 16px;
        ">
            🎭 Emotional story
        </div>
        ''', unsafe_allow_html=True)
        
        if not show_transcript:
            # Summary / Hook
            st.markdown(f'''
            <div style="
                background: rgba(39,39,42,0.4);
                border-radius: 10px;
                padding: 16px;
                margin-bottom: 16px;
                border: 1px solid rgba(63,63,70,0.3);
            ">
                <div style="color: #a1a1aa; font-size: 0.9rem; line-height: 1.6;">
                    {hook if hook else "AI-detected viral moment with high engagement potential."}
                </div>
            </div>
            ''', unsafe_allow_html=True)
        
        # Transcript Section
        st.markdown(f'''
        <div style="
            font-weight: 600;
            color: #a1a1aa;
            font-size: 0.8rem;
            margin-bottom: 8px;
        ">
            [{_format_timestamp(start_time)} - {_format_timestamp(end_time)}]
        </div>
        ''', unsafe_allow_html=True)
        
        # Transcript content
        transcript_text = clip.transcript if clip.transcript else (trigger if trigger else "Transcript content will appear here when available.")
        
        st.markdown(f'''
        <div style="
            background: rgba(24,24,27,0.6);
            border-radius: 10px;
            padding: 16px;
            max-height: 300px;
            overflow-y: auto;
            border: 1px solid rgba(63,63,70,0.3);
            font-size: 0.9rem;
            line-height: 1.7;
            color: #e4e4e7;
        ">
            {transcript_text}
        </div>
        ''', unsafe_allow_html=True)
        
        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        
        # === Action Buttons Panel ===
        st.markdown("<h4 style='margin: 0 0 12px 0;'>Actions</h4>", unsafe_allow_html=True)
        
        action_col1, action_col2 = st.columns(2)
        
        with action_col1:
            st.markdown('''
            <div style="
                background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
                padding: 10px 16px;
                border-radius: 8px;
                text-align: center;
                font-weight: 600;
                font-size: 0.9rem;
                cursor: pointer;
                margin-bottom: 8px;
            ">
                📤 Publish on Social
            </div>
            ''', unsafe_allow_html=True)
            
            st.markdown('''
            <div style="
                background: rgba(139, 92, 246, 0.2);
                border: 1px solid rgba(139, 92, 246, 0.4);
                padding: 10px 16px;
                border-radius: 8px;
                text-align: center;
                font-weight: 600;
                font-size: 0.9rem;
                color: #a78bfa;
                cursor: pointer;
            ">
                🎨 Export XML
            </div>
            ''', unsafe_allow_html=True)
        
        with action_col2:
            if st.button("📥 Download HD", key="detail_download", use_container_width=True, type="primary"):
                if on_export:
                    on_export(clip_id)
            
            # Edit mode toggle - now active!
            edit_key = f"edit_mode_{clip_id}"
            if edit_key not in st.session_state:
                st.session_state[edit_key] = False
            
            if st.button("✏️ Edit clip", key="detail_edit", use_container_width=True):
                st.session_state[edit_key] = not st.session_state[edit_key]
        
        # === Interactive Editor Panel ===
        if st.session_state.get(f"edit_mode_{clip_id}", False):
            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
            st.markdown("#### ✂️ Trim Clip")
            
            # Dual slider for start/end time adjustment
            video_duration = end_time  # Assume end_time is max possible
            
            col_start, col_end = st.columns(2)
            with col_start:
                new_start = st.number_input(
                    "Start (s)", 
                    min_value=0.0, 
                    max_value=float(end_time - 1), 
                    value=float(start_time),
                    step=0.5,
                    key=f"start_time_{clip_id}"
                )
            with col_end:
                new_end = st.number_input(
                    "End (s)", 
                    min_value=float(new_start + 1), 
                    max_value=float(video_duration + 30),  # Allow slight extension
                    value=float(end_time),
                    step=0.5,
                    key=f"end_time_{clip_id}"
                )
            
            # Visual duration indicator
            new_duration = new_end - new_start
            st.markdown(f"**Duration:** {new_duration:.1f}s")
            
            if st.button("🔄 Apply Changes", key=f"apply_edit_{clip_id}", use_container_width=True, type="primary"):
                # Store edited times in session for downstream processing
                st.session_state[f"edited_start_{clip_id}"] = new_start
                st.session_state[f"edited_end_{clip_id}"] = new_end
                st.toast(f"Clip times updated: {new_start:.1f}s - {new_end:.1f}s", icon="✅")
            
            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        
        # Pro features (visual only)
        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        
        pro_items = [
            ("🔥", "AI hook", "Pro"),
            ("🎞️", "Add B-Roll", "Pro"),
            ("📐", "9:16", "")
        ]
        
        for icon, label, badge in pro_items:
            badge_html = f'<span style="background: rgba(234,179,8,0.2); color: #facc15; padding: 2px 8px; border-radius: 4px; font-size: 0.7rem; font-weight: 600;">{badge}</span>' if badge else ''
            
            st.markdown(f'''
            <div style="
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 8px 12px;
                background: rgba(39,39,42,0.4);
                border-radius: 8px;
                margin-bottom: 6px;
                border: 1px solid rgba(63,63,70,0.3);
            ">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span>{icon}</span>
                    <span style="font-size: 0.9rem;">{label}</span>
                </div>
                {badge_html}
            </div>
            ''', unsafe_allow_html=True)
