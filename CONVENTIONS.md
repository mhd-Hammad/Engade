# Engade — Code & File Conventions

## Rules for the entire project. Follow these consistently.

---

## Folder Structure

```
engade/
├── main.py                         # Entry point — ONLY file you run directly
├── config.py                       # All thresholds and settings (single source of truth)
├── requirements.txt                # pip dependencies
├── README.md                       # Project documentation
├── .gitignore                      # Git ignore rules
│
├── core/                           # Core system logic (runs every frame)
│   ├── __init__.py
│   ├── camera.py                   # CameraSource class
│   ├── face_detector.py            # FaceDetector class
│   ├── attention_analyzer.py       # AttentionAnalyzer class (EAR + pose + states)
│   ├── engagement_scorer.py        # EngagementScorer class
│   └── session_manager.py          # SessionManager class (CSV logging)
│
├── features/                       # Advanced features (Phase 3+)
│   ├── __init__.py
│   ├── collective_detection.py     # CollectiveDetector class
│   ├── contagion_tracker.py        # ContagionTracker class
│   ├── decay_model.py              # DecayModel class
│   ├── event_markers.py            # EventMarker class
│   ├── fatigue_predictor.py        # FatiguePredictor class
│   └── note_taking_detector.py     # NoteTakingDetector class
│
├── visualization/                  # All display/output code
│   ├── __init__.py
│   ├── overlay.py                  # OverlayRenderer class (OpenCV drawing)
│   ├── teacher_display.py          # TeacherDisplay class (minimal window)
│   ├── dashboard.py                # Streamlit dashboard (run separately)
│   ├── dashboard_style.py          # Dashboard colors/styling constants
│   └── reports.py                  # ReportGenerator class (matplotlib)
│
├── data/
│   └── sessions/                   # CSV output files (auto-created at runtime)
│
├── tests/
│   ├── demo_scenarios.py           # Fake data generator for testing
│   └── sample_events.py           # Fake event markers for testing
│
└── docs/
    └── presentation_outline.md     # Presentation content
```

---

## File Naming Rules

| Rule | Example | Bad Example |
|------|---------|-------------|
| All Python files: `snake_case.py` | `face_detector.py` | `FaceDetector.py`, `facedetector.py` |
| All folders: `snake_case` (lowercase) | `core/`, `features/` | `Core/`, `Features/` |
| CSV files: `session_YYYY-MM-DD_HH-MM-SS.csv` | `session_2026-05-14_09-30-00.csv` | `data1.csv`, `session.csv` |
| Event files: `events_YYYY-MM-DD_HH-MM-SS.csv` | `events_2026-05-14_09-30-00.csv` | `markers.csv` |
| Documentation: `UPPER_CASE.md` for project docs | `README.md`, `SESSION_LOG.md` | `readme.md` |
| Config files: `lowercase` | `config.py`, `.gitignore` | `Config.py` |

---

## Class Naming Rules

| Rule | Example | Bad Example |
|------|---------|-------------|
| Classes: `PascalCase` | `CameraSource`, `FaceDetector` | `camera_source`, `faceDetector` |
| One class per file | `camera.py` → `CameraSource` | Multiple classes in one file |
| File name matches class (snake_case version) | `face_detector.py` → `FaceDetector` | `detector.py` → `FaceDetector` |

---

## Variable & Function Naming Rules

| Rule | Example | Bad Example |
|------|---------|-------------|
| Variables: `snake_case` | `ear_value`, `face_count` | `earValue`, `FaceCount` |
| Functions/methods: `snake_case` | `calculate_ear()`, `get_frame()` | `calculateEar()`, `GetFrame()` |
| Constants: `UPPER_SNAKE_CASE` | `EAR_THRESHOLD`, `MAX_FACES` | `ear_threshold`, `maxFaces` |
| Private methods: `_leading_underscore` | `_reset_timer()` | `reset_timer_private()` |
| Boolean variables: `is_` or `has_` prefix | `is_drowsy`, `has_face` | `drowsy`, `face_found` |

---

## Import Rules

```python
# Order: stdlib → third-party → our modules
# Blank line between each group

import time                          # 1. Standard library
from datetime import datetime

import cv2                           # 2. Third-party libraries
import numpy as np
import mediapipe as mp

from core.camera import CameraSource        # 3. Our modules
from core.face_detector import FaceDetector
from config import CONFIG
```

---

## Class Structure Template

Every class follows this pattern:

```python
"""
Module description — one line explaining what this file does.
"""

from config import CONFIG


class ClassName:
    """One-line description of what this class does."""

    def __init__(self, param1, param2=None):
        """Initialize with required parameters."""
        self.param1 = param1
        self.param2 = param2
        self._internal_state = []

    def public_method(self, arg):
        """What this method does. Returns what."""
        pass

    def _private_helper(self):
        """Internal helper — not called from outside."""
        pass
```

---

## Config Usage Rule

**NEVER hardcode threshold values in code.** Always import from config.py.

```python
# GOOD
from config import CONFIG
if ear < CONFIG["EAR_THRESHOLD"]:
    ...

# BAD
if ear < 0.2:
    ...
```

---

## Docstring Rules

| Where | Format |
|-------|--------|
| Module (top of file) | `"""One line describing the file."""` |
| Class | `"""One line describing the class."""` |
| Public method | `"""What it does. Returns what."""` |
| Private method | Optional — add if logic is complex |
| Functions | `"""What it does. Args and returns."""` |

Keep docstrings SHORT. One line if possible. Two max.

---

## Git Commit Message Format

```
[Phase X] Short description of what was done

Examples:
[Phase 1] Add CameraSource class with webcam support
[Phase 1] Implement EAR calculation using eye landmarks
[Phase 2] Add state classification with grace periods
[Phase 4] Create session CSV logging every 30 seconds
[Fix] Handle camera disconnection gracefully
[Docs] Update README with usage instructions
```

---

## Error Handling Rules

```python
# Camera errors — catch and log, don't crash
try:
    frame = self.camera.get_frame()
except CameraError as e:
    print(f"[ERROR] Camera: {e}")
    # Attempt reconnection or graceful exit

# MediaPipe returns None — always check
results = self.face_mesh.process(frame)
if results.multi_face_landmarks is None:
    return []  # No faces — return empty, don't crash
```

---

## What Goes Where (Decision Guide)

| "I need to..." | Put it in... |
|----------------|-------------|
| Read camera frames | `core/camera.py` |
| Detect faces / get landmarks | `core/face_detector.py` |
| Calculate EAR, head pose, classify states | `core/attention_analyzer.py` |
| Calculate engagement score | `core/engagement_scorer.py` |
| Log data to CSV | `core/session_manager.py` |
| Detect collective events (laughter, interruption) | `features/collective_detection.py` |
| Track note-taking patterns | `features/note_taking_detector.py` |
| Track fatigue (blink rate) | `features/fatigue_predictor.py` |
| Track engagement decay | `features/decay_model.py` |
| Track contagion spread | `features/contagion_tracker.py` |
| Handle keyboard event markers | `features/event_markers.py` |
| Draw on video frames | `visualization/overlay.py` |
| Show teacher's minimal display | `visualization/teacher_display.py` |
| Generate matplotlib graphs | `visualization/reports.py` |
| Show Streamlit dashboard | `visualization/dashboard.py` |
| Store threshold values | `config.py` |
| Run the whole system | `main.py` |

---

## Rules That Prevent Bugs

1. **One class per file.** No exceptions.
2. **No circular imports.** If A imports B, B cannot import A. Use config.py as shared state.
3. **main.py imports everything, nothing imports main.py.**
4. **features/ modules never import from each other.** They only import from core/ and config.
5. **visualization/ modules never import from features/.** They receive data through main.py.
6. **All file paths use `os.path.join()`** — never hardcode slashes.
7. **CSV files are written with `newline=""` on Windows** — prevents blank row issues.

---

## Data Flow Direction (Who Talks to Whom)

```
config.py ←── imported by everything
    │
main.py ──→ core/ ──→ features/
    │                      │
    └──→ visualization/ ←──┘ (receives data, never calls features directly)
    │
    └──→ data/sessions/ (CSV output)
```

**main.py is the orchestrator.** It calls core modules, passes results to features, then passes everything to visualization. No module talks to another module directly except through main.py.
