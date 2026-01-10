"""
AI Viral Clipper - Premium CSS Styles
Glassmorphic Zinc/Slate design system for Streamlit.
"""

PREMIUM_CSS = """
<style>
    /* === Base Theme (Zinc-950 Dark) === */
    .stApp {
        background: linear-gradient(135deg, #09090b 0%, #18181b 100%);
        color: #fafafa;
    }
    
    /* === Sidebar Dark Theme === */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f10 0%, #18181b 100%) !important;
        border-right: 1px solid #27272a !important;
    }
    
    [data-testid="stSidebar"] > div:first-child {
        background: transparent !important;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #fafafa !important;
    }
    
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {
        color: #fafafa !important;
    }
    
    /* === Header/Toolbar Dark Theme === */
    [data-testid="stHeader"] {
        background: rgba(9, 9, 11, 0.95) !important;
        backdrop-filter: blur(10px) !important;
    }
    
    [data-testid="stToolbar"] {
        background: transparent !important;
    }
    
    /* === Tooltip Dark Theme === */
    [data-testid="stTooltipIcon"] {
        color: #71717a !important;
    }
    
    /* === Typography === */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    
    .gradient-text {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 50%, #d946ef 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 800;
    }
    
    .gradient-text-gold {
        background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* === Glassmorphic Panels === */
    .glass-panel {
        background: rgba(39, 39, 42, 0.6);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(63, 63, 70, 0.5);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    }
    
    .glass-card {
        background: rgba(39, 39, 42, 0.4);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(63, 63, 70, 0.3);
        border-radius: 12px;
        padding: 16px;
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        background: rgba(39, 39, 42, 0.6);
        border-color: rgba(139, 92, 246, 0.5);
        transform: translateY(-2px);
    }
    
    /* === Input Styling === */
    .stTextInput > div > div > input {
        background-color: rgba(24, 24, 27, 0.8) !important;
        border: 1px solid #3f3f46 !important;
        color: #fafafa !important;
        border-radius: 12px !important;
        padding: 14px 18px !important;
        font-size: 16px !important;
        transition: all 0.2s ease !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #8b5cf6 !important;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #71717a !important;
    }
    
    /* === Button Styling === */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 15px !important;
        padding: 12px 24px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 14px rgba(139, 92, 246, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(139, 92, 246, 0.4) !important;
    }
    
    .stButton > button:active {
        transform: translateY(0) !important;
    }
    
    /* Secondary button style */
    .stButton > button[kind="secondary"] {
        background: rgba(39, 39, 42, 0.6) !important;
        border: 1px solid #3f3f46 !important;
        box-shadow: none !important;
    }
    
    /* === Clip Cards === */
    .clip-card {
        background: rgba(39, 39, 42, 0.5);
        backdrop-filter: blur(8px);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
        border-left: 4px solid #3b82f6;
        transition: all 0.3s ease;
    }
    
    .clip-card:hover {
        background: rgba(39, 39, 42, 0.7);
        transform: translateX(4px);
    }
    
    .clip-card.viral {
        border-left-color: #22c55e;
        box-shadow: 0 0 20px rgba(34, 197, 94, 0.1);
    }
    
    .clip-card.mid {
        border-left-color: #eab308;
    }
    
    .clip-card.low {
        border-left-color: #ef4444;
    }
    
    /* === Score Badges === */
    .score-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 700;
    }
    
    .score-badge.viral {
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.3);
    }
    
    .score-badge.mid {
        background: rgba(234, 179, 8, 0.15);
        color: #facc15;
        border: 1px solid rgba(234, 179, 8, 0.3);
    }
    
    .score-badge.low {
        background: rgba(239, 68, 68, 0.15);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }
    
    /* === Metrics Cards === */
    .metric-card {
        background: rgba(39, 39, 42, 0.4);
        border: 1px solid rgba(63, 63, 70, 0.3);
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
    }
    
    .metric-value {
        font-size: 32px;
        font-weight: 800;
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        font-size: 13px;
        color: #a1a1aa;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 4px;
    }
    
    /* === Progress Bar === */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #3b82f6, #8b5cf6) !important;
        border-radius: 10px !important;
    }
    
    .stProgress > div > div {
        background: rgba(39, 39, 42, 0.6) !important;
        border-radius: 10px !important;
    }
    
    /* === Tabs === */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(39, 39, 42, 0.4);
        border-radius: 10px;
        color: #a1a1aa;
        border: 1px solid transparent;
        padding: 10px 20px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        color: white;
    }
    
    /* === Expander === */
    .streamlit-expanderHeader {
        background: rgba(39, 39, 42, 0.4) !important;
        border-radius: 10px !important;
    }
    
    /* === Data Editor === */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }
    
    /* === Video Player === */
    .stVideo {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    }
    
    /* === Animations === */
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 20px rgba(139, 92, 246, 0.3); }
        50% { box-shadow: 0 0 40px rgba(139, 92, 246, 0.5); }
    }
    
    .pulse-glow {
        animation: pulse-glow 2s ease-in-out infinite;
    }
    
    @keyframes fade-in-up {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .fade-in {
        animation: fade-in-up 0.5s ease-out;
    }
    
    /* === Hide Streamlit Defaults === */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    /* header { visibility: hidden; } */
    
    /* === Scrollbar === */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #18181b;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #3f3f46;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #52525b;
    }
    
    /* === Caption Style Selector Enhancements === */
    .caption-selector-container {
        background: rgba(20, 20, 20, 0.95);
        border-radius: 16px;
        padding: 24px;
        margin: 20px 0;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Make selection buttons more subtle */
    .caption-selector-container .stButton > button {
        background: rgba(40, 40, 40, 0.6) !important;
        border: 1px solid rgba(80, 80, 80, 0.4) !important;
        font-size: 11px !important;
        padding: 6px 12px !important;
        color: #888 !important;
        box-shadow: none !important;
    }
    
    .caption-selector-container .stButton > button:hover {
        background: rgba(60, 60, 60, 0.8) !important;
        color: #fff !important;
        transform: none !important;
    }
    
    .caption-selector-container .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #00FF88 0%, #00CC6A 100%) !important;
        color: #000 !important;
        border: none !important;
    }
    
    /* Style the aspect ratio dropdown */
    .caption-selector-container .stSelectbox > div > div {
        background: rgba(40, 40, 40, 0.8) !important;
        border: 1px solid #444 !important;
    }
</style>
"""


def get_score_badge(score: int) -> str:
    """Generate HTML for a score badge."""
    if score >= 85:
        level = "viral"
        icon = "🔥"
    elif score >= 70:
        level = "mid"
        icon = "⚡"
    else:
        level = "low"
        icon = "📊"
    
    return f'<span class="score-badge {level}">{icon} {score}</span>'


def get_clip_card_class(score: int) -> str:
    """Get clip card CSS class based on score."""
    if score >= 85:
        return "clip-card viral"
    elif score >= 70:
        return "clip-card mid"
    return "clip-card low"


def metric_card(value: str, label: str) -> str:
    """Generate HTML for a metric card."""
    return f'''
    <div class="metric-card">
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    '''
