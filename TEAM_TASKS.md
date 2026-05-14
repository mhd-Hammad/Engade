# Engade — Team Task Distribution

## Strategy

Member 1 (Lead) builds the entire working system end-to-end. Members 2 and 3 get isolated, plug-in tasks that enhance the project but are NOT required for it to function. If their work is late, incomplete, or missing — the project still runs, demos, and scores full marks.

Their tasks are designed to be:
- Self-contained (no dependencies on each other)
- Non-breaking (plugs into existing code, doesn't modify core)
- Clearly defined (step-by-step, copy-paste friendly)
- Beginner-friendly (basic Python only — loops, dicts, if/else, function calls)

---

## Member 1 (You) — Core System

You build everything that makes the project WORK. This is the critical path.

### Phase 1: Foundation
- [x] Project setup (folder structure, requirements.txt, config.py, git init)
- [ ] `core/camera.py` — CameraSource class
- [ ] `core/face_detector.py` — FaceDetector class (MediaPipe wrapper)
- [ ] `core/attention_analyzer.py` — EAR calculation + head pose estimation
- [ ] `visualization/overlay.py` — basic green boxes + EAR/angle display
- [ ] `main.py` — main loop connecting everything

### Phase 2: Intelligence
- [ ] `core/attention_analyzer.py` — AttentionAnalyzer class (state classification + grace periods)
- [ ] `core/engagement_scorer.py` — EngagementScorer class (weighted scoring + rolling average)
- [ ] Yawning detection (MAR calculation)
- [ ] Colored overlay upgrade (green/yellow/red boxes + state labels + engagement bar)

### Phase 3: Edge Cases
- [ ] `features/note_taking_detector.py` — NoteTakingDetector class
- [ ] `features/collective_detection.py` — CollectiveDetector class
- [ ] Break detection logic
- [ ] Face position tracking (x-coordinate labels)

### Phase 4: Data & Reports
- [ ] `core/session_manager.py` — SessionManager class (CSV logging)
- [ ] Data accumulator (frame-by-frame → 30-sec intervals)
- [ ] `visualization/reports.py` — ReportGenerator (4 matplotlib graphs)
- [ ] Summary statistics output

### Phase 5: Dashboard
- [ ] `visualization/teacher_display.py` — TeacherDisplay (minimal OpenCV window)
- [ ] `visualization/dashboard.py` — Streamlit dashboard (all pages)

### Phase 6: Unique Intelligence
- [ ] `features/event_markers.py` — EventMarker class
- [ ] `features/fatigue_predictor.py` — FatiguePredictor class
- [ ] `features/decay_model.py` — DecayModel class
- [ ] `features/contagion_tracker.py` — ContagionTracker class
- [ ] Methodology effectiveness report
- [ ] Auto-generated recommendations

---

## Member 2 — Config + Documentation + Dashboard Styling

### Task 2A: Configuration File (`config.py`)

**What to do:** Create a Python file that stores all threshold values as a dictionary.

**File:** `config.py`

```python
"""
Engade Configuration — All adjustable thresholds and settings.
Change values here to tune the system's sensitivity.
"""

CONFIG = {
    # Eye Aspect Ratio
    "EAR_THRESHOLD": 0.2,              # Below this = eyes closed
    "BLINK_DURATION_MAX": 0.5,         # Seconds — normal blink duration

    # Head Pose
    "YAW_THRESHOLD": 20,               # Degrees — beyond this = looking away
    "PITCH_DOWN_THRESHOLD": -15,        # Degrees — below this = looking down

    # Grace Periods (seconds)
    "DISTRACTION_GRACE": 3,            # Brief look-away ignored
    "FULL_DISTRACTION_TIME": 8,        # After this = definitely distracted
    "DROWSY_DURATION": 3,              # Eyes closed this long = drowsy
    "NOTE_TAKING_GRACE": 10,           # Brief down-look = probably notes
    "EXTENDED_DOWN_TIME": 30,          # Too long down = not notes
    "HIGHLY_ENGAGED_TIME": 60,         # Continuous attention for "highly engaged"

    # Engagement Weights
    "WEIGHT_ATTENTIVE": 1.0,
    "WEIGHT_HIGHLY_ENGAGED": 1.0,
    "WEIGHT_LOOKING_DOWN_NOTES": 0.7,
    "WEIGHT_BRIEFLY_DISTRACTED": 0.5,
    "WEIGHT_DISTRACTED": 0.2,
    "WEIGHT_YAWNING": 0.1,
    "WEIGHT_DROWSY": 0.0,

    # Scoring
    "ROLLING_AVERAGE_FRAMES": 50,      # ~3 seconds at 15fps
    "CSV_LOG_INTERVAL": 30,            # Seconds between CSV writes

    # Collective Detection
    "COLLECTIVE_THRESHOLD": 0.7,       # 70% of faces for collective event
    "BREAK_TIMEOUT": 30,               # Seconds with 0 faces = break

    # Fatigue
    "FATIGUE_BLINK_RATE": 25,          # Blinks/min threshold
    "CRITICAL_BLINK_RATE": 30,         # Severe fatigue threshold

    # Yawning
    "MAR_THRESHOLD": 0.6,              # Mouth aspect ratio for yawn
    "YAWN_DURATION_MIN": 2,            # Minimum seconds for yawn
    "YAWN_DURATION_MAX": 4,            # Maximum seconds for yawn

    # Camera
    "CAMERA_SOURCE": 0,                # 0=webcam, 1=DroidCam, or URL string
    "MAX_FACES": 5,
    "DETECTION_CONFIDENCE": 0.5,

    # Display
    "TEACHER_DISPLAY_UPDATE": 3,       # Seconds between teacher display refresh
}
```

**How to test:** Run `python -c "from config import CONFIG; print(CONFIG['EAR_THRESHOLD'])"` — should print `0.2`.

---

### Task 2B: README.md

**What to do:** Create the project README with installation instructions, usage guide, and project description.

**File:** `README.md`

Write a README that includes:
1. Project title: **Engade** with tagline
2. What it does (2-3 sentences)
3. Installation steps:
   ```
   pip install opencv-python mediapipe numpy pandas matplotlib streamlit
   ```
4. How to run: `python main.py`
5. How to run dashboard: `streamlit run visualization/dashboard.py`
6. Keyboard shortcuts table (Q, B, D, A, L, S)
7. Project structure (copy from PROJECT_DECISIONS.md)
8. Team members section
9. Technologies used (list with one-line descriptions)

---

### Task 2C: Streamlit Dashboard Styling (After Phase 5 is built)

**What to do:** Make the Streamlit dashboard look professional. Member 1 will build the working dashboard — you make it pretty.

**File:** `visualization/dashboard_style.py` (helper file that Member 1 imports)

```python
"""
Dashboard styling constants for Engade Streamlit dashboard.
"""

# Color palette
COLORS = {
    "primary": "#2E86AB",        # Blue — main brand color
    "success": "#28A745",        # Green — attentive/good
    "warning": "#FFC107",        # Yellow — partial attention
    "danger": "#DC3545",         # Red — distracted/drowsy
    "info": "#17A2B8",           # Cyan — collective events
    "dark": "#343A40",           # Dark gray — text
    "light": "#F8F9FA",         # Light gray — backgrounds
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

# Engagement level thresholds and labels
ENGAGEMENT_LEVELS = {
    "EXCELLENT": {"min": 80, "color": "#28A745", "emoji": "🟢"},
    "GOOD": {"min": 60, "color": "#FFC107", "emoji": "🟡"},
    "DECLINING": {"min": 40, "color": "#FD7E14", "emoji": "🟠"},
    "LOW": {"min": 20, "color": "#DC3545", "emoji": "🔴"},
    "CRITICAL": {"min": 0, "color": "#6F42C1", "emoji": "⚫"},
}

# Page configuration
PAGE_CONFIG = {
    "page_title": "Engade — Classroom Engagement Analytics",
    "page_icon": "📊",
    "layout": "wide",
}

# Custom CSS for Streamlit
CUSTOM_CSS = """
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #F8F9FA;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .engagement-high { color: #28A745; }
    .engagement-mid { color: #FFC107; }
    .engagement-low { color: #DC3545; }
</style>
"""


def get_engagement_level(score):
    """Return the engagement level label and color for a given score."""
    if score >= 80:
        return "EXCELLENT", COLORS["success"]
    elif score >= 60:
        return "GOOD", COLORS["warning"]
    elif score >= 40:
        return "DECLINING", COLORS["warning"]
    elif score >= 20:
        return "LOW", COLORS["danger"]
    else:
        return "CRITICAL", COLORS["danger"]


def get_state_color(state):
    """Return the color for a given attention state."""
    return STATE_COLORS.get(state, "#6C757D")
```

**How to test:** Run `python -c "from visualization.dashboard_style import get_engagement_level; print(get_engagement_level(75))"` — should print `('GOOD', '#FFC107')`.

---

## Member 3 — Test Scenarios + Sample Data + Documentation Support

### Task 3A: Demo Scenario Scripts (`tests/demo_scenarios.py`)

**What to do:** Create a script that generates FAKE session data (CSV files) for testing the dashboard and reports WITHOUT needing a camera.

**File:** `tests/demo_scenarios.py`

```python
"""
Generate fake session CSV data for testing reports and dashboard.
Run this to create sample sessions without needing a camera.
"""

import csv
import os
import random
from datetime import datetime, timedelta


def generate_session(filename, duration_minutes=30, scenario="normal"):
    """
    Generate a fake session CSV file.
    
    Args:
        filename: Output CSV file path
        duration_minutes: How long the fake session lasts
        scenario: One of "normal", "declining", "excellent", "boring"
    """
    
    # CSV columns (same as real session)
    headers = [
        "timestamp", "total_faces", "attentive", "highly_engaged",
        "briefly_distracted", "distracted", "looking_down_notes",
        "looking_down_extended", "drowsy", "yawning",
        "engagement_score", "blink_rate", "collective_event"
    ]
    
    rows = []
    start_time = datetime.now() - timedelta(minutes=duration_minutes)
    intervals = duration_minutes * 2  # One row per 30 seconds
    
    for i in range(intervals):
        timestamp = start_time + timedelta(seconds=i * 30)
        total_faces = random.randint(3, 5)
        
        # Generate state counts based on scenario
        if scenario == "normal":
            engagement = 70 + random.randint(-15, 10) - (i * 0.3)
        elif scenario == "declining":
            engagement = 85 - (i * 1.5) + random.randint(-5, 5)
        elif scenario == "excellent":
            engagement = 85 + random.randint(-10, 10)
        elif scenario == "boring":
            engagement = 40 + random.randint(-10, 10)
        else:
            engagement = 60 + random.randint(-20, 20)
        
        # Clamp engagement between 0 and 100
        engagement = max(0, min(100, engagement))
        
        # Distribute faces into states based on engagement
        attentive = int(total_faces * (engagement / 100))
        remaining = total_faces - attentive
        distracted = random.randint(0, remaining)
        drowsy = remaining - distracted
        
        row = {
            "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "total_faces": total_faces,
            "attentive": attentive,
            "highly_engaged": 1 if engagement > 80 else 0,
            "briefly_distracted": random.randint(0, 1),
            "distracted": distracted,
            "looking_down_notes": random.randint(0, 1),
            "looking_down_extended": 0,
            "drowsy": drowsy,
            "yawning": 1 if random.random() < 0.1 else 0,
            "engagement_score": round(engagement, 1),
            "blink_rate": random.randint(15, 30),
            "collective_event": "none"
        }
        
        # Add occasional collective events
        if random.random() < 0.05:
            row["collective_event"] = random.choice(["laughter", "interruption"])
        
        rows.append(row)
    
    # Write CSV
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"Generated: {filename} ({duration_minutes} min, {scenario} scenario)")


def generate_all_scenarios():
    """Generate one CSV for each scenario type."""
    scenarios = ["normal", "declining", "excellent", "boring"]
    
    for scenario in scenarios:
        filename = f"data/sessions/demo_{scenario}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        generate_session(filename, duration_minutes=30, scenario=scenario)
    
    print("\nAll demo sessions generated in data/sessions/")
    print("You can now test the dashboard with: streamlit run visualization/dashboard.py")


if __name__ == "__main__":
    generate_all_scenarios()
```

**How to test:** Run `python tests/demo_scenarios.py` — should create 4 CSV files in `data/sessions/`.

---

### Task 3B: Project Presentation Slides Content (`docs/presentation_outline.md`)

**What to do:** Write the content/outline for the project presentation. Not the slides themselves — just the text and structure.

**File:** `docs/presentation_outline.md`

Write an outline with these slides:
1. **Title slide** — Engade name, tagline, team members
2. **Problem** — Teachers can't monitor 30+ faces (2-3 bullet points)
3. **Solution** — What Engade does (2-3 bullet points)
4. **How it works** — Data flow diagram (Camera → MediaPipe → Classification → Score)
5. **States we detect** — Table of 8 states with detection method
6. **Edge cases** — 3 examples (laughter, notes, interruption)
7. **Live demo** — What to show (face boxes, state changes, engagement score)
8. **Reports** — Screenshot descriptions of 4 graphs
9. **Dashboard** — Screenshot descriptions of Streamlit pages
10. **Unique features** — Top 5 differentiators
11. **Tech stack** — Libraries table
12. **CLO coverage** — How each CLO is met
13. **Future work** — 3-4 documented extensions
14. **Q&A**

---

### Task 3C: Sample Event Markers Data (`tests/sample_events.py`)

**What to do:** Create a helper that generates fake event marker data for testing the methodology effectiveness report.

**File:** `tests/sample_events.py`

```python
"""
Generate sample event marker data for testing methodology reports.
"""

import csv
import os
from datetime import datetime, timedelta
import random


def generate_event_markers(filename, session_duration_minutes=30):
    """
    Generate fake event markers as if a teacher pressed keys during a session.
    """
    
    headers = ["timestamp", "event_type", "engagement_before", "engagement_after"]
    
    events = []
    start_time = datetime.now() - timedelta(minutes=session_duration_minutes)
    
    # Simulate teacher pressing keys at various points
    event_schedule = [
        (3, "question"),      # Question at 3 min
        (7, "slide_change"),  # Slide at 7 min
        (10, "question"),     # Question at 10 min
        (14, "activity"),     # Activity at 14 min
        (18, "break"),        # Break at 18 min
        (22, "question"),     # Question at 22 min
        (25, "discussion"),   # Discussion at 25 min
        (28, "slide_change"), # Slide at 28 min
    ]
    
    for minute, event_type in event_schedule:
        timestamp = start_time + timedelta(minutes=minute)
        
        # Simulate engagement before/after
        base_engagement = 75 - (minute * 0.5)  # Slowly declining
        engagement_before = base_engagement + random.randint(-5, 5)
        
        # Different events have different boosts
        boosts = {
            "question": random.randint(8, 18),
            "activity": random.randint(12, 22),
            "break": random.randint(15, 25),
            "discussion": random.randint(5, 15),
            "slide_change": random.randint(2, 8),
        }
        
        engagement_after = engagement_before + boosts.get(event_type, 5)
        engagement_after = min(100, engagement_after)
        
        events.append({
            "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "event_type": event_type,
            "engagement_before": round(engagement_before, 1),
            "engagement_after": round(engagement_after, 1),
        })
    
    # Write CSV
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(events)
    
    print(f"Generated event markers: {filename}")


if __name__ == "__main__":
    filename = f"data/sessions/events_demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    generate_event_markers(filename)
```

**How to test:** Run `python tests/sample_events.py` — should create a CSV with 8 event rows.

---

## Summary Table

| Member | Tasks | Critical to Project? | If Not Done? |
|--------|-------|---------------------|--------------|
| **Member 1 (You)** | Entire core system (all 6 phases) | YES — everything depends on this | Project doesn't exist |
| **Member 2** | config.py, README.md, dashboard styling | NO — nice to have | You hardcode config values, skip README, dashboard works without styling |
| **Member 3** | Demo data generator, presentation outline, sample events | NO — nice to have | You generate test data yourself in 5 min, write slides yourself |

---

## Deadlines for Members 2 & 3

Give them these deadlines (adjust based on your actual timeline):

| Task | Deadline | Why |
|------|----------|-----|
| config.py | End of Week 1 | You need it early so you can import from it |
| README.md | End of Week 2 | Not urgent, just needs to exist before submission |
| demo_scenarios.py | End of Week 2 | You need it to test dashboard |
| sample_events.py | End of Week 2 | You need it to test methodology report |
| dashboard_style.py | End of Week 3 | Only matters after dashboard is built |
| presentation_outline.md | End of Week 3 | Only matters before final presentation |

---

## How Their Code Plugs Into Yours

### config.py (Member 2)
You import it like this in your code:
```python
from config import CONFIG

ear_threshold = CONFIG["EAR_THRESHOLD"]
```
**If they don't deliver:** You just define the values directly in your files.

### dashboard_style.py (Member 2)
You import it in dashboard.py:
```python
from visualization.dashboard_style import COLORS, get_engagement_level, CUSTOM_CSS
```
**If they don't deliver:** Dashboard works fine with default Streamlit colors.

### demo_scenarios.py (Member 3)
You run it to get test CSVs:
```python
python tests/demo_scenarios.py
```
**If they don't deliver:** You create one CSV manually or record a 2-min real session.

### sample_events.py (Member 3)
You run it to get test event data:
```python
python tests/sample_events.py
```
**If they don't deliver:** You type 5 rows into a CSV by hand.

---

## What Members 2 & 3 Need Installed

Just Python. That's it. Their tasks don't need OpenCV, MediaPipe, or any special library.

```
# They only need:
python (3.10+)
```

For Member 2's dashboard_style.py testing, they'd need streamlit installed, but they can test the functions without it.

---

## Communication Plan

1. You build Phase 1-2 first (the system works)
2. Give Member 2 the config.py task immediately (they can do it day 1)
3. Give Member 3 the demo_scenarios.py task after you've defined the CSV format (after Phase 4 session_manager is written)
4. Their other tasks can wait until later weeks
5. If they ask "what should I do?" — point them to this document

---

## Viva Preparation — What Each Person Should Know

### Member 1 (You)
- Everything. You built it. You can explain any line of code.

### Member 2 Should Be Able to Explain:
- What each threshold in config.py means
- Why thresholds are configurable (different classrooms, different teachers)
- What the dashboard shows and why each page matters
- The color scheme choices and what they represent

### Member 3 Should Be Able to Explain:
- What the CSV columns mean
- How the demo data simulates different scenarios (normal, declining, excellent, boring)
- What event markers are and how they correlate with engagement
- The presentation flow and key talking points

---

## If They Ask "This Is Too Easy / I Want More"

Give them these bonus tasks (still non-critical):

### Member 2 Bonus:
- Add a `config_validator.py` that checks all CONFIG values are within valid ranges
- Create a `.env` file approach for camera source selection
- Write docstrings for every function in the project

### Member 3 Bonus:
- Create a `tests/test_ear.py` that tests EAR calculation with known landmark positions
- Write a `CONTRIBUTING.md` with code style guidelines
- Create a video script for a 2-minute project demo recording


---

## Phase-Aligned Task Assignment Timeline

This is EXACTLY when to hand each task to your teammates, mapped to YOUR progress through the phases. Don't give them everything at once — they'll get confused. Drip-feed tasks as you reach each phase.

---

### When You Start Phase 1 (Foundation)

**Immediately assign to Member 2:**
| Task | What to tell them |
|------|-------------------|
| `config.py` | "Here's the exact code — type it into a file called config.py in the project root. Change nothing. Test it with the one-liner I gave you." |

**Member 3:** Nothing yet. Tell them "I'll have work for you in a few days."

**Why this timing:** You need config.py to import from on day 1. It's a dictionary — they can't mess it up.

---

### When You Finish Phase 1 (Face detection working)

**Assign to Member 2:**
| Task | What to tell them |
|------|-------------------|
| `README.md` | "The project structure exists now. Write the README using the template I gave you. Here's the folder structure to include: [send them the tree output]." |

**Member 3:** Still nothing. They need the CSV format which doesn't exist until Phase 4.

**Why this timing:** README makes sense now because the project structure is real. They can see the folders.

---

### When You Start Phase 4 (Data & Reports)

**This is the key moment for Member 3.**

**Assign to Member 3:**
| Task | What to tell them |
|------|-------------------|
| `tests/demo_scenarios.py` | "Here's the exact code. Put it in tests/demo_scenarios.py. Run it with `python tests/demo_scenarios.py`. It should create 4 CSV files in data/sessions/. Send me a screenshot when it works." |
| `tests/sample_events.py` | "Same thing — here's the code, put it in tests/sample_events.py, run it, send screenshot." |

**Why this timing:** You've just written session_manager.py with the CSV column format. Their fake data generator matches YOUR columns exactly. If you gave it earlier, the columns might change and their code would be wrong.

---

### When You Start Phase 5 (Dashboard)

**Assign to Member 2:**
| Task | What to tell them |
|------|-------------------|
| `visualization/dashboard_style.py` | "Here's the styling file. Put it in visualization/dashboard_style.py. I'll import it into the dashboard." |

**Why this timing:** The dashboard exists now. They can see what it looks like and understand why colors/styling matter.

---

### When You Start Phase 6 (Final phase)

**Assign to Member 3:**
| Task | What to tell them |
|------|-------------------|
| `docs/presentation_outline.md` | "Write the presentation outline. Here are the 14 slides we need. Use the PROJECT_DECISIONS.md for content — just reorganize it into slide format." |

**Member 2:** Ask them to review README.md and add any missing info now that the project is nearly complete.

**Why this timing:** The project is almost done. They can describe the full system accurately.

---

### Summary: Phase → Task Assignment Map

```
YOUR PROGRESS              MEMBER 2 GETS              MEMBER 3 GETS
─────────────────────────────────────────────────────────────────────
Phase 1 START        →     config.py                   (nothing)
Phase 1 END          →     README.md                   (nothing)
Phase 2              →     (working on README)         (nothing)
Phase 3              →     (should be done by now)     (nothing)
Phase 4 START        →     —                           demo_scenarios.py
                                                       sample_events.py
Phase 5 START        →     dashboard_style.py          (should be done)
Phase 6 START        →     README review/update        presentation_outline.md
SUBMISSION           →     ALL DONE                    ALL DONE
```

---

### What To Do If They're Late

| Situation | Your action | Time cost to you |
|-----------|-------------|-----------------|
| Member 2 hasn't done config.py | Copy-paste it yourself from TEAM_TASKS.md | 2 minutes |
| Member 2 hasn't done README | Write a minimal 20-line README | 10 minutes |
| Member 2 hasn't done dashboard_style.py | Use default Streamlit colors | 0 minutes |
| Member 3 hasn't done demo_scenarios.py | Run a 2-min real session for test data | 3 minutes |
| Member 3 hasn't done sample_events.py | Type 5 rows into a CSV manually | 2 minutes |
| Member 3 hasn't done presentation outline | Write bullet points yourself | 15 minutes |

**Worst case total if BOTH do nothing:** ~32 minutes of extra work for you. The project still works perfectly.

---

### How To Hand Off Tasks (Copy-Paste Messages)

#### Message to Member 2 (Day 1):
```
Hey, here's your first task for Engade.

Create a file called config.py in the project root folder.
Copy this code exactly:

[paste the config.py code from TEAM_TASKS.md]

Test it by running this in terminal:
python -c "from config import CONFIG; print(CONFIG['EAR_THRESHOLD'])"

It should print 0.2. Send me a screenshot when done.
That's it for now — I'll have more for you in a few days.
```

#### Message to Member 3 (When you reach Phase 4):
```
Hey, ready for your task.

1. Create a folder: tests/
2. Create a file inside it: tests/demo_scenarios.py
3. Copy this code exactly:

[paste the demo_scenarios.py code from TEAM_TASKS.md]

4. Run it: python tests/demo_scenarios.py
5. Check that 4 CSV files appeared in data/sessions/
6. Send me a screenshot of the terminal output + the files.

That's it. Don't change anything in the code.
```

---

### Golden Rule

**Never give them a task that requires understanding the system.** Every task they get is:
- "Here's the code, put it in this file, run this command, send screenshot"
- OR "Write text about X using this reference document"

They don't need to understand MediaPipe, OpenCV, EAR, or head pose. They just need to follow instructions.
