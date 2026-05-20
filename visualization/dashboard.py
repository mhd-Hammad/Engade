"""
Engade — Teacher Dashboard (Streamlit).
Single control center: start/stop sessions + view past session analytics.

Run with: streamlit run visualization/dashboard.py
"""

import os
import glob
import subprocess
import signal
import time

import streamlit as st
import pandas as pd

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dashboard_style import CUSTOM_CSS, STATE_COLORS, get_engagement_level

# Find project root
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SESSIONS_DIR = os.path.join(_PROJECT_ROOT, "data", "sessions")
_MAIN_PY = os.path.join(_PROJECT_ROOT, "main.py")
_PYTHON_EXE = os.path.join(_PROJECT_ROOT, "venv", "Scripts", "python.exe")


# --- Page Config ---
st.set_page_config(
    page_title="Engade — Classroom Analytics",
    page_icon="📊",
    layout="wide",
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --- Helper Functions ---
def load_sessions():
    """Find all session CSV files."""
    pattern = os.path.join(_SESSIONS_DIR, "session_*.csv")
    files = sorted(glob.glob(pattern), reverse=True)
    return files


def load_session_data(csv_path):
    """Load and prepare session DataFrame."""
    try:
        df = pd.read_csv(csv_path)
        if df.empty or len(df) == 0:
            return None
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        start_time = df["timestamp"].iloc[0]
        df["minutes"] = (df["timestamp"] - start_time).dt.total_seconds() / 60
        return df
    except Exception:
        return None


# --- Session State ---
if "session_process" not in st.session_state:
    st.session_state.session_process = None
if "session_running" not in st.session_state:
    st.session_state.session_running = False


def start_session():
    """Launch main.py as a background process."""
    try:
        process = subprocess.Popen(
            [_PYTHON_EXE, _MAIN_PY],
            cwd=_PROJECT_ROOT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
        st.session_state.session_process = process
        st.session_state.session_running = True
    except Exception as e:
        st.error(f"Failed to start session: {e}")


def stop_session():
    """Stop the running session."""
    if st.session_state.session_process:
        try:
            os.kill(st.session_state.session_process.pid, signal.CTRL_BREAK_EVENT)
            st.session_state.session_process.wait(timeout=5)
        except Exception:
            st.session_state.session_process.kill()
        st.session_state.session_process = None
        st.session_state.session_running = False


# Check if process ended on its own
if st.session_state.session_process:
    poll = st.session_state.session_process.poll()
    if poll is not None:
        st.session_state.session_running = False
        st.session_state.session_process = None


# --- Sidebar Navigation ---
st.sidebar.title("📊 Engade")
st.sidebar.markdown("*Classroom Engagement Analytics*")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["🏠 Home", "📈 Session Analytics"],
)

st.sidebar.markdown("---")
st.sidebar.markdown("*Engade v1.0*")


# ============================================================
# PAGE: HOME (Session Control)
# ============================================================
if page == "🏠 Home":
    st.title("Engade — Classroom Engagement Monitor")
    st.markdown("*See how your class feels before they tell you*")
    st.markdown("---")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Session Control")

        if not st.session_state.session_running:
            st.markdown("Start a new monitoring session. This will open the camera window.")

            session_name = st.text_input(
                "Session Name (optional)",
                placeholder="e.g. Monday AI Lecture, Week 3 Lab",
            )

            if st.button("▶️ Start New Session", use_container_width=True, type="primary"):
                # Save session name to a temp file so main.py can read it
                meta_file = os.path.join(_SESSIONS_DIR, "_current_session.json")
                import json
                os.makedirs(_SESSIONS_DIR, exist_ok=True)
                with open(meta_file, "w") as f:
                    json.dump({"name": session_name or "Unnamed Session"}, f)
                start_session()
                st.rerun()
        else:
            st.success("🔴 **Session is ACTIVE** — Camera window is open")
            st.markdown("The system is monitoring. Press 'q' on the camera window or click below to end.")
            if st.button("⏹️ End Session", use_container_width=True, type="secondary"):
                stop_session()
                time.sleep(2)
                st.rerun()

    with col2:
        st.subheader("Quick Stats")
        sessions = load_sessions()
        st.metric("Total Sessions", len(sessions))

        if sessions:
            latest = load_session_data(sessions[0])
            if latest is not None:
                st.metric("Last Session Engagement", f"{latest['engagement_score'].mean():.0f}%")

    st.markdown("---")

    # Instructions
    st.subheader("How It Works")
    st.markdown("""
    1. Click **Start New Session** — camera window opens on your desktop
    2. The system detects faces and classifies attention states in real-time
    3. A small teacher display shows the engagement score
    4. Data is logged every 30 seconds to CSV
    5. When done, press **'q'** on the camera window or click **End Session**
    6. Go to **Session Analytics** to review the data
    """)


# ============================================================
# PAGE: SESSION ANALYTICS
# ============================================================
elif page == "📈 Session Analytics":
    st.title("Session Analytics")

    sessions = load_sessions()

    if not sessions:
        st.info("No sessions recorded yet. Start a session from the Home page first.")
        st.stop()

    # Session selector
    session_names = []
    unnamed_sessions = []  # Track sessions without names

    for idx, f in enumerate(sessions):
        meta_path = f.replace(".csv", "_meta.json")
        if os.path.exists(meta_path):
            try:
                import json
                with open(meta_path, "r") as mf:
                    meta = json.load(mf)
                name = meta.get("name", "Unnamed Session")
                date = meta.get("start_time", "")
                if name == "Unnamed Session":
                    unnamed_sessions.append((idx, f, meta_path))
                session_names.append(f"{name} ({date})")
            except Exception:
                session_names.append(os.path.basename(f).replace("session_", "").replace(".csv", ""))
                unnamed_sessions.append((idx, f, None))
        else:
            session_names.append(os.path.basename(f).replace("session_", "").replace(".csv", ""))
            unnamed_sessions.append((idx, f, None))

    # Show warning for unnamed sessions
    if unnamed_sessions:
        st.warning(f"⚠️ {len(unnamed_sessions)} session(s) without a name. Select one and rename it below.")

    selected_idx = st.selectbox(
        "Select a session to analyze",
        range(len(sessions)),
        format_func=lambda i: session_names[i],
    )

    # Rename option for selected session
    selected_meta_path = sessions[selected_idx].replace(".csv", "_meta.json")
    if os.path.exists(selected_meta_path):
        import json
        with open(selected_meta_path, "r") as mf:
            current_meta = json.load(mf)
        if current_meta.get("name", "") == "Unnamed Session":
            new_name = st.text_input("Name this session:", placeholder="e.g. Monday AI Lecture")
            if new_name and st.button("💾 Save Name"):
                current_meta["name"] = new_name
                with open(selected_meta_path, "w") as mf:
                    json.dump(current_meta, mf, indent=2)
                st.success(f"Saved as: {new_name}")
                st.rerun()

    csv_path = sessions[selected_idx]
    df = load_session_data(csv_path)

    if df is None:
        st.warning("This session has no data (empty or still recording).")
        st.stop()

    # Session info bar
    duration_min = df["minutes"].iloc[-1] if len(df) > 1 else 0
    avg_engagement = df["engagement_score"].mean()
    level_name, level_color, level_emoji = get_engagement_level(avg_engagement)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Duration", f"{duration_min:.1f} min")
    col2.metric("Avg Engagement", f"{avg_engagement:.0f}%")
    col3.metric("Status", f"{level_emoji} {level_name}")
    col4.metric("Avg Faces", f"{df['total_faces'].mean():.1f}")

    st.markdown("---")

    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Engagement Timeline",
        "🥧 State Distribution",
        "📊 Interval Breakdown",
        "😴 Fatigue",
        "⚖️ Half-Session"
    ])

    # --- Tab 1: Engagement Timeline ---
    with tab1:
        st.subheader("Engagement Over Time")
        st.line_chart(df.set_index("minutes")["engagement_score"], use_container_width=True)

        high_time = len(df[df["engagement_score"] >= 70]) * 0.5
        low_time = len(df[df["engagement_score"] < 40]) * 0.5
        c1, c2 = st.columns(2)
        c1.metric("Time above 70%", f"{high_time:.1f} min")
        c2.metric("Time below 40%", f"{low_time:.1f} min")

    # --- Tab 2: State Distribution ---
    with tab2:
        st.subheader("State Distribution")

        state_cols = [
            "attentive", "highly_engaged", "briefly_distracted",
            "distracted", "looking_down_notes", "looking_down_extended",
            "drowsy", "yawning"
        ]
        existing = [c for c in state_cols if c in df.columns]
        totals = df[existing].sum()
        totals = totals[totals > 0]

        if not totals.empty:
            c1, c2 = st.columns(2)
            with c1:
                st.bar_chart(totals)
            with c2:
                percentages = (totals / totals.sum() * 100).round(1)
                st.dataframe(percentages.rename("Percentage (%)"))

    # --- Tab 3: Interval Breakdown ---
    with tab3:
        st.subheader("Interval Breakdown")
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

    # --- Tab 4: Fatigue ---
    with tab4:
        st.subheader("Fatigue Indicator (Blink Rate)")
        if df["blink_rate"].sum() > 0:
            st.line_chart(df.set_index("minutes")["blink_rate"])
            st.markdown("🔴 **Threshold:** 25 blinks/min indicates fatigue")
        else:
            st.info("Blink rate data not available. This feature requires Phase 6 (Fatigue Predictor).")

    # --- Tab 5: Half-Session Comparison ---
    with tab5:
        st.subheader("First Half vs Second Half")
        mid = len(df) // 2
        if mid < 1:
            st.warning("Session too short for comparison.")
        else:
            first_half = df.iloc[:mid]
            second_half = df.iloc[mid:]

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**First Half**")
                st.metric("Avg Engagement", f"{first_half['engagement_score'].mean():.0f}%")
            with c2:
                st.markdown("**Second Half**")
                second_avg = second_half["engagement_score"].mean()
                first_avg = first_half["engagement_score"].mean()
                delta = second_avg - first_avg
                st.metric("Avg Engagement", f"{second_avg:.0f}%", delta=f"{delta:+.0f}%")
