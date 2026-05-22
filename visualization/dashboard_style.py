"""Engade Design System — Light Theme for Streamlit Dashboard."""

# =============================================================
# COLOR PALETTE (Light Mode from Engade Design System)
# =============================================================

COLORS = {
    # Primary (Indigo-Blue)
    "primary": "#4F46E5",
    "primary_light": "#3B82F6",
    "primary_dark": "#3730A3",
    "primary_lighter": "#6366F1",
    "primary_lightest": "#E0E7FF",

    # Success (Teal/Green)
    "success": "#10B981",
    "success_dark": "#059669",
    "success_light": "#A7F3D0",
    "success_lighter": "#D1FAE5",

    # Warning (Amber)
    "warning": "#F59E0B",
    "warning_dark": "#D97706",
    "warning_light": "#FCD34D",
    "warning_lighter": "#FEF3C7",

    # Danger (Red)
    "danger": "#EF4444",
    "danger_dark": "#DC2626",
    "danger_light": "#FCA5A5",
    "danger_lighter": "#FEE2E2",

    # Backgrounds (Light)
    "bg_primary": "#FFFFFF",
    "bg_secondary": "#F9FAFB",
    "bg_tertiary": "#F3F4F6",

    # Text
    "text_primary": "#1F2937",
    "text_secondary": "#6B7280",
    "text_tertiary": "#9CA3AF",

    # Borders
    "border_subtle": "#E5E7EB",
    "border_default": "#D1D5DB",
    "border_strong": "#9CA3AF",
}

# State colors (for charts)
STATE_COLORS = {
    "attentive": "#10B981",
    "highly_engaged": "#059669",
    "looking_down_notes": "#F59E0B",
    "briefly_distracted": "#F97316",
    "distracted": "#EF4444",
    "looking_down_extended": "#EC4899",
    "drowsy": "#8B5CF6",
    "yawning": "#6B7280",
}

# Engagement level thresholds
ENGAGEMENT_LEVELS = {
    "EXCELLENT": {"min": 80, "color": "#10B981", "emoji": "🟢"},
    "GOOD": {"min": 60, "color": "#F59E0B", "emoji": "🟡"},
    "DECLINING": {"min": 40, "color": "#F97316", "emoji": "🟠"},
    "LOW": {"min": 20, "color": "#EF4444", "emoji": "🔴"},
    "CRITICAL": {"min": 0, "color": "#8B5CF6", "emoji": "⚫"},
}

# Chart colors for matplotlib (dark purple chart backgrounds on light page)
CHART_COLORS = {
    "bg": "#1A1035",
    "surface": "#1A1035",
    "grid": "#2D1B69",
    "text": "#FFFFFF",
    "text_muted": "#A78BFA",
    "accent": "#4F46E5",
    "line_primary": "#10B981",
    "line_secondary": "#3B82F6",
    "threshold_good": "#F59E0B",
    "threshold_bad": "#EF4444",
}

# =============================================================
# CUSTOM CSS (Light Theme)
# =============================================================
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: #1A1035;
        border: 1px solid #2D1B69;
        border-radius: 12px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }

    [data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
        color: #FFFFFF !important;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #A78BFA !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #F3F4F6;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 600;
        font-size: 14px;
        color: #4B5563;
    }

    .stTabs [aria-selected="true"] {
        background-color: #4F46E5 !important;
        color: white !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #EEF2FF 0%, #E0E7FF 50%, #EEF2FF 100%);
        border-right: 1px solid #C7D2FE;
    }

    [data-testid="stSidebar"] .stRadio > label {
        color: #374151 !important;
        font-weight: 500;
    }

    [data-testid="stSidebar"] .stRadio > div > label > div > p {
        color: #1F2937 !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: #FEE2E2 !important;
        color: #DC2626 !important;
        border: 1px solid #FECACA !important;
        border-radius: 8px;
        font-weight: 600;
        font-size: 13px;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #FCA5A5 !important;
        color: #991B1B !important;
    }

    /* Buttons */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4F46E5, #3B82F6);
        border: none;
        border-radius: 8px;
        font-weight: 600;
        font-size: 15px;
        color: white;
        letter-spacing: 0.02em;
        padding: 0.6rem 1.5rem;
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #3730A3, #1E40AF);
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
    }

    .stButton > button[kind="secondary"] {
        background-color: #FFFFFF;
        border: 1px solid #C7D2FE;
        border-radius: 8px;
        font-weight: 600;
        font-size: 15px;
        color: #374151;
    }

    /* Input fields */
    .stTextInput > div > div > input {
        background-color: #FFFFFF;
        border: 1px solid #C7D2FE;
        border-radius: 8px;
        font-size: 16px;
        color: #1F2937;
        padding: 10px 12px;
    }

    .stTextInput > div > div > input:focus {
        border-color: #4F46E5;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1);
    }

    /* Selectbox styling */
    .stSelectbox [data-baseweb="select"] {
        border-color: #C7D2FE;
        border-radius: 8px;
    }

    .stSelectbox [data-baseweb="select"] > div {
        color: #1F2937 !important;
        font-size: 16px;
    }

    /* Form labels */
    .stTextInput > label, .stSelectbox > label {
        font-size: 16px !important;
        font-weight: 500 !important;
        color: #374151 !important;
        margin-bottom: 4px !important;
    }

    /* Subheaders */
    .stSubheader, h3 {
        font-size: 1.2rem !important;
        color: #1F2937 !important;
    }

    /* Divider */
    hr {
        border-color: #E5E7EB;
    }

    /* Alert boxes */
    .stSuccess {
        background: linear-gradient(90deg, rgba(16,185,129,0.08), transparent);
        border-left: 4px solid #10B981;
        border-radius: 4px;
    }

    .stWarning {
        background: linear-gradient(90deg, rgba(245,158,11,0.08), transparent);
        border-left: 4px solid #F59E0B;
        border-radius: 4px;
    }

    .stError {
        background: linear-gradient(90deg, rgba(239,68,68,0.08), transparent);
        border-left: 4px solid #EF4444;
        border-radius: 4px;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {display: none !important;}
</style>
"""


# =============================================================
# HELPER FUNCTIONS
# =============================================================
def get_engagement_level(score):
    """Return (level_name, color, emoji) for a given engagement score."""
    for name, info in ENGAGEMENT_LEVELS.items():
        if score >= info["min"]:
            return name, info["color"], info["emoji"]
    return "CRITICAL", "#8B5CF6", "⚫"


def get_state_color(state):
    """Return hex color for a given attention state."""
    return STATE_COLORS.get(state, "#6B7280")
