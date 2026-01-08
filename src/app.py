"""
AI Viral Clipper - Main Application V2
Premium Streamlit UI with glassmorphic Zinc/Slate design.
"""
import streamlit as st
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from shared import (
    settings, setup_logging, event_bus, EventType,
    clean_temp_directory, clean_output_directory, clean_logs_directory,
    get_temp_stats, get_output_stats, get_logs_stats, format_bytes
)
from domain import (
    ClipperError, InvalidURLError, AIError, 
    DownloadError, FFmpegError, TranscriptionError, DatabaseError
)
from application import pipeline_engine, data_service
from infrastructure import youtube_adapter, init_database, STYLE_TEMPLATES, gemini_adapter
from presentation import (
    PREMIUM_CSS,
    hero_section,
    metrics_row,
    clip_list,
    video_info_card,
    empty_state,
    caption_style_selector,
    get_aspect_ratio_dimensions,
    clip_grid,
    clip_detail_view
)


# === Page Config ===
st.set_page_config(
    page_title="AI Viral Clipper",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === Inject Premium CSS ===
st.markdown(PREMIUM_CSS, unsafe_allow_html=True)


# === Session State Initialization ===
def init_session_state():
    """Initialize all session state variables."""
    defaults = {
        "processing": False,
        "results": None,
        "error": None,
        "video_info": None,
        "video_path": None,  # Path to downloaded source video
        "clips": [],
        "clip_paths": [],    # Paths to generated clip files
        "selected_clip": None,
        "preview_mode": "source",  # "source" or "clips"
        "current_step": 0,
        "ai_configured": gemini_adapter.is_configured()
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


# === Callbacks ===
def on_preview_clip(clip_id: int):
    """Handle clip preview action."""
    st.session_state.selected_clip = clip_id
    # Switch to clips tab if possible (this requires JS or state trickery, 
    # but for now we basically just select it so the render loop picks it up)
    st.toast(f"Selected clip {clip_id}", icon="▶️")


def on_edit_clip(clip_id: int):
    """Handle clip edit action."""
    # Placeholder for Milestone 2 (UI Interaction)
    st.session_state.selected_clip = clip_id
    st.toast("Clip Editor coming in next update!", icon="🚧")


def on_export_clip(clip_id: int):
    """Handle clip export action."""
    import shutil
    
    # Find the clip path
    clip_index = -1
    for i, c in enumerate(st.session_state.clips):
        if c.id == clip_id:
            clip_index = i
            break
            
    if clip_index >= 0 and clip_index < len(st.session_state.clip_paths):
        src_path = Path(st.session_state.clip_paths[clip_index])
        if src_path.exists():
            # Create timestamped export filename
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"viral_clip_{timestamp}_{clip_id}.mp4"
            dest_path = settings.output_dir / filename
            
            try:
                settings.output_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_path, dest_path)
                st.toast(f"Exported to output/{filename}", icon="✅")
            except Exception as e:
                st.toast(f"Export failed: {e}", icon="❌")
        else:
            st.toast("Clip file not found!", icon="⚠️")
    else:
        st.toast("Clip not selected properly", icon="⚠️")


def on_select_clip(clip_id: int):
    """Handle clip selection from grid - navigate to detail view."""
    st.session_state.selected_clip = clip_id
    st.rerun()


def on_back_to_grid():
    """Handle back button - return to grid view."""
    st.session_state.selected_clip = None
    st.rerun()


# === Processing Logic ===
# === Processing Logic ===
def process_video(url: str, style: str = "modern_tiktok"):
    """Process video through the 8-step pipeline using VideoService."""
    # CONN-002 FIX: Early exit if already processing (frontend debounce)
    if st.session_state.get("processing", False):
        st.toast("Already processing, please wait...", icon="⏳")
        return
    
    st.session_state.error = None
    st.session_state.results = None
    st.session_state.processing = True
    
    # We use a status container to simulate progress updates since the service is sync for now
    with st.status("🚀 Initializing Viral Engine...", expanded=True) as status:
        try:
            # Update UI to show we started
            st.write("🔌 **Step 1:** Ingesting video...")
            st.write("🧠 **Step 2:** Analyzing content...")
            st.write("✂️ **Step 3:** Generating viral clips...")
            
            # Delegate to Service Layer
            from application.services import video_service
            
            # This call blocks until completion (or error)
            # Future improvement: Use async/events for granular UI updates
            results = video_service.process_video_pipeline(url, style=style)
            
            if results.get("error"):
                raise Exception(results["error"])
            
            # CONN-004 FIX: Use .get() with defaults for all dictionary access
            video_info = results.get("video_info") or {}
            st.session_state.video_info = video_info
            st.session_state.clips = results.get("clips", [])
            st.session_state.clip_paths = results.get("clip_paths", [])
            st.session_state.results = True
            
            # Safe nested access for video path
            if video_info.get("path"):
                st.session_state.video_path = video_info["path"]

            status.update(label="✅ Processing Complete!", state="complete", expanded=False)
        
        # CONN-001 FIX: Expanded exception handling for all domain exception types
        except InvalidURLError as e:
            status.update(label="❌ Invalid URL", state="error")
            st.session_state.error = e.user_message
            st.session_state.results = None
        
        except DownloadError as e:
            status.update(label="❌ Download Failed", state="error")
            st.session_state.error = f"Video unavailable: {e.user_message}"
            st.session_state.results = None
        
        except AIError as e:
            status.update(label="⚠️ AI Service Busy", state="error")
            st.session_state.error = f"AI analysis unavailable: {e.user_message}"
            st.session_state.results = None
        
        except FFmpegError as e:
            status.update(label="❌ Processing Error", state="error")
            st.session_state.error = f"Video processing failed: {e.user_message}"
            st.session_state.results = None
        
        except TranscriptionError as e:
            status.update(label="❌ Transcription Failed", state="error")
            st.session_state.error = f"Could not transcribe audio: {e.user_message}"
            st.session_state.results = None
        
        except DatabaseError as e:
            status.update(label="❌ Storage Error", state="error")
            st.session_state.error = "Failed to save results. Please try again."
            st.session_state.results = None
            
        except ClipperError as e:
            # Catch-all for any other domain-level errors
            status.update(label="❌ Processing Failed", state="error")
            st.session_state.error = e.user_message
            st.session_state.results = None
            
        except Exception as e:
            from shared import logger
            logger.exception("Unexpected pipeline crash")
            status.update(label="🚨 System Error", state="error")
            st.session_state.error = "An unexpected error occurred. Please try again later."
            st.session_state.results = None
    
    st.session_state.processing = False




# === Main UI ===
def main():
    """Main application entry point."""
    
    # Hero section
    hero_section()
    
    # URL input section
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        url = st.text_input(
            "YouTube URL",
            placeholder="Paste a YouTube URL here...",
            label_visibility="collapsed",
            key="url_input"
        )
    
    # Caption style selector (collapsed by default for streamlined UX)
    # Smart defaults: modern_tiktok style, 9:16 aspect ratio
    selected_style = "modern_tiktok"
    selected_aspect = "9:16"
    
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        with st.expander("🎨 Customize Style & Format (Optional)", expanded=False):
            selected_style, selected_aspect = caption_style_selector(
                default_style="modern_tiktok",
                default_aspect_ratio="9:16"
            )
    
    # Store aspect ratio dimensions in session
    width, height = get_aspect_ratio_dimensions(selected_aspect)
    st.session_state.aspect_width = width
    st.session_state.aspect_height = height
    
    # Generate button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(
            "✨ GENERATE VIRAL CLIPS",
            use_container_width=True,
            type="primary",
            disabled=st.session_state.processing
        ):
            if url:
                process_video(url, style=selected_style)
            else:
                st.toast("Please paste a YouTube URL first", icon="⚠️")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Show error if any
    if st.session_state.error:
        st.error(f"⚠️ {st.session_state.error}")
    
    # Show results or empty state
    if st.session_state.results and st.session_state.clips:
        render_results()
    else:
        render_empty_state()


def render_results():
    """Render processing results - Grid View or Detail View."""
    from pathlib import Path
    
    video = st.session_state.video_info
    clips = st.session_state.clips
    selected_clip_id = st.session_state.selected_clip
    
    # === Detail View Mode ===
    if selected_clip_id is not None:
        # Find the selected clip
        selected_clip = None
        for c in clips:
            if c.id == selected_clip_id:
                selected_clip = c
                break
        
        if selected_clip:
            clip_detail_view(
                clip=selected_clip,
                transcript_segments=None,  # TODO: Add transcript support
                on_back=on_back_to_grid,
                on_export=on_export_clip,
                on_edit=on_edit_clip
            )
            return
    
    # === Grid View Mode (Default) ===
    
    # Metrics row
    avg_score = sum(c.viral_score for c in clips) / len(clips) if clips else 0
    metrics_row(
        quality="1080p",
        clips_count=len(clips),
        avg_score=avg_score,
        status="Complete"
    )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Source video info (compact)
    if video:
        col_info, col_spacer = st.columns([2, 3])
        with col_info:
            video_info_card(
                title=video["title"],
                channel=video["channel"],
                duration=video["duration"]
            )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Clip Grid
    clip_grid(
        clips=clips,
        columns=3,
        on_select=on_select_clip
    )


def render_empty_state():
    """Render empty state when no results."""
    
    # Show AI status
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.session_state.ai_configured:
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 20px; margin-bottom: 20px;">
                <span style="color: #4ade80;">🟢</span> 
                <strong>Gemini AI Connected</strong> — Ready for viral analysis
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 20px; margin-bottom: 20px; border-color: rgba(234, 179, 8, 0.3);">
                <span style="color: #facc15;">🟡</span> 
                <strong>Demo Mode</strong> — Add GEMINI_API_KEY to .env for real AI
            </div>
            """, unsafe_allow_html=True)
    
    # Empty state
    empty_state(
        title="Ready to Create Viral Clips",
        description="Paste a YouTube URL above to analyze for viral segments using AI. The 8-step engine will automatically cut, crop, and style your clips for TikTok, Reels, and Shorts."
    )
    
    # Feature highlights
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    features = [
        ("🧠", "AI-Powered Analysis", "Gemini 3.0 Flash identifies viral moments"),
        ("🎨", "10 Caption Styles", "Karaoke, Popline, Mozi & more"),
        ("📱", "Social-Ready Output", "9:16, 16:9, 1:1, 4:5 formats")
    ]
    
    for col, (icon, title, desc) in zip([col1, col2, col3], features):
        with col:
            st.markdown(f"""
            <div class="glass-card" style="text-align: center; padding: 24px;">
                <div style="font-size: 36px; margin-bottom: 12px;">{icon}</div>
                <div style="font-weight: 600; margin-bottom: 8px;">{title}</div>
                <div style="color: #71717a; font-size: 0.9rem;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)


def render_sidebar():
    """Render sidebar with maintenance tools and version info."""
    with st.sidebar:
        # Maintenance Tools
        st.header("Filesystem Utilities")
        
        # Temp Cache
        t_count, t_size = get_temp_stats()
        if st.button(f"🗑️ Clear Temp ({format_bytes(t_size)})", use_container_width=True, help="Clean local temp directory"):
            count, freed = clean_temp_directory()
            st.toast(f"Cleaned {count} files ({format_bytes(freed)})", icon="🧹")
            st.rerun()

        # Output Cache
        o_count, o_size = get_output_stats()
        if st.button(f"📦 Clear Output ({format_bytes(o_size)})", use_container_width=True, help="Clean generated clips"):
            count, freed = clean_output_directory()
            st.toast(f"Cleaned {count} files ({format_bytes(freed)})", icon="🧹")
            st.rerun()
            
        # Logs Cache
        l_count, l_size = get_logs_stats()
        if st.button(f"📝 Clear Logs ({format_bytes(l_size)})", use_container_width=True, help="Clean log files"):
            count, freed = clean_logs_directory()
            st.toast(f"Cleaned {count} files ({format_bytes(freed)})", icon="🧹")
            st.rerun()

        # Spacer to push footer to bottom
        st.markdown("<div style='flex-grow: 1; min-height: 20vh;'></div>", unsafe_allow_html=True)
        
        # Footer with version info
        st.markdown("---")
        st.markdown(f"""
        <div style="color: #52525b; font-size: 0.75rem; text-align: center;">
            <strong>AI Viral Clipper</strong> v2.1.0<br>
            Python {sys.version_info.major}.{sys.version_info.minor}
        </div>
        """, unsafe_allow_html=True)


# === Entry Point ===
if __name__ == "__main__":
    from shared import run_scheduled_cleanup
    
    setup_logging()
    settings.ensure_dirs()
    init_database()
    
    # Automated cleanup on startup (Temp: 24h, Logs: 24h, Output: 72h)
    run_scheduled_cleanup()
    
    render_sidebar()
    main()

