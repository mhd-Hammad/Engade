"""
Engade — Teacher Dashboard (Streamlit).
Landing page with registration → then main app (start sessions + analytics).
Organized folder structure: data/teachers/<teacher>/<class>/{sessions.csv, events.csv, meta.json}

Run with: streamlit run visualization/dashboard.py
"""

import os
import glob
import json
import subprocess
import signal
import time
import hashlib

import streamlit as st
import pandas as pd

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dashboard_style import CUSTOM_CSS, STATE_COLORS, COLORS, CHART_COLORS, get_engagement_level

# Find project root
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA_DIR = os.path.join(_PROJECT_ROOT, "data")
_TEACHERS_DIR = os.path.join(_DATA_DIR, "teachers")
_LEGACY_SESSIONS_DIR = os.path.join(_DATA_DIR, "sessions")
_MAIN_PY = os.path.join(_PROJECT_ROOT, "main.py")
_PYTHON_EXE = os.path.join(_PROJECT_ROOT, "venv", "Scripts", "python.exe")
_TEACHERS_REGISTRY = os.path.join(_DATA_DIR, "_teachers_registry.json")
_CLASSES_FILE = os.path.join(_DATA_DIR, "_classes.json")

# --- Page Config ---
_FAVICON_PATH = os.path.join(_PROJECT_ROOT, "engade-favicon.svg")
st.set_page_config(
    page_title="Engade — Classroom Engagement Analytics",
    page_icon=_FAVICON_PATH,
    layout="wide",
)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ============================================================
# TEACHER REGISTRY
# ============================================================
def load_teachers_registry():
    if os.path.exists(_TEACHERS_REGISTRY):
        try:
            with open(_TEACHERS_REGISTRY, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_teachers_registry(teachers):
    os.makedirs(_DATA_DIR, exist_ok=True)
    with open(_TEACHERS_REGISTRY, "w") as f:
        json.dump(teachers, f, indent=2)

def generate_teacher_id(name):
    """Generate a simple ID like 'ab-1234' (2 letters + 4 digits)."""
    import random
    import string
    existing_ids = [t.get("id", "") for t in load_teachers_registry()]
    while True:
        letters = random.choice(string.ascii_lowercase) + random.choice(string.ascii_lowercase)
        digits = str(random.randint(1000, 9999))
        new_id = f"{letters}-{digits}"
        if new_id not in existing_ids:
            return new_id

def get_logged_in_teacher():
    return st.session_state.get("logged_in_teacher", None)

def set_logged_in_teacher(teacher):
    st.session_state["logged_in_teacher"] = teacher

# ============================================================
# CLASS HELPERS
# ============================================================
def load_classes(teacher_id=None):
    if os.path.exists(_CLASSES_FILE):
        try:
            with open(_CLASSES_FILE, "r") as f:
                all_classes = json.load(f)
            if teacher_id:
                return [c for c in all_classes
                        if (isinstance(c, dict) and c.get("teacher_id") == teacher_id)
                        or not isinstance(c, dict)]
            return all_classes
        except Exception:
            pass
    return []

def save_classes(classes):
    os.makedirs(_DATA_DIR, exist_ok=True)
    with open(_CLASSES_FILE, "w") as f:
        json.dump(classes, f, indent=2)

# ============================================================
# SESSION HELPERS
# ============================================================
def load_sessions(teacher_name=None):
    """Find all sessions from meta.json files across the folder structure."""
    sessions = []  # List of dicts: {session_id, name, class, teacher, start_time, duration, dir_path}

    if os.path.exists(_TEACHERS_DIR):
        for teacher_dir in os.listdir(_TEACHERS_DIR):
            teacher_path = os.path.join(_TEACHERS_DIR, teacher_dir)
            if not os.path.isdir(teacher_path):
                continue
            if teacher_name:
                import re
                safe = re.sub(r'[<>:"/\\|?*\[\]().,]', '', teacher_name)
                safe = re.sub(r'\s+', '_', safe.strip())
                if teacher_dir != safe:
                    continue
            for class_dir in os.listdir(teacher_path):
                class_path = os.path.join(teacher_path, class_dir)
                if not os.path.isdir(class_path):
                    continue
                meta_path = os.path.join(class_path, "meta.json")
                if os.path.exists(meta_path):
                    try:
                        with open(meta_path, "r") as f:
                            meta_list = json.load(f)
                        for m in meta_list:
                            m["dir_path"] = class_path
                            sessions.append(m)
                    except Exception:
                        pass

    # Sort by start_time descending
    sessions.sort(key=lambda s: s.get("start_time", ""), reverse=True)
    return sessions


def load_session_data(dir_path, session_id):
    """Load session data filtered by session_id from sessions.csv."""
    csv_path = os.path.join(dir_path, "sessions.csv")
    if not os.path.exists(csv_path):
        return None
    try:
        df = pd.read_csv(csv_path)
        if df.empty:
            return None
        # Filter by session_id
        df = df[df["session_id"] == session_id].copy()
        if df.empty:
            return None
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        start_time = df["timestamp"].iloc[0]
        df["minutes"] = (df["timestamp"] - start_time).dt.total_seconds() / 60
        return df
    except Exception:
        return None

# ============================================================
# SESSION PROCESS CONTROL
# ============================================================
_LOCK_FILE = os.path.join(_LEGACY_SESSIONS_DIR, "_session_active.lock")
if "session_process" not in st.session_state:
    st.session_state.session_process = None

def is_session_running():
    if os.path.exists(_LOCK_FILE):
        try:
            with open(_LOCK_FILE, "r") as f:
                pid = int(f.read().strip())
            os.kill(pid, 0)
            return True
        except (ValueError, OSError, ProcessLookupError):
            os.remove(_LOCK_FILE)
            return False
    return False

def start_session():
    try:
        process = subprocess.Popen(
            [_PYTHON_EXE, _MAIN_PY], cwd=_PROJECT_ROOT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        st.session_state.session_process = process
        os.makedirs(_LEGACY_SESSIONS_DIR, exist_ok=True)
        with open(_LOCK_FILE, "w") as f:
            f.write(str(process.pid))
    except Exception as e:
        st.error(f"Failed to start session: {e}")

def stop_session():
    if st.session_state.session_process:
        try:
            os.kill(st.session_state.session_process.pid, signal.CTRL_BREAK_EVENT)
            st.session_state.session_process.wait(timeout=5)
        except Exception:
            try:
                st.session_state.session_process.kill()
            except Exception:
                pass
        st.session_state.session_process = None
    if os.path.exists(_LOCK_FILE):
        try:
            with open(_LOCK_FILE, "r") as f:
                pid = int(f.read().strip())
            os.kill(pid, signal.CTRL_BREAK_EVENT)
        except Exception:
            pass
        os.remove(_LOCK_FILE)


# ============================================================
# ROUTING
# ============================================================
teacher = get_logged_in_teacher()

if teacher is None:
    # ========================================================
    # LANDING PAGE
    # ========================================================
    st.markdown("""
    <style>
        .block-container { padding-top: 1rem !important; }
        [data-testid="stAppViewBlockContainer"] { padding-top: 1rem !important; }
        .nav-link { text-decoration:none; color:rgba(255,255,255,0.7); font-size:1rem; font-weight:500; transition: color 0.2s ease; }
        .nav-link:hover { color:#FFFFFF; }
        /* Smooth scrolling for anchor links */
        html { scroll-behavior: smooth; }
    </style>
    """, unsafe_allow_html=True)

    # === DARK HERO ===
    st.markdown("""
    <div style="background:#1A1035; padding:1.5rem 1.5rem 2.5rem; border-radius:0 0 16px 16px; margin:-1rem -1rem 2rem;">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:2rem;">
            <div style="display:flex; align-items:center; gap:0.5rem;">
                <svg width="24" height="24" viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
                    <rect width="32" height="32" rx="7" fill="#7C3AED"/>
                    <line x1="16" y1="3" x2="16" y2="7" stroke="white" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
                    <line x1="8" y1="5.5" x2="10.5" y2="8.5" stroke="white" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
                    <line x1="24" y1="5.5" x2="21.5" y2="8.5" stroke="white" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
                    <circle cx="16" cy="18" r="8" fill="white"/>
                    <circle cx="17.5" cy="16.5" r="3.8" fill="#7C3AED"/>
                    <circle cx="18.8" cy="15.2" r="1.3" fill="white" opacity="0.9"/>
                </svg>
                <span style="font-size:1.15rem; font-weight:700; color:#FFFFFF;">Engade</span>
            </div>
            <nav style="display:flex; align-items:center; gap:1.5rem;">
                <a class="nav-link" href="#features">Features</a>
                <a class="nav-link" href="#how-it-works">How It Works</a>
                <a class="nav-link" href="#get-started" style="background:#4F46E5; color:white; padding:7px 16px; border-radius:6px; font-weight:600; font-size:0.95rem;">Get Started</a>
            </nav>
        </div>
        <div style="text-align:center; max-width:600px; margin:0 auto;">
            <p style="display:inline-block; background:rgba(79,70,229,0.2); color:#A78BFA; font-size:0.7rem; font-weight:600; padding:3px 10px; border-radius:20px; border:1px solid rgba(167,139,250,0.3); margin-bottom:1.2rem;">Classroom Intelligence — Real-time</p>
            <h1 style="font-size:2.2rem; font-weight:700; color:#FFFFFF; line-height:1.2; margin-bottom:0.8rem;">See how your class feels <span style="color:#A78BFA;">before</span> they tell you</h1>
            <p style="font-size:0.9rem; color:rgba(255,255,255,0.55); line-height:1.6;">Real-time engagement analysis that turns live classroom observation into actionable teaching decisions</p>
        </div>
        <div style="display:flex; justify-content:center; gap:3rem; margin-top:2rem;">
            <div style="text-align:center;"><p style="font-size:1.5rem; font-weight:700; color:#FFF; margin:0;">6</p><p style="font-size:0.65rem; color:rgba(255,255,255,0.5); text-transform:uppercase; margin:0;">Attention States</p></div>
            <div style="text-align:center;"><p style="font-size:1.5rem; font-weight:700; color:#FFF; margin:0;">100%</p><p style="font-size:0.65rem; color:rgba(255,255,255,0.5); text-transform:uppercase; margin:0;">Local, No Cloud</p></div>
            <div style="text-align:center;"><p style="font-size:1.5rem; font-weight:700; color:#FFF; margin:0;">&lt;1s</p><p style="font-size:0.65rem; color:rgba(255,255,255,0.5); text-transform:uppercase; margin:0;">Detection Delay</p></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div id="features"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding:1rem 0;">
        <p style="font-size:0.7rem; font-weight:600; text-transform:uppercase; letter-spacing:0.12em; color:#7C3AED; margin-bottom:0.4rem;">WHAT IT DOES</p>
        <h2 style="font-size:1.6rem; font-weight:700; color:#1F2937; margin-bottom:0.3rem;">Everything in a single camera</h2>
        <p style="font-size:0.85rem; color:#6B7280;">One webcam, one window. No wearables, no surveys, no disruption to students.</p>
    </div>
    """, unsafe_allow_html=True)

    # Features (dark cards in 3 columns)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""<div style="background:#1E293B; border-radius:12px; padding:1.2rem; margin-bottom:0.8rem;">
            <div style="background:#4F46E5; width:30px; height:30px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:0.7rem;"><span style="color:white; font-size:0.85rem;">🎯</span></div>
            <p style="font-size:0.88rem; font-weight:600; color:#FFF; margin-bottom:0.2rem;">Real-time monitoring</p>
            <p style="font-size:0.75rem; color:#9CA3AF; line-height:1.4;">Classifies each face as Attentive, Distracted, Drowsy, or Note-Taking — updated live.</p>
        </div>""", unsafe_allow_html=True)
        st.markdown("""<div style="background:#1E293B; border-radius:12px; padding:1.2rem;">
            <div style="background:#EF4444; width:30px; height:30px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:0.7rem;"><span style="color:white; font-size:0.85rem;">⚡</span></div>
            <p style="font-size:0.88rem; font-weight:600; color:#FFF; margin-bottom:0.2rem;">Instant alerts</p>
            <p style="font-size:0.75rem; color:#9CA3AF; line-height:1.4;">Get warned before engagement collapses — fatigue, attention fading, contagion.</p>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""<div style="background:#1E293B; border-radius:12px; padding:1.2rem; margin-bottom:0.8rem;">
            <div style="background:#10B981; width:30px; height:30px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:0.7rem;"><span style="color:white; font-size:0.85rem;">💡</span></div>
            <p style="font-size:0.88rem; font-weight:600; color:#FFF; margin-bottom:0.2rem;">Actionable insights</p>
            <p style="font-size:0.75rem; color:#9CA3AF; line-height:1.4;">Auto-generated recommendations — when to break, ask questions, or change methods.</p>
        </div>""", unsafe_allow_html=True)
        st.markdown("""<div style="background:#1E293B; border-radius:12px; padding:1.2rem;">
            <div style="background:#F59E0B; width:30px; height:30px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:0.7rem;"><span style="color:white; font-size:0.85rem;">👥</span></div>
            <p style="font-size:0.88rem; font-weight:600; color:#FFF; margin-bottom:0.2rem;">Social dynamics</p>
            <p style="font-size:0.75rem; color:#9CA3AF; line-height:1.4;">Detects collective reactions and tracks distraction contagion between students.</p>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""<div style="background:#1E293B; border-radius:12px; padding:1.2rem; margin-bottom:0.8rem;">
            <div style="background:#3B82F6; width:30px; height:30px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:0.7rem;"><span style="color:white; font-size:0.85rem;">📊</span></div>
            <p style="font-size:0.88rem; font-weight:600; color:#FFF; margin-bottom:0.2rem;">Methodology analysis</p>
            <p style="font-size:0.75rem; color:#9CA3AF; line-height:1.4;">Compare teaching formats — questions, activities, or discussions? Data tells you.</p>
        </div>""", unsafe_allow_html=True)
        st.markdown("""<div style="background:#1E293B; border-radius:12px; padding:1.2rem;">
            <div style="background:#8B5CF6; width:30px; height:30px; border-radius:8px; display:flex; align-items:center; justify-content:center; margin-bottom:0.7rem;"><span style="color:white; font-size:0.85rem;">🔒</span></div>
            <p style="font-size:0.88rem; font-weight:600; color:#FFF; margin-bottom:0.2rem;">Privacy first</p>
            <p style="font-size:0.75rem; color:#9CA3AF; line-height:1.4;">Zero data leaves your machine. No video stored, no student ID. Everything local.</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("")

    # How It Works
    st.markdown('<div id="how-it-works"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding:2rem 0 1rem;">
        <p style="font-size:0.7rem; font-weight:600; text-transform:uppercase; letter-spacing:0.12em; color:#7C3AED; margin-bottom:0.4rem;">HOW IT WORKS</p>
        <h2 style="font-size:1.6rem; font-weight:700; color:#1F2937; margin-bottom:1rem;">Up and running in 3 steps</h2>
    </div>
    """, unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("""<div style="background:#F3F4F6; border:1px solid #E5E7EB; border-radius:12px; padding:1.2rem;">
            <div style="background:#4F46E5; color:white; width:26px; height:26px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.75rem; font-weight:700; margin-bottom:0.7rem;">1</div>
            <p style="font-size:0.9rem; font-weight:600; color:#1F2937; margin-bottom:0.2rem;">Point your camera</p>
            <p style="font-size:0.75rem; color:#6B7280; line-height:1.4;">Use your laptop webcam or phone via DroidCam. No special hardware needed.</p>
        </div>""", unsafe_allow_html=True)
    with s2:
        st.markdown("""<div style="background:#F3F4F6; border:1px solid #E5E7EB; border-radius:12px; padding:1.2rem;">
            <div style="background:#4F46E5; color:white; width:26px; height:26px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.75rem; font-weight:700; margin-bottom:0.7rem;">2</div>
            <p style="font-size:0.9rem; font-weight:600; color:#1F2937; margin-bottom:0.2rem;">Start a session</p>
            <p style="font-size:0.75rem; color:#6B7280; line-height:1.4;">Engade detects faces instantly and begins tracking. Press hotkeys to mark events.</p>
        </div>""", unsafe_allow_html=True)
    with s3:
        st.markdown("""<div style="background:#F3F4F6; border:1px solid #E5E7EB; border-radius:12px; padding:1.2rem;">
            <div style="background:#4F46E5; color:white; width:26px; height:26px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.75rem; font-weight:700; margin-bottom:0.7rem;">3</div>
            <p style="font-size:0.9rem; font-weight:600; color:#1F2937; margin-bottom:0.2rem;">Review the report</p>
            <p style="font-size:0.75rem; color:#6B7280; line-height:1.4;">Get full dashboard — engagement timeline, fatigue indicators, method effectiveness.</p>
        </div>""", unsafe_allow_html=True)

    # Stats row
    st.markdown("")
    sessions_count = len(load_sessions())
    teachers_count = len(load_teachers_registry())
    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        st.markdown(f"""<div style="text-align:center; padding:1rem; background:linear-gradient(135deg,#4F46E5,#7C3AED); border-radius:10px;">
            <p style="font-size:1.6rem; font-weight:700; color:white; margin:0;">{sessions_count}</p>
            <p style="font-size:0.65rem; color:rgba(255,255,255,0.7); text-transform:uppercase; margin:0;">Sessions Recorded</p>
        </div>""", unsafe_allow_html=True)
    with sc2:
        st.markdown(f"""<div style="text-align:center; padding:1rem; background:linear-gradient(135deg,#4F46E5,#7C3AED); border-radius:10px;">
            <p style="font-size:1.6rem; font-weight:700; color:white; margin:0;">{teachers_count}</p>
            <p style="font-size:0.65rem; color:rgba(255,255,255,0.7); text-transform:uppercase; margin:0;">Teachers Registered</p>
        </div>""", unsafe_allow_html=True)
    with sc3:
        st.markdown("""<div style="text-align:center; padding:1rem; background:linear-gradient(135deg,#4F46E5,#7C3AED); border-radius:10px;">
            <p style="font-size:1.6rem; font-weight:700; color:white; margin:0;">8</p>
            <p style="font-size:0.65rem; color:rgba(255,255,255,0.7); text-transform:uppercase; margin:0;">Attention States Detected</p>
        </div>""", unsafe_allow_html=True)

    # Get Started
    st.markdown("")
    st.markdown('<div id="get-started"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#1A1035; border-radius:12px; padding:1.5rem; text-align:center; margin-bottom:1.5rem;">
        <h3 style="font-size:1.4rem; font-weight:700; color:#FFFFFF; margin:0 0 0.3rem;">Get Started</h3>
        <p style="font-size:0.9rem; color:rgba(255,255,255,0.55);">Create your teacher account — takes 30 seconds</p>
    </div>
    """, unsafe_allow_html=True)

    tab_register, tab_login = st.tabs(["Register", "Login"])

    with tab_register:
        st.markdown("")
        reg_name = st.text_input("Full Name", placeholder="e.g. Dr. Ahmed Khan",
                                 key="reg_name")
        reg_department = st.text_input("Department (optional)",
                                       placeholder="e.g. Computer Science",
                                       key="reg_dept")

        if st.button("Create account", use_container_width=True, type="primary"):
            if not reg_name.strip():
                st.error("Please enter your name.")
            else:
                registry = load_teachers_registry()
                existing = [t["name"].lower() for t in registry]
                if reg_name.strip().lower() in existing:
                    st.error("This name is already registered. Please login instead.")
                else:
                    teacher_id = generate_teacher_id(reg_name.strip())
                    new_teacher = {
                        "id": teacher_id,
                        "name": reg_name.strip(),
                        "department": reg_department.strip(),
                        "registered_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    registry.append(new_teacher)
                    save_teachers_registry(registry)
                    os.makedirs(_DATA_DIR, exist_ok=True)
                    with open(os.path.join(_DATA_DIR, "_teacher.json"), "w") as f:
                        json.dump({"name": new_teacher["name"]}, f, indent=2)
                    # Create teacher folder under data/teachers/
                    import re
                    safe_name = re.sub(r'[<>:"/\\|?*\[\]().,]', '', new_teacher["name"])
                    safe_name = re.sub(r'\s+', '_', safe_name.strip())
                    teacher_folder = os.path.join(_TEACHERS_DIR, safe_name)
                    os.makedirs(teacher_folder, exist_ok=True)
                    set_logged_in_teacher(new_teacher)
                    st.success(f"Registered successfully! Your ID: **{teacher_id}**")
                    time.sleep(1)
                    st.rerun()

    with tab_login:
        st.markdown("")
        registry = load_teachers_registry()
        if not registry:
            st.info("No teachers registered yet. Register first.")
        else:
            selected_name = st.selectbox("Select Your Name",
                                         [t["name"] for t in registry], key="login_sel")
            entered_id = st.text_input("Your ID", placeholder="e.g. ab-1234",
                                       key="login_id")
            if st.button("Login", use_container_width=True, type="primary"):
                # Find teacher and verify ID
                matched = False
                for t in registry:
                    if t["name"] == selected_name and t["id"] == entered_id.strip():
                        set_logged_in_teacher(t)
                        os.makedirs(_DATA_DIR, exist_ok=True)
                        with open(os.path.join(_DATA_DIR, "_teacher.json"), "w") as f:
                            json.dump({"name": t["name"]}, f, indent=2)
                        st.success(f"Welcome back, **{t['name']}**!")
                        matched = True
                        time.sleep(1)
                        st.rerun()
                        break
                if not matched:
                    st.error("Incorrect ID. Please check and try again.")
    st.stop()


# ============================================================
# MAIN APP (Logged In)
# ============================================================
session_active = is_session_running()

# --- Sidebar (redesigned) ---
st.sidebar.markdown(f"""
<div style="text-align:center; padding: 1.2rem 0 0.8rem;">
    <div style="display:inline-block; background:#4F46E5; border-radius:12px; padding:10px; margin-bottom:0.5rem;">
        <svg width="24" height="24" viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
            <line x1="16" y1="3" x2="16" y2="7" stroke="white" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
            <line x1="8" y1="5.5" x2="10.5" y2="8.5" stroke="white" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
            <line x1="24" y1="5.5" x2="21.5" y2="8.5" stroke="white" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
            <circle cx="16" cy="18" r="8" fill="white"/>
            <circle cx="17.5" cy="16.5" r="3.8" fill="#4F46E5"/>
            <circle cx="18.8" cy="15.2" r="1.3" fill="white" opacity="0.9"/>
        </svg>
    </div>
    <p style="font-size:0.7rem; font-weight:700; text-transform:uppercase;
       letter-spacing:0.12em; color:#4F46E5; margin:0.3rem 0 0.2rem;">ENGADE</p>
    <p style="font-size:1.05rem; font-weight:600; color:#1F2937; margin:0 0 0.1rem;">
        {teacher['name']}</p>
    <p style="font-size:0.75rem; color:#6B7280; margin:0;">{teacher['id']}</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")

# Quick stats in sidebar (sessions count + classes count)
my_sessions = load_sessions(teacher["name"])
my_classes = load_classes(teacher["id"])

# Live session card (if session is running, show latest data)
if session_active:
    # Try to read latest engagement from the active session's CSV
    live_score = "--"
    live_status = "Running"
    live_duration = ""
    # Find the most recent sessions.csv being written to
    if os.path.exists(_TEACHERS_DIR):
        import re as _re
        safe_teacher = _re.sub(r'[<>:"/\\|?*\[\]().,]', '', teacher["name"])
        safe_teacher = _re.sub(r'\s+', '_', safe_teacher.strip())
        teacher_path = os.path.join(_TEACHERS_DIR, safe_teacher)
        if os.path.isdir(teacher_path):
            for class_dir in os.listdir(teacher_path):
                csv_file = os.path.join(teacher_path, class_dir, "sessions.csv")
                if os.path.exists(csv_file) and os.path.getsize(csv_file) > 50:
                    try:
                        _df = pd.read_csv(csv_file)
                        if not _df.empty:
                            last_row = _df.iloc[-1]
                            live_score = f"{last_row['engagement_score']:.0f}%"
                            score_val = last_row['engagement_score']
                            if score_val >= 80:
                                live_status = "Excellent"
                            elif score_val >= 60:
                                live_status = "Good"
                            elif score_val >= 40:
                                live_status = "Declining"
                            else:
                                live_status = "Low"
                    except Exception:
                        pass

    st.sidebar.markdown(f"""
    <div style="background: #1A1035; border:1px solid #2D1B69; border-radius:10px;
         padding:0.8rem 1rem; margin:0 0.3rem 0.8rem;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <p style="font-size:0.6rem; font-weight:600; text-transform:uppercase;
               letter-spacing:0.1em; color:#A78BFA; margin:0;">LIVE SESSION</p>
            <span style="width:8px; height:8px; background:#10B981; border-radius:50%;
                  display:inline-block; box-shadow: 0 0 6px #10B981;"></span>
        </div>
        <p style="font-size:1.6rem; font-weight:700; color:#FFFFFF; margin:0.2rem 0 0.1rem;">{live_score}</p>
        <p style="font-size:0.7rem; color:#A78BFA; margin:0;">{live_status}</p>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown(f"""
<div style="display:flex; gap:0.5rem; padding:0 0.5rem; margin-bottom:0.8rem;">
    <div style="flex:1; background:#FFFFFF; border:1px solid #C7D2FE; border-radius:8px; padding:0.5rem; text-align:center;">
        <p style="font-size:0.65rem; color:#6B7280; margin:0; text-transform:uppercase; letter-spacing:0.05em;">Sessions</p>
        <p style="font-size:1.1rem; font-weight:700; color:#1F2937; margin:0;">{len(my_sessions)}</p>
    </div>
    <div style="flex:1; background:#FFFFFF; border:1px solid #C7D2FE; border-radius:8px; padding:0.5rem; text-align:center;">
        <p style="font-size:0.65rem; color:#6B7280; margin:0; text-transform:uppercase; letter-spacing:0.05em;">Classes</p>
        <p style="font-size:1.1rem; font-weight:700; color:#1F2937; margin:0;">{len(my_classes)}</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown(f"""
<p style="font-size:0.65rem; font-weight:600; text-transform:uppercase;
   letter-spacing:0.1em; color:#C4B5FD; padding:0 0.5rem; margin-bottom:0.3rem;">NAVIGATION</p>
""", unsafe_allow_html=True)

page = st.sidebar.radio("nav", ["Home", "Session Analytics"], label_visibility="collapsed")

st.sidebar.markdown("---")
if st.sidebar.button("Logout", use_container_width=True):
    del st.session_state["logged_in_teacher"]
    st.rerun()


# ============================================================
# PAGE: HOME
# ============================================================
if page == "Home":
    st.markdown("""<style>
        .block-container {padding-top: 1rem !important;}
        [data-testid="stAppViewBlockContainer"] {padding-top: 1rem !important;}
    </style>""", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="background:#1A1035; border-radius:12px; padding:1.2rem 1.5rem; margin-bottom:1.5rem;">
        <h2 style="margin:0 0 0.2rem; color:#FFFFFF; font-size:1.4rem;">Welcome <span style="color:#A78BFA;">{teacher['name']}</span></h2>
        <span style="display:inline-block; background:rgba(79,70,229,0.2); color:#A78BFA; font-size:0.8rem;
           font-weight:600; padding:0.2rem 0.6rem; border-radius:4px; border:1px solid rgba(167,139,250,0.3);">
           {teacher['id']}</span>
    </div>
    """, unsafe_allow_html=True)

    if session_active:
        st.markdown("""
        <div style="background: linear-gradient(90deg, rgba(16,185,129,0.08), transparent);
             border-left: 4px solid #10B981; border-radius: 4px; padding: 1rem; margin-bottom: 1rem;">
            <p style="color:#1F2937; font-weight:600; margin:0;">Session is ACTIVE</p>
            <p style="color:#6B7280; font-size:0.85rem; margin:0.3rem 0 0;">
                Camera window is open. Press 'q' on camera window or click below to end.</p>
        </div>
        """, unsafe_allow_html=True)

        # Custom styled soft red button (matching logout style)
        st.markdown("""
        <style>
            .main .stButton > button[kind="secondary"] {
                background: #FEE2E2 !important;
                color: #DC2626 !important;
                border: 1px solid #FECACA !important;
                border-radius: 8px;
                font-weight: 600;
                font-size: 15px;
                padding: 0.6rem 1.5rem;
            }
            .main .stButton > button[kind="secondary"]:hover {
                background: #FCA5A5 !important;
                color: #991B1B !important;
            }
        </style>
        """, unsafe_allow_html=True)
        if st.button("End Session", use_container_width=True, type="secondary"):
            stop_session()
            time.sleep(2)
            st.rerun()
    else:
        tab_start, tab_classes = st.tabs(["Start Session", "Manage Classes"])

        with tab_start:
            st.subheader("Start Monitoring Session")
            saved_classes = load_classes(teacher["id"])
            class_labels = [c["label"] if isinstance(c, dict) else c for c in saved_classes]
            class_options = class_labels + ["+ Create New Class"]
            selected_class = st.selectbox("Select Class", class_options)

            if selected_class == "+ Create New Class":
                st.markdown("""
                <div style="background:#FFFFFF; border:1px solid #C7D2FE; border-radius:12px;
                     padding:1.5rem; margin-top:1rem; box-shadow: 0 2px 8px rgba(79,70,229,0.06);">
                    <h4 style="color:#3730A3; margin-bottom:0.5rem; font-size:1.1rem;">Create New Class</h4>
                    <p style="color:#6B7280; font-size:0.85rem; margin-bottom:0;">Fill in all the details below to add a new class.</p>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("")
                c1, c2 = st.columns(2)
                with c1:
                    degree = st.selectbox("Degree Level", ["Bachelors", "Masters"], key="nd")
                    program = st.text_input("Program", placeholder="e.g. Computer Science", key="np")
                    course = st.text_input("Course", placeholder="e.g. Operating Systems", key="nc")
                with c2:
                    semester = st.selectbox("Semester",
                        [1,2,3,4,5,6,7,8] if degree == "Bachelors" else [1,2,3,4], key="ns")
                    academic_term = st.text_input("Academic Term",
                        placeholder="e.g. Spring 2026, Fall 2025", key="nt")
                    section = st.text_input("Section (optional)", placeholder="e.g. A", key="nsc")

                if st.button("Create Class", use_container_width=True, type="primary"):
                    if not program.strip() or not course.strip() or not academic_term.strip():
                        st.error("Program, Course, and Academic Term are required.")
                    else:
                        ds = "BS" if degree == "Bachelors" else "MS"
                        label = f"{ds} {program.strip()} - {course.strip()} (Sem {semester}, {academic_term.strip()})"
                        if section.strip():
                            label += f" [{section.strip()}]"
                        all_cls = load_classes()
                        if label not in [c["label"] if isinstance(c, dict) else c for c in all_cls]:
                            all_cls.append({"label": label, "degree": degree,
                                "program": program.strip(), "semester": semester,
                                "academic_term": academic_term.strip(), "course": course.strip(),
                                "section": section.strip(), "teacher_id": teacher["id"],
                                "teacher_name": teacher["name"]})
                            save_classes(all_cls)
                            st.success(f"Created: **{label}**")
                            st.rerun()
                        else:
                            st.warning("Class already exists.")
            else:
                session_name = st.text_input("Session Name",
                    placeholder="e.g. Week 3 Lecture, Lab 5")
                can_start = bool(selected_class != "+ Create New Class" and session_name.strip())
                if not can_start:
                    st.caption("Select a class and enter a session name.")
                if st.button("Start Monitoring Session", use_container_width=True,
                             type="primary", disabled=not can_start):
                    meta_file = os.path.join(_LEGACY_SESSIONS_DIR, "_current_session.json")
                    os.makedirs(_LEGACY_SESSIONS_DIR, exist_ok=True)
                    with open(meta_file, "w") as f:
                        json.dump({"name": session_name.strip(),
                                   "class": selected_class,
                                   "teacher": teacher["name"]}, f)
                    start_session()
                    time.sleep(1)
                    st.rerun()

        with tab_classes:
            st.subheader("Your Classes")
            saved_classes = load_classes(teacher["id"])
            if not saved_classes:
                st.info("No classes yet. Create one from the Start Session tab.")
            else:
                for i, cls in enumerate(saved_classes):
                    label = cls["label"] if isinstance(cls, dict) else cls
                    c1, c2 = st.columns([4, 1])
                    with c1:
                        st.markdown(f"**{i+1}.** {label}")
                        if isinstance(cls, dict):
                            st.caption(f"{cls.get('degree','')} | {cls.get('program','')} | "
                                       f"Sem {cls.get('semester','')} | {cls.get('course','')}")
                    with c2:
                        if st.button("🗑️", key=f"del_{i}"):
                            all_cls = load_classes()
                            all_cls = [c for c in all_cls if not (isinstance(c, dict) and c.get("label") == label)]
                            save_classes(all_cls)
                            st.rerun()
                    st.markdown("---")

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Your Sessions", len(load_sessions(teacher["name"])))
    with c2:
        st.metric("Your Classes", len(load_classes(teacher["id"])))


# ============================================================
# PAGE: SESSION ANALYTICS
# ============================================================
elif page == "Session Analytics":
    st.markdown("""<style>
        .block-container {padding-top: 1rem !important;}
        [data-testid="stAppViewBlockContainer"] {padding-top: 1rem !important;}
    </style>""", unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#1A1035; border-radius:12px; padding:1rem 1.5rem; margin-bottom:1rem;">
        <h2 style="margin:0; color:#FFFFFF; font-size:1.3rem;">Session Analytics</h2>
    </div>
    """, unsafe_allow_html=True)
    sessions = load_sessions(teacher["name"])
    if not sessions:
        st.info("No sessions recorded yet. Start one from the Home page.")
        st.stop()

    # Get unique classes
    all_classes = set(["All"])
    for s in sessions:
        if s.get("class"):
            all_classes.add(s["class"])

    selected_class = st.selectbox("Filter by Class", sorted(all_classes))
    filtered = sessions if selected_class == "All" else [
        s for s in sessions if s.get("class", "General") == selected_class]

    if not filtered:
        st.warning("No sessions for this class.")
        st.stop()

    # Session selector
    names = [f"{s.get('name','Unnamed')} ({s.get('start_time','')})" for s in filtered]
    sel_idx = st.selectbox("Select Session", range(len(filtered)), format_func=lambda i: names[i])

    selected_session = filtered[sel_idx]
    df = load_session_data(selected_session["dir_path"], selected_session["session_id"])

    if df is None:
        st.warning("Session has no data.")
        st.stop()

    duration_min = df["minutes"].iloc[-1] if len(df) > 1 else 0
    avg_eng = df["engagement_score"].mean()
    level_name, level_color, level_emoji = get_engagement_level(avg_eng)

    st.caption(f"{selected_session.get('class', '')} | Session: {selected_session['session_id']}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Duration", f"{duration_min:.1f} min")
    c2.metric("Avg Engagement", f"{avg_eng:.0f}%")
    c3.metric("Status", f"{level_emoji} {level_name}")
    c4.metric("Avg Faces", f"{df['total_faces'].mean():.1f}")
    st.markdown("---")

    # Charts
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use('Agg')
    import numpy as np
    import plotly.graph_objects as go
    plt.style.use('dark_background')

    # ROW 1: Interactive Engagement Timeline with Event Markers
    c1, c2 = st.columns([3, 1])
    with c1:
        # Build Plotly interactive chart
        fig_plotly = go.Figure()

        # Main engagement line
        fig_plotly.add_trace(go.Scatter(
            x=df["minutes"], y=df["engagement_score"],
            mode='lines', name='Engagement',
            line=dict(color='#10B981', width=2.5),
            hovertemplate='<b>%{y:.1f}%</b> at %{x:.1f} min<extra></extra>'
        ))

        # Good/Low threshold lines
        fig_plotly.add_hline(y=70, line_dash="dash", line_color="#F59E0B", opacity=0.5,
                            annotation_text="Good", annotation_position="top left")
        fig_plotly.add_hline(y=40, line_dash="dash", line_color="#EF4444", opacity=0.5,
                            annotation_text="Low", annotation_position="bottom left")

        # Add event markers if events exist
        events_csv = os.path.join(selected_session["dir_path"], "events.csv")
        if os.path.exists(events_csv):
            try:
                events_df = pd.read_csv(events_csv, keep_default_na=False)
                events_df = events_df[events_df["session_id"] == str(selected_session["session_id"])]
                events_df = events_df[events_df["event_type"] != "lecture_resumed"]
                if not events_df.empty:
                    events_df["timestamp"] = pd.to_datetime(events_df["timestamp"])
                    session_start = df["timestamp"].iloc[0]
                    events_df["minutes"] = (events_df["timestamp"] - session_start).dt.total_seconds() / 60

                    # Event colors
                    event_colors = {"question": "#3B82F6", "break": "#F59E0B",
                                    "discussion": "#8B5CF6", "activity": "#10B981"}

                    for _, event in events_df.iterrows():
                        evt_min = event["minutes"]
                        evt_type = event["event_type"]
                        color = event_colors.get(evt_type, "#6B7280")

                        # Vertical line at event time
                        fig_plotly.add_vline(x=evt_min, line_dash="dot", line_color=color, opacity=0.7)

                        # Marker point
                        fig_plotly.add_trace(go.Scatter(
                            x=[evt_min], y=[95],
                            mode='markers+text', name=evt_type,
                            marker=dict(size=10, color=color, symbol='diamond'),
                            text=[evt_type.capitalize()],
                            textposition="bottom center",
                            textfont=dict(size=9, color=color),
                            hovertemplate=f'<b>{evt_type.upper()}</b><br>at {{x:.1f}} min<br>Before: {event["engagement_before"]}%<extra></extra>',
                            showlegend=False
                        ))
            except Exception:
                pass

        # Layout
        fig_plotly.update_layout(
            title=dict(text="Engagement Timeline", font=dict(size=14, color="#FFFFFF")),
            xaxis=dict(title="Time (min)", gridcolor="#2D1B69", zeroline=False,
                       color="#A78BFA", title_font=dict(color="#A78BFA")),
            yaxis=dict(title="Score (%)", range=[0, 105], gridcolor="#2D1B69", zeroline=False,
                       color="#A78BFA", title_font=dict(color="#A78BFA")),
            plot_bgcolor="#1A1035",
            paper_bgcolor="#1A1035",
            height=320,
            margin=dict(l=50, r=20, t=40, b=40),
            hovermode="x unified",
            showlegend=False,
            hoverlabel=dict(bgcolor="#2D1B69", font_color="#FFFFFF"),
        )

        st.plotly_chart(fig_plotly, use_container_width=True)

    with c2:
        # Pie chart of attention states
        fig, ax = plt.subplots(figsize=(4, 3.5))
        fig.patch.set_facecolor(CHART_COLORS["surface"])
        ax.set_facecolor(CHART_COLORS["bg"])
        state_cols_pie = ["attentive", "highly_engaged", "briefly_distracted", "distracted",
                          "looking_down_notes", "looking_down_extended", "drowsy", "yawning"]
        existing_pie = [c for c in state_cols_pie if c in df.columns]
        totals_pie = df[existing_pie].sum()
        totals_pie = totals_pie[totals_pie > 0]
        if not totals_pie.empty:
            labels = [s.replace("_", " ").title()[:12] for s in totals_pie.index]
            colors_pie = [STATE_COLORS.get(s, "#6B7280") for s in totals_pie.index]
            ax.pie(totals_pie.values, labels=labels, colors=colors_pie,
                   autopct='%1.0f%%', textprops={'color': '#FFFFFF', 'fontsize': 8},
                   startangle=90)
        ax.set_title("State Breakdown", color=CHART_COLORS["text"], fontsize=11)
        st.pyplot(fig)
        plt.close(fig)

    # ROW 2
    c1, c2, c3 = st.columns([1.5, 1, 1.5])
    with c1:
        fig, ax = plt.subplots(figsize=(5, 3.5))
        fig.patch.set_facecolor(CHART_COLORS["surface"])
        ax.set_facecolor(CHART_COLORS["bg"])
        state_cols = ["attentive","highly_engaged","briefly_distracted","distracted",
                      "looking_down_notes","looking_down_extended","drowsy","yawning"]
        existing = [c for c in state_cols if c in df.columns]
        totals = df[existing].sum()
        totals = totals[totals > 0]
        if not totals.empty:
            ts = totals.sum()
            pct = totals / ts * 100
            high = pct.get("attentive",0) + pct.get("highly_engaged",0)
            mid = pct.get("briefly_distracted",0) + pct.get("looking_down_notes",0)
            low = pct.get("distracted",0)+pct.get("drowsy",0)+pct.get("yawning",0)+pct.get("looking_down_extended",0)
            bars = ax.bar(["High","Moderate","Low"], [high,mid,low],
                          color=[COLORS["success"],COLORS["warning"],COLORS["danger"]],
                          edgecolor=CHART_COLORS["bg"], width=0.6)
            for bar, val in zip(bars, [high,mid,low]):
                ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                        f"{val:.0f}%", ha='center', color=CHART_COLORS["text"], fontsize=9)
        ax.set_title("Engagement Zones", color=CHART_COLORS["text"], fontsize=11)
        ax.tick_params(colors=CHART_COLORS["text_muted"])
        ax.set_ylim(0, 100)
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        fig, ax = plt.subplots(figsize=(3.5, 3.5))
        fig.patch.set_facecolor(CHART_COLORS["surface"])
        ax.set_facecolor(CHART_COLORS["surface"])
        theta = np.linspace(np.pi, 0, 100)
        x, y = np.cos(theta), np.sin(theta)
        ax.plot(x, y, color=COLORS["border_subtle"], linewidth=15, solid_capstyle='round')
        fc = int(avg_eng)
        if fc > 0:
            ax.plot(x[:fc], y[:fc], color=COLORS["primary"], linewidth=15, solid_capstyle='round')
        ax.text(0, 0.2, f"{avg_eng:.0f}%", ha='center', va='center',
                fontsize=28, fontweight='bold', color=CHART_COLORS["text"])
        ax.text(0, -0.15, "Engagement", ha='center', fontsize=9, color=CHART_COLORS["text_muted"])
        ax.set_xlim(-1.3, 1.3); ax.set_ylim(-0.5, 1.3); ax.axis('off')
        st.pyplot(fig)
        plt.close(fig)

    with c3:
        st.markdown(f"""
        <div style="background:#1A1035; border-radius:12px; padding:1.2rem; border:1px solid #2D1B69;">
        <h4 style="color:#FFFFFF; border-bottom:1px solid #2D1B69;
            padding-bottom:0.5rem; font-size:1rem; margin-bottom:0.8rem;">Session Stats</h4>
        <p style="margin:0.5rem 0; font-size:0.88rem;"><span style="color:#A78BFA;">Duration</span> <span style="color:#FFFFFF; font-weight:600; float:right;">{duration_min:.1f} min</span></p>
        <p style="margin:0.5rem 0; font-size:0.88rem;"><span style="color:#A78BFA;">Readings</span> <span style="color:#FFFFFF; font-weight:600; float:right;">{len(df)}</span></p>
        <p style="margin:0.5rem 0; font-size:0.88rem;"><span style="color:#A78BFA;">Mean</span> <span style="color:#FFFFFF; font-weight:600; float:right;">{df['engagement_score'].mean():.1f}%</span></p>
        <p style="margin:0.5rem 0; font-size:0.88rem;"><span style="color:#A78BFA;">Min</span> <span style="color:#FFFFFF; font-weight:600; float:right;">{df['engagement_score'].min():.1f}%</span></p>
        <p style="margin:0.5rem 0; font-size:0.88rem;"><span style="color:#A78BFA;">Max</span> <span style="color:#FFFFFF; font-weight:600; float:right;">{df['engagement_score'].max():.1f}%</span></p>
        <p style="margin:0.5rem 0; font-size:0.88rem;"><span style="color:#A78BFA;">Faces</span> <span style="color:#FFFFFF; font-weight:600; float:right;">{df['total_faces'].mean():.1f}</span></p>
        <p style="margin:0.7rem 0 0; font-size:0.9rem;"><span style="color:#A78BFA;">Status</span> <span style="color:#10B981; font-weight:700; float:right;">{level_name}</span></p>
        </div>""", unsafe_allow_html=True)

    # State Breakdown Cards
    st.markdown("---")
    state_cols_all = ["attentive", "highly_engaged", "briefly_distracted", "distracted",
                      "looking_down_notes", "looking_down_extended", "drowsy", "yawning"]
    existing_states = [c for c in state_cols_all if c in df.columns]
    state_totals = df[existing_states].sum()
    total_observations = state_totals.sum()

    if total_observations > 0:
        state_pcts = (state_totals / total_observations * 100).round(1)

        # Display labels and colors
        state_display = {
            "attentive": {"label": "Attentive", "color": "#10B981", "icon": "👁"},
            "highly_engaged": {"label": "Highly Engaged", "color": "#059669", "icon": "🎯"},
            "briefly_distracted": {"label": "Briefly Distracted", "color": "#F59E0B", "icon": "👀"},
            "distracted": {"label": "Distracted", "color": "#EF4444", "icon": "🚫"},
            "looking_down_notes": {"label": "Taking Notes", "color": "#3B82F6", "icon": "📝"},
            "looking_down_extended": {"label": "Extended Down", "color": "#EC4899", "icon": "📱"},
            "drowsy": {"label": "Drowsy", "color": "#8B5CF6", "icon": "😴"},
            "yawning": {"label": "Yawning", "color": "#6B7280", "icon": "🥱"},
        }

        # Build cards in 4 columns
        cards_html = '<div style="display:grid; grid-template-columns: repeat(4, 1fr); gap:0.6rem; margin-bottom:1rem;">'
        for state in existing_states:
            pct = state_pcts.get(state, 0)
            count = int(state_totals.get(state, 0))
            info = state_display.get(state, {"label": state, "color": "#6B7280", "icon": "•"})
            if count > 0:
                cards_html += f'''
                <div style="background:#1A1035; border:1px solid #2D1B69; border-left:3px solid {info['color']};
                     border-radius:8px; padding:0.7rem 0.8rem;">
                    <p style="font-size:0.7rem; color:#A78BFA; margin:0 0 0.2rem; text-transform:uppercase; letter-spacing:0.03em;">{info['label']}</p>
                    <p style="font-size:1.2rem; font-weight:700; color:#FFFFFF; margin:0;">{pct:.0f}%</p>
                </div>'''
        cards_html += '</div>'
        st.markdown(cards_html, unsafe_allow_html=True)

    # ROW 3: Half Comparison (bar chart — simple and clear)
    fig, ax = plt.subplots(figsize=(10, 3.5))
    fig.patch.set_facecolor(CHART_COLORS["surface"])
    ax.set_facecolor(CHART_COLORS["bg"])
    mid = len(df) // 2
    if mid > 0:
        avg_first = df.iloc[:mid]["engagement_score"].mean()
        avg_second = df.iloc[mid:]["engagement_score"].mean()
        bars = ax.bar(["First Half", "Second Half"], [avg_first, avg_second],
                      color=[COLORS["primary_light"], COLORS["warning"]], width=0.5, edgecolor=CHART_COLORS["bg"])
        for bar, val in zip(bars, [avg_first, avg_second]):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                    f"{val:.1f}%", ha='center', color=CHART_COLORS["text"], fontsize=11, fontweight='bold')
        # Show change
        change = avg_second - avg_first
        change_color = COLORS["success"] if change >= 0 else COLORS["danger"]
        change_text = f"+{change:.1f}%" if change >= 0 else f"{change:.1f}%"
        ax.text(1.5, max(avg_first, avg_second) * 0.5, change_text,
                ha='center', color=change_color, fontsize=14, fontweight='bold')
    else:
        ax.text(0.5, 50, "Session too short", ha='center', va='center', color=CHART_COLORS["text_muted"])
    ax.set_title("First Half vs Second Half", color=CHART_COLORS["text"], fontsize=11)
    ax.set_ylim(0, 105)
    ax.tick_params(colors=CHART_COLORS["text_muted"])
    ax.grid(True, alpha=0.15, color=CHART_COLORS["grid"], axis='y')
    st.pyplot(fig)
    plt.close(fig)

    # Social Dynamics (Contagion)
    st.markdown("---")
    if "contagion_events" in df.columns:
        total_contagion = int(df["contagion_events"].sum())
        st.markdown(f"""
        <div style="background:#1A1035; border:1px solid #2D1B69; border-radius:12px; padding:1.2rem; margin-bottom:1rem;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <p style="font-size:0.7rem; color:#A78BFA; text-transform:uppercase; letter-spacing:0.05em; margin:0 0 0.3rem;">Social Dynamics</p>
                    <p style="font-size:1rem; color:#FFFFFF; margin:0;">Distraction contagion events detected</p>
                </div>
                <p style="font-size:2rem; font-weight:700; color:#F59E0B; margin:0;">{total_contagion}</p>
            </div>
            <p style="font-size:0.8rem; color:#A78BFA; margin:0.5rem 0 0;">
                {"No contagion detected — students maintained independent attention." if total_contagion == 0 else f"Distraction spread between adjacent students {total_contagion} time(s). Consider seating arrangement changes."}
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Methodology
    st.markdown("---")

    # ROW 4: Fatigue Analysis + State Composition per Interval
    c1, c2 = st.columns(2)
    with c1:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        fig.patch.set_facecolor(CHART_COLORS["surface"])
        ax.set_facecolor(CHART_COLORS["bg"])
        ax.plot(df["minutes"], df["blink_rate"], color="#FCD34D", linewidth=1.5, label="Blink Rate")
        ax.axhline(y=25, color=COLORS["danger"], linestyle="--", alpha=0.7, label="Fatigue Threshold")
        ax.set_xlabel("Time (min)", color=CHART_COLORS["text_muted"])
        ax.set_ylabel("Blinks/min", color=CHART_COLORS["text_muted"])
        ax.set_title("Fatigue Analysis", color=CHART_COLORS["text"], fontsize=11)
        ax.set_ylim(0, max(40, df["blink_rate"].max() + 5) if df["blink_rate"].max() > 0 else 40)
        ax.legend(fontsize=8)
        ax.tick_params(colors=CHART_COLORS["text_muted"])
        ax.grid(True, alpha=0.15, color=CHART_COLORS["grid"])
        st.pyplot(fig)
        plt.close(fig)

    with c2:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        fig.patch.set_facecolor(CHART_COLORS["surface"])
        ax.set_facecolor(CHART_COLORS["bg"])
        # State heatmap using seaborn
        import seaborn as sns
        df_copy = df.copy()
        df_copy["interval"] = (df_copy["minutes"] // 5).astype(int) * 5
        df_copy["interval_label"] = df_copy["interval"].apply(lambda x: f"{int(x)}-{int(x+5)} min")
        state_cols_plot = [c for c in ["attentive","highly_engaged","briefly_distracted",
                           "distracted","looking_down_notes","looking_down_extended",
                           "drowsy","yawning"] if c in df_copy.columns]
        if state_cols_plot:
            grouped = df_copy.groupby("interval_label")[state_cols_plot].sum()
            # Normalize to percentages per interval
            row_sums = grouped.sum(axis=1)
            row_sums[row_sums == 0] = 1
            grouped_pct = grouped.div(row_sums, axis=0) * 100
            if not grouped_pct.empty:
                # Rename columns for display
                rename_map = {c: c.replace("_", " ").title()[:12] for c in state_cols_plot}
                grouped_pct = grouped_pct.rename(columns=rename_map)
                sns.heatmap(grouped_pct.T, annot=True, fmt=".0f", cmap="YlOrRd",
                            ax=ax, cbar_kws={'label': '%'},
                            linewidths=0.5, linecolor=CHART_COLORS["bg"])
                ax.set_xlabel("Time Interval", color=CHART_COLORS["text_muted"])
                ax.set_ylabel("")
        ax.set_title("State Heatmap (% per interval)", color=CHART_COLORS["text"], fontsize=11)
        ax.tick_params(colors=CHART_COLORS["text_muted"], labelsize=7)
        st.pyplot(fig)
        plt.close(fig)

    st.markdown("---")
    st.subheader("Methodology & Recommendations")
    c1, c2 = st.columns(2)
    with c1:
        from methodology_report import MethodologyReport
        session_dir = selected_session["dir_path"]
        report = MethodologyReport(session_dir)
        analysis = report.analyze_session_by_id(session_dir, selected_session["session_id"])
        if analysis is None:
            st.info("No event markers. Use keys 1-4 during sessions.")
        else:
            st.markdown(f"**Events:** {analysis['total_events']}")
            st.dataframe(analysis["summary"], use_container_width=True)
            if analysis["best_method"]:
                st.success(f"Best: **{analysis['best_method']}** (+{analysis['best_boost']:.1f}%)")
    with c2:
        from methodology_report import MethodologyReport
        r2 = MethodologyReport(session_dir)
        a2 = r2.analyze_session_by_id(session_dir, selected_session["session_id"])
        recs = r2.generate_recommendations(a2)
        st.markdown("**Recommendations:**")
        for i, rec in enumerate(recs, 1):
            st.markdown(f"{i}. {rec}")
