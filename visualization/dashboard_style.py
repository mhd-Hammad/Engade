"""Dashboard styling constants and helpers for Engade Streamlit dashboard."""

# Color palette
COLORS = {
    "primary": "#2E86AB",
    "success": "#28A745",
    "warning": "#FFC107",
    "danger": "#DC3545",
    "info": "#17A2B8",
    "dark": "#343A40",
    "light": "#F8F9FA",
}

# State colors (for charts)
STATE_COLORS = {
    "attentive": "#28A745",
    "highly_engaged": "#1B7A34",
    "looking_down_notes": "#FFC107",
    "briefly_distracted": "#FD7E14",
    "distracted": "#DC3545",
    "looking_down_extended": "#E83E8C",
    "drowsy": "#6F42C1",
    "yawning": "#6C757D",
}

# Engagement level thresholds
ENGAGEMENT_LEVELS = {
    "EXCELLENT": {"min": 80, "color": "#28A745", "emoji": "🟢"},
    "GOOD": {"min": 60, "color": "#FFC107", "emoji": "🟡"},
    "DECLINING": {"min": 40, "color": "#FD7E14", "emoji": "🟠"},
    "LOW": {"min": 20, "color": "#DC3545", "emoji": "🔴"},
    "CRITICAL": {"min": 0, "color": "#6F42C1", "emoji": "⚫"},
}

# Custom CSS for Streamlit
CUSTOM_CSS = """
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: bold;
        color: #2E86AB;
        margin-bottom: 0.5rem;
    }
</style>
"""


def get_engagement_level(score):
    """Return (level_name, color, emoji) for a given engagement score."""
    for name, info in ENGAGEMENT_LEVELS.items():
        if score >= info["min"]:
            return name, info["color"], info["emoji"]
    return "CRITICAL", "#6F42C1", "⚫"


def get_state_color(state):
    """Return hex color for a given attention state."""
    return STATE_COLORS.get(state, "#6C757D")
