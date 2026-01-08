"""
AI Viral Clipper - Caption Style Selector Component
Premium card-based caption style picker with visual previews.
Simplified version to avoid HTML rendering issues.
"""
import streamlit as st
from typing import Optional, Dict, Any, Tuple

# Style metadata with preview colors and descriptions
STYLE_METADATA: Dict[str, Dict[str, Any]] = {
    "karaoke": {
        "name": "Karaoke",
        "primary_color": "#FFFFFF",
        "secondary_color": "#FFFF00",
        "is_new": False,
        "description": "Word-by-word highlight"
    },
    "deep_diver": {
        "name": "Deep Diver",
        "primary_color": "#000000",
        "secondary_color": "#90EE90",
        "box_bg": "#90EE90",
        "is_new": False,
        "description": "Green highlight box"
    },
    "pod_p": {
        "name": "Pod P",
        "primary_color": "#8A2BE2",
        "secondary_color": "#9932CC",
        "is_new": False,
        "description": "Purple gradient"
    },
    "popline": {
        "name": "Popline",
        "primary_color": "#FFFFFF",
        "secondary_color": "#00FFFF",
        "is_new": False,
        "description": "Dual-color bordered"
    },
    "seamless_bounce": {
        "name": "Seamless Bounce",
        "primary_color": "#FFA500",
        "secondary_color": "#FFFF00",
        "is_new": True,
        "description": "Orange bounce effect"
    },
    "beasty": {
        "name": "Beasty",
        "primary_color": "#FFFFFF",
        "secondary_color": "#FFFFFF",
        "is_new": False,
        "description": "Simple minimal"
    },
    "youshaei": {
        "name": "Youshaei",
        "primary_color": "#FFFFFF",
        "secondary_color": "#FFFFFF",
        "is_new": False,
        "description": "Professional outline"
    },
    "mozi": {
        "name": "Mozi",
        "primary_color": "#FFFFFF",
        "secondary_color": "#00FF00",
        "is_new": False,
        "description": "White/green bold"
    },
    "glitch_infinite": {
        "name": "Glitch Infinite",
        "primary_color": "#FFA500",
        "secondary_color": "#FFFF00",
        "is_new": True,
        "description": "Glitch effect"
    },
    "baby_earthquake": {
        "name": "Baby Earthquake",
        "primary_color": "#FFFF00",
        "secondary_color": "#FFFF00",
        "is_new": True,
        "description": "Handwritten style"
    }
}

# Aspect ratio options
ASPECT_RATIOS = {
    "9:16": {"width": 1080, "height": 1920, "label": "9:16 (TikTok/Reels)"},
    "16:9": {"width": 1920, "height": 1080, "label": "16:9 (YouTube)"},
    "1:1": {"width": 1080, "height": 1080, "label": "1:1 (Instagram)"},
    "4:5": {"width": 1080, "height": 1350, "label": "4:5 (Instagram)"}
}


def caption_style_selector(
    default_style: str = "karaoke",
    default_aspect_ratio: str = "9:16"
) -> Tuple[str, str]:
    """
    Render a premium caption style selector with visual preview cards.
    
    Args:
        default_style: Default selected style key
        default_aspect_ratio: Default aspect ratio
        
    Returns:
        Tuple of (selected_style, selected_aspect_ratio)
    """
    # Initialize session state
    if "selected_caption_style" not in st.session_state:
        st.session_state.selected_caption_style = default_style
    if "selected_aspect_ratio" not in st.session_state:
        st.session_state.selected_aspect_ratio = default_aspect_ratio
    
    # Inject CSS for the selector
    st.markdown("""
    <style>
        .style-container {
            background: rgba(20, 20, 20, 0.95);
            border-radius: 16px;
            padding: 20px;
            margin: 16px 0;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }
        .style-tabs {
            display: flex;
            gap: 24px;
            margin-bottom: 20px;
            border-bottom: 1px solid #333;
            padding-bottom: 12px;
        }
        .style-tab {
            color: #888;
            font-size: 15px;
            font-weight: 500;
        }
        .style-tab.active {
            color: #fff;
        }
        .style-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 16px;
        }
        .style-label {
            color: #888;
            font-size: 14px;
        }
        .nav-btns {
            display: flex;
            gap: 8px;
        }
        .nav-btn {
            width: 28px;
            height: 28px;
            border-radius: 6px;
            background: rgba(60, 60, 60, 0.6);
            border: 1px solid #444;
            color: #888;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Container with tabs
    st.markdown("""
    <div class="style-container">
        <div class="style-tabs">
            <span class="style-tab active">Quick presets</span>
            <span class="style-tab">My templates</span>
        </div>
        <div class="style-header">
            <span class="style-label">Caption</span>
            <div class="nav-btns">
                <div class="nav-btn">←</div>
                <div class="nav-btn">→</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Get styles list
    styles = list(STYLE_METADATA.keys())
    
    # Row 1: First 5 styles
    cols1 = st.columns(5)
    for i, col in enumerate(cols1):
        if i < 5 and i < len(styles):
            style_key = styles[i]
            meta = STYLE_METADATA[style_key]
            is_selected = st.session_state.selected_caption_style == style_key
            
            with col:
                # Create a styled card using markdown
                border_color = "#00FF88" if is_selected else "#333"
                box_shadow = "0 0 15px rgba(0, 255, 136, 0.3)" if is_selected else "none"
                new_badge = "🆕 " if meta.get("is_new", False) else ""
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #252525 0%, #1a1a1a 100%);
                    border: 2px solid {border_color};
                    border-radius: 12px;
                    padding: 16px 8px;
                    text-align: center;
                    box-shadow: {box_shadow};
                    min-height: 80px;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                    align-items: center;
                ">
                    <div style="
                        font-weight: bold;
                        font-size: 13px;
                        color: {meta['primary_color']};
                        text-shadow: 1px 1px 2px #000;
                        margin-bottom: 4px;
                    ">TO GET</div>
                    <div style="
                        font-weight: bold;
                        font-size: 13px;
                        color: {meta['secondary_color']};
                        text-shadow: 1px 1px 2px #000;
                    ">STARTED</div>
                    <div style="color: #666; font-size: 10px; margin-top: 8px;">
                        {new_badge}{meta['name']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Button for selection
                btn_type = "primary" if is_selected else "secondary"
                if st.button(f"Select {meta['name']}", key=f"btn_{style_key}", use_container_width=True, type=btn_type):
                    st.session_state.selected_caption_style = style_key
                    st.rerun()
    
    # Row 2: Next 5 styles
    cols2 = st.columns(5)
    for i, col in enumerate(cols2):
        idx = i + 5
        if idx < len(styles):
            style_key = styles[idx]
            meta = STYLE_METADATA[style_key]
            is_selected = st.session_state.selected_caption_style == style_key
            
            with col:
                border_color = "#00FF88" if is_selected else "#333"
                box_shadow = "0 0 15px rgba(0, 255, 136, 0.3)" if is_selected else "none"
                new_badge = "🆕 " if meta.get("is_new", False) else ""
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(135deg, #252525 0%, #1a1a1a 100%);
                    border: 2px solid {border_color};
                    border-radius: 12px;
                    padding: 16px 8px;
                    text-align: center;
                    box-shadow: {box_shadow};
                    min-height: 80px;
                    display: flex;
                    flex-direction: column;
                    justify-content: center;
                    align-items: center;
                ">
                    <div style="
                        font-weight: bold;
                        font-size: 13px;
                        color: {meta['primary_color']};
                        text-shadow: 1px 1px 2px #000;
                        margin-bottom: 4px;
                    ">TO GET</div>
                    <div style="
                        font-weight: bold;
                        font-size: 13px;
                        color: {meta['secondary_color']};
                        text-shadow: 1px 1px 2px #000;
                    ">STARTED</div>
                    <div style="color: #666; font-size: 10px; margin-top: 8px;">
                        {new_badge}{meta['name']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                btn_type = "primary" if is_selected else "secondary"
                if st.button(f"Select {meta['name']}", key=f"btn_{style_key}", use_container_width=True, type=btn_type):
                    st.session_state.selected_caption_style = style_key
                    st.rerun()
    
    # Aspect ratio selector
    st.markdown("---")
    col_label, col_select, col_spacer = st.columns([1, 1, 3])
    
    with col_label:
        st.markdown("**Choose aspect ratio**")
    
    with col_select:
        aspect_options = list(ASPECT_RATIOS.keys())
        selected_aspect = st.selectbox(
            "Aspect Ratio",
            options=aspect_options,
            index=aspect_options.index(st.session_state.selected_aspect_ratio),
            label_visibility="collapsed",
            key="aspect_ratio_select"
        )
        st.session_state.selected_aspect_ratio = selected_aspect
    
    return st.session_state.selected_caption_style, st.session_state.selected_aspect_ratio


def get_style_display_name(style_key: str) -> str:
    """Get the display name for a style key."""
    return STYLE_METADATA.get(style_key, {}).get("name", style_key.replace("_", " ").title())


def get_aspect_ratio_dimensions(aspect_key: str) -> Tuple[int, int]:
    """Get width and height for an aspect ratio key."""
    ratio = ASPECT_RATIOS.get(aspect_key, ASPECT_RATIOS["9:16"])
    return ratio["width"], ratio["height"]
