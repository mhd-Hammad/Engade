"""
Engade — Post-Session Analytics Dashboard (Streamlit).

Run with: streamlit run visualization/dashboard.py
"""

import os
import glob

import streamlit as st
import pandas as pd

# Find project root
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SESSIONS_DIR = os.path.join(_PROJECT_ROOT, "data", "sessions")


# --- Page Config ---
st.set_page_config(
    page_title="Engade — Classroom Analytics",
    page_icon="📊",
    layout="wide",
)


def load_sessions():
    """Find all session CSV files."""
    pattern = os.path.join(_SESSIONS_DIR, "session_*.csv")
    files = sorted(glob.glob(pattern), reverse=True)
    return files


def load_session_data(csv_path):
    """Load and prepare session DataFrame."""
    df = pd.read_csv(csv_path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    start_time = df["timestamp"].iloc[0]
    df["minutes"] = (df["timestamp"] - start_time).dt.total_seconds() / 60
    return df


# --- Sidebar: Session Selector ---
st.sidebar.title("📊 Engade")
st.sidebar.markdown("*Classroom Engagement Analytics*")
st.sidebar.markdown("---")

sessions = load_sessions()

if not sessions:
    st.error("No session data found! Run a session first with `python main.py`")
    st.stop()

# Session dropdown
session_names = [os.path.basename(f).replace("session_", "").replace(".csv", "") for f in sessions]
selected_idx = st.sidebar.selectbox(
    "Select Session",
    range(len(sessions)),
    format_func=lambda i: session_names[i],
)

csv_path = sessions[selected_idx]
df = load_session_data(csv_path)

# Session info
duration_min = df["minutes"].iloc[-1] if len(df) > 1 else 0
st.sidebar.markdown(f"**Duration:** {duration_min:.1f} min")
st.sidebar.markdown(f"**Data points:** {len(df)}")
st.sidebar.markdown(f"**Avg faces:** {df['total_faces'].mean():.1f}")

# --- Page Navigation ---
page = st.sidebar.radio(
    "Page",
    ["Overview", "Engagement Timeline", "State Distribution",
     "Fatigue Analysis", "Interval Breakdown", "Half-Session Comparison"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("*Engade v1.0*")


# === PAGE 1: OVERVIEW ===
if page == "Overview":
    st.title("Session Overview")

    # Metric cards
    col1, col2, col3, col4 = st.columns(4)

    avg_engagement = df["engagement_score"].mean()
    peak_engagement = df["engagement_score"].max()
    lowest_engagement = df["engagement_score"].min()
    avg_faces = df["total_faces"].mean()

    col1.metric("Overall Engagement", f"{avg_engagement:.0f}%")
    col2.metric("Peak", f"{peak_engagement:.0f}%")
    col3.metric("Lowest", f"{lowest_engagement:.0f}%")
    col4.metric("Avg Students", f"{avg_faces:.1f}")

    st.markdown("---")

    # Key stats
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Session Details")
        st.write(f"**Start:** {df['timestamp'].iloc[0].strftime('%Y-%m-%d %H:%M')}")
        st.write(f"**Duration:** {duration_min:.1f} minutes")
        st.write(f"**Intervals logged:** {len(df)}")

        peak_time = df.loc[df["engagement_score"].idxmax(), "minutes"]
        low_time = df.loc[df["engagement_score"].idxmin(), "minutes"]
        st.write(f"**Peak at:** {peak_time:.1f} min")
        st.write(f"**Lowest at:** {low_time:.1f} min")

    with col_b:
        st.subheader("Engagement Distribution")
        st.bar_chart(df.set_index("minutes")["engagement_score"])


# === PAGE 2: ENGAGEMENT TIMELINE ===
elif page == "Engagement Timeline":
    st.title("Engagement Over Time")

    st.line_chart(
        df.set_index("minutes")["engagement_score"],
        use_container_width=True,
    )

    # Zones info
    high_time = len(df[df["engagement_score"] >= 70]) * 0.5  # Each row = 30 sec
    low_time = len(df[df["engagement_score"] < 40]) * 0.5

    col1, col2 = st.columns(2)
    col1.metric("Time above 70%", f"{high_time:.1f} min", delta="Good")
    col2.metric("Time below 40%", f"{low_time:.1f} min", delta="Needs attention", delta_color="inverse")


# === PAGE 3: STATE DISTRIBUTION ===
elif page == "State Distribution":
    st.title("State Distribution")

    state_cols = [
        "attentive", "highly_engaged", "briefly_distracted",
        "distracted", "looking_down_notes", "looking_down_extended",
        "drowsy", "yawning"
    ]

    existing = [c for c in state_cols if c in df.columns]
    totals = df[existing].sum()
    totals = totals[totals > 0]

    if not totals.empty:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Total Frame Counts")
            st.bar_chart(totals)

        with col2:
            st.subheader("Percentage Breakdown")
            percentages = (totals / totals.sum() * 100).round(1)
            st.dataframe(percentages.rename("Percentage (%)"))


# === PAGE 4: FATIGUE ANALYSIS ===
elif page == "Fatigue Analysis":
    st.title("Fatigue Indicator (Blink Rate)")

    if df["blink_rate"].sum() > 0:
        st.line_chart(df.set_index("minutes")["blink_rate"])
        st.markdown("🔴 **Threshold:** 25 blinks/min indicates fatigue building")
    else:
        st.info("Blink rate data not available for this session. "
                "This feature requires the Fatigue Predictor (Phase 6).")


# === PAGE 5: INTERVAL BREAKDOWN ===
elif page == "Interval Breakdown":
    st.title("Interval Breakdown")

    # Create display table
    display_df = df[["timestamp", "total_faces", "engagement_score",
                     "attentive", "distracted", "drowsy", "collective_event"]].copy()
    display_df["timestamp"] = display_df["timestamp"].dt.strftime("%H:%M:%S")
    display_df = display_df.rename(columns={
        "timestamp": "Time",
        "total_faces": "Faces",
        "engagement_score": "Engagement %",
        "attentive": "Attentive",
        "distracted": "Distracted",
        "drowsy": "Drowsy",
        "collective_event": "Event",
    })

    st.dataframe(display_df, use_container_width=True, height=400)


# === PAGE 6: HALF-SESSION COMPARISON ===
elif page == "Half-Session Comparison":
    st.title("First Half vs Second Half")

    mid = len(df) // 2
    if mid < 1:
        st.warning("Session too short for comparison.")
    else:
        first_half = df.iloc[:mid]
        second_half = df.iloc[mid:]

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("First Half")
            st.metric("Avg Engagement", f"{first_half['engagement_score'].mean():.0f}%")
            st.metric("Avg Faces", f"{first_half['total_faces'].mean():.1f}")

        with col2:
            st.subheader("Second Half")
            second_avg = second_half["engagement_score"].mean()
            first_avg = first_half["engagement_score"].mean()
            delta = second_avg - first_avg
            st.metric("Avg Engagement", f"{second_avg:.0f}%",
                      delta=f"{delta:+.0f}%")
            st.metric("Avg Faces", f"{second_half['total_faces'].mean():.1f}")

        st.markdown("---")
        st.subheader("Engagement Comparison")

        comparison_df = pd.DataFrame({
            "First Half": first_half["engagement_score"].values,
            "Second Half": second_half["engagement_score"].values[:len(first_half)],
        })
        st.line_chart(comparison_df)
