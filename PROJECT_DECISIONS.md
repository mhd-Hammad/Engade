# AI-Based Classroom Engagement Monitoring System — Complete Project Decisions

## What This Document Is

This is everything we discussed and decided. Not a proposal. Not a spec. This is the ground truth of what we're building, why, how, what problems we'll face, and how we'll handle them.

---

## The Problem We're Solving

Teachers operate blind. They have no objective, real-time feedback on whether their teaching is working. They discover engagement problems from exam failures — weeks or months too late.

A teacher cannot simultaneously teach AND observe 30+ faces for micro-signals of disengagement. By the time they notice students are lost, the damage is done.

Universities have no data on which teaching methods actually hold attention. They rely on end-of-semester surveys that students fill randomly and dishonestly.

---

## What We're Building

An intelligent classroom analytics system that transforms observable student behaviour into actionable teaching insights using computer vision and temporal pattern analysis.

It is NOT:
- An attendance system
- A surveillance tool
- A psychological emotion detector
- A student punishment system

It IS:
- A teacher feedback tool
- An engagement estimation system based on observable physical signals
- A methodology effectiveness analyzer
- A privacy-respecting, anonymous, aggregate analytics system

---

## Who Uses This

### Level 1: Individual Teacher
- Gets real-time engagement awareness during lectures
- Gets post-lecture effectiveness reports
- Learns which of their teaching methods work best
- Identifies optimal break timing

### Level 2: Department/University
- Compares teaching methodologies across teachers (same subject, same students)
- Identifies which methods work for which subjects
- Data-driven teaching improvement decisions

### Level 3: Future/Documented Only
- SaaS product for schools
- LMS integration
- Multi-camera full classroom deployment

---

## Core Principle — What We Claim vs What We Don't

WE CLAIM: "This student's head has been turned 30 degrees away from the screen for 10 seconds" — a geometric fact.

WE DON'T CLAIM: "This student is bored" — a psychological inference.

We estimate engagement states from physical facial features using geometric analysis. We do not claim to read minds or detect true psychological states.

---

## Technical Stack — Everything We Use

| Component | Library/Tool | Version | Cost |
|-----------|-------------|---------|------|
| Language | Python 3.10+ | Latest stable | Free |
| Computer Vision | opencv-python | Latest | Free |
| Face Landmarks (AI Model) | mediapipe | Latest | Free |
| Numerical Computing | numpy | Latest | Free |
| Data Handling | pandas | Latest | Free |
| Graphs/Charts | matplotlib | Latest | Free |
| Web Dashboard | streamlit | Latest | Free |
| Emotion Layer (OPTIONAL) | deepface | Latest | Free |
| Version Control | Git + GitHub | — | Free |
| Camera Connection | DroidCam (USB) | Free version | Free |
| Phone Camera | Google Pixel 6 | — | Already owned |
| Laptop | Ryzen 5 7000, 8GB RAM, 256GB | — | Already owned |

Total cost: Zero. No paid tools, no API keys, no cloud services.

Install command:
```
pip install opencv-python mediapipe numpy pandas matplotlib streamlit
```
Optional: `pip install deepface` (only if adding emotion layer)

---

## Libraries — Detailed Breakdown (What Each One Does For Us)

### 1. opencv-python (OpenCV)
- **What it is:** Open-source computer vision library
- **What it gives us:**
  - Camera access (`VideoCapture`) — reads frames from webcam/DroidCam/IP stream
  - Image manipulation — resize, color conversion (BGR to RGB for MediaPipe)
  - Drawing functions — rectangles, text, lines on frames (our overlay)
  - `solvePnP` — solves head pose estimation from 3D-2D point correspondence
  - Video display (`imshow`) — shows live feed window
  - Keyboard input (`waitKey`) — captures event marker key presses
- **Data it provides:** Raw frame (numpy array, shape 480×720×3), head rotation/translation vectors
- **License:** Apache 2.0 (free)
- **Why we can't skip it:** It's the backbone — camera input, display output, and head pose math all depend on it

### 2. mediapipe
- **What it is:** Google's ML framework with pre-trained models for face/hand/pose
- **What it gives us:**
  - Face Mesh solution — detects face and returns 468 landmark points
  - Each landmark has (x, y, z) normalized coordinates
  - Works on CPU at 25-30 fps
  - Handles multiple faces simultaneously
- **Data it provides:** 468 landmarks per face — we use:
  - 6 points around each eye (landmarks 33, 160, 158, 133, 153, 144 for left; 362, 385, 387, 263, 373, 380 for right) → for EAR
  - 6 anchor points (nose tip 1, chin 152, left eye corner 33, right eye corner 263, left mouth 61, right mouth 291) → for head pose
  - Lip landmarks (13, 14, 78, 308) → for mouth aspect ratio (yawning/laughter)
- **License:** Apache 2.0 (free)
- **Why we can't skip it:** This IS the AI. Without it, we have no facial feature extraction.

### 3. numpy
- **What it is:** Numerical computing library for Python
- **What it gives us:**
  - Fast array operations on landmark coordinates
  - Distance calculations (Euclidean distance for EAR)
  - Matrix operations for solvePnP
  - Statistical functions (mean, std for rolling averages)
- **Data it provides:** Computed values — EAR float, angle floats, averages
- **License:** BSD (free)
- **Why we can't skip it:** Every mathematical calculation uses numpy arrays

### 4. pandas
- **What it is:** Data manipulation and analysis library
- **What it gives us:**
  - DataFrame structure for session data
  - CSV read/write operations
  - Aggregation (groupby for interval breakdowns)
  - Statistical summaries (mean, max, min per interval)
  - Time-series operations
- **Data it provides:** Structured session data, interval summaries, comparison tables
- **License:** BSD (free)
- **Why we can't skip it:** All post-session analysis and CSV handling depends on it

### 5. matplotlib
- **What it is:** Plotting and visualization library
- **What it gives us:**
  - Line charts (engagement timeline, fatigue curve)
  - Pie charts (state distribution)
  - Bar charts (methodology effectiveness)
  - Stacked area charts (state composition over time)
  - Heatmaps (interval color coding)
  - Annotations and markers on graphs
- **Data it provides:** Visual graph images (displayed or saved as PNG/PDF)
- **License:** PSF-based (free)
- **Why we can't skip it:** All end-of-session graphs use this

### 6. streamlit
- **What it is:** Web app framework for data dashboards
- **What it gives us:**
  - Browser-based dashboard (runs on localhost)
  - Auto-refresh capability
  - Metric cards (big numbers with delta)
  - Interactive tables
  - Chart integration (works with matplotlib and has its own charts)
  - Multi-page layout
  - No HTML/CSS/JS knowledge needed
- **Data it provides:** The post-session dashboard UI (8 pages)
- **License:** Apache 2.0 (free)
- **Why we use it:** Makes the output look like a real product, not a terminal printout

### 7. deepface (OPTIONAL — Extension Only)
- **What it is:** Face analysis library with pre-trained emotion models
- **What it gives us:**
  - Emotion classification: happy, sad, angry, surprise, neutral, fear, disgust
  - We simplify to: interested (happy/surprise), confused (sad + looking at screen)
- **Data it provides:** Emotion label string + confidence scores per face
- **License:** MIT (free)
- **Why it's optional:** Slow on CPU (~300-500ms per call). Core system works perfectly without it. Added only as bonus layer.
- **If used:** Run every 20 frames only, cache result between runs

---

## Open-Source Models We Use

### Model 1: MediaPipe Face Mesh (PRIMARY — Project Depends On This)

| Property | Detail |
|----------|--------|
| Developer | Google Research |
| Model type | Convolutional Neural Network (CNN) |
| Architecture | MobileNetV2-based encoder + custom decoder |
| Input | RGB image (any resolution, internally resized) |
| Output | 468 3D facial landmark coordinates (x, y, z per point) |
| Inference speed | 25-30 fps on CPU (Ryzen 5) |
| Model size | ~2MB |
| Training data | Large-scale face dataset (not publicly disclosed) |
| Accuracy | Sub-pixel accuracy for frontal faces |
| Limitations | Degrades beyond 45° profile angle, needs reasonable lighting |
| License | Apache 2.0 |
| How we use it | Extract eye landmarks for EAR, face anchor points for head pose, lip landmarks for mouth ratio |
| What makes it "AI" | It's a trained deep neural network performing real-time inference — that IS deep learning in production |

### Model 2: OpenCV DNN Face Detector (Backup/Alternative)

| Property | Detail |
|----------|--------|
| Developer | OpenCV team (based on SSD architecture) |
| Model type | Single Shot Detector (SSD) with ResNet-10 backbone |
| Input | RGB image |
| Output | Bounding boxes around detected faces + confidence scores |
| Speed | 30+ fps on CPU |
| Model size | ~10MB (Caffe model) |
| License | BSD (free) |
| How we might use it | As fallback face detector if MediaPipe has issues, or for initial face region detection |

### Model 3: DeepFace Emotion Model (OPTIONAL)

| Property | Detail |
|----------|--------|
| Developer | Community (wraps multiple backends) |
| Default backend | VGG-Face / Facenet / OpenFace (configurable) |
| Emotion model | Custom CNN trained on FER-2013 dataset |
| Input | Cropped face image (224×224) |
| Output | 7 emotion probabilities (happy, sad, angry, surprise, neutral, fear, disgust) |
| Speed | ~300-500ms per face on CPU |
| Accuracy | ~65-70% on FER-2013 (limited in real-world conditions) |
| Limitations | Trained on posed/actor photos, less reliable on natural expressions |
| License | MIT (free) |
| How we use it | Run every 20 frames, map happy→interested, sad→confused. Bonus layer only. |

---

## Data Flow — Which Library Provides What

```
CAMERA (OpenCV)
│
├── Raw frame (numpy array, 480×720×3 pixels)
│
▼
MEDIAPIPE
│
├── 468 landmark points per face (x, y, z floats)
│   ├── Eye landmarks (12 points) ──→ NUMPY ──→ EAR value (float)
│   ├── Face anchors (6 points) ──→ OPENCV solvePnP ──→ Yaw, Pitch angles (floats)
│   └── Lip landmarks (4 points) ──→ NUMPY ──→ Mouth Aspect Ratio (float)
│
▼
OUR CLASSIFICATION LOGIC (Pure Python + NumPy)
│
├── State label per face ("attentive", "distracted", etc.)
├── Engagement score (float, 0-100%)
├── Blink count (integer)
├── Contagion events (list)
├── Collective state (string or None)
│
▼
OUTPUTS
├── OPENCV ──→ Live video overlay (boxes, labels, score)
├── PANDAS ──→ CSV file (one row per 30 seconds)
├── MATPLOTLIB ──→ End-of-session graphs (PNG/display)
└── STREAMLIT ──→ Browser dashboard (localhost)
```

---

## What We Build vs What Libraries Give Us

| Component | Library does it | We build it |
|-----------|----------------|-------------|
| Camera access | ✓ (OpenCV) | — |
| Face detection + landmarks | ✓ (MediaPipe CNN) | — |
| EAR formula | — | ✓ (our math) |
| Head pose angles | Partially (OpenCV solvePnP) | ✓ (we set up the 3D model points) |
| State classification logic | — | ✓ (our algorithm) |
| Grace periods + temporal tracking | — | ✓ (our design) |
| Weighted engagement scoring | — | ✓ (our formula) |
| Note-taking pattern detection | — | ✓ (our pattern logic) |
| Collective event detection | — | ✓ (our threshold logic) |
| Contagion tracking | — | ✓ (our spatial-temporal logic) |
| Fatigue prediction | — | ✓ (our blink rate analysis) |
| Engagement decay model | — | ✓ (our continuous scoring) |
| Event marker system | — | ✓ (our keyboard handling + correlation) |
| Methodology effectiveness report | — | ✓ (our analysis logic) |
| Auto-generated recommendations | — | ✓ (our rule-based insights) |
| Dashboard layout + design | Partially (Streamlit widgets) | ✓ (our page structure + content) |
| CSV format + logging | Partially (Pandas I/O) | ✓ (our schema + timing) |
| All graphs | Partially (Matplotlib rendering) | ✓ (our data selection + formatting) |

**Key point for viva:** Libraries handle low-level operations (reading camera, detecting faces, drawing charts). ALL intelligence, logic, and decision-making is our code.

---

## Camera Strategy

| Phase | Camera Source | Code Change |
|-------|-------------|-------------|
| Development/Testing | Laptop webcam | `cv2.VideoCapture(0)` |
| Demo/Final | Pixel 6 via DroidCam USB | `cv2.VideoCapture(1)` |
| Backup option | Pixel 6 via IP Webcam WiFi | `cv2.VideoCapture("http://IP:8080/video")` |

DroidCam USB = near-zero latency, no buffering issues, phone appears as regular webcam.

Resolution: 480p-720p (sufficient for face detection, smooth streaming).

Camera positioning: Phone on tripod/propped up, 1.5-2m from students, slightly above eye level, facing students from front.

Realistic coverage: 2-4 faces reliably. Not 30 students — documented as hardware limitation.

---

## How Frame Processing Works (No Memory Issues)

The phone streams continuous live video at 30fps. The laptop processes ONE frame at a time and discards it immediately. There is no queue, no pile-up, no memory growth.

- At any moment: only 1 frame in memory (~3MB)
- Frames we can't process in time: silently skipped (OpenCV gives latest available)
- Memory usage: ~50-100MB constant, whether session is 1 minute or 5 hours
- A 45-minute session produces ~5KB of CSV data

If processing is slower than input (e.g., DeepFace running), we simply get fewer fps — video looks slightly choppier but no crash, no memory issue.

---

## All States We Detect

### Primary States (one per face, every frame)

| # | State | Detection Method | Engagement Weight |
|---|-------|-----------------|-------------------|
| 1 | Attentive | Face forward (yaw <20°, pitch >-15°) + eyes open (EAR >0.2) | 1.0 |
| 2 | Highly Engaged | Attentive continuously for >60 seconds | 1.0 |
| 3 | Briefly Distracted | Head turned >20° for 3-8 seconds | 0.5 |
| 4 | Distracted | Head turned >20° for >8 seconds | 0.2 |
| 5 | Looking Down (Notes) | Pitch <-15° + up-down alternation pattern detected | 0.7 |
| 6 | Looking Down (Extended) | Pitch <-15° continuously >30 seconds, no alternation | 0.2 |
| 7 | Drowsy | EAR <0.2 for >3 seconds | 0.0 |
| 8 | Yawning | Mouth aspect ratio >0.6 for 2-4 seconds | 0.1 |

### Collective States (whole class, override individual scoring)

| # | State | Detection Method | Effect on Scoring |
|---|-------|-----------------|-------------------|
| 9 | Class Reaction (Laughter) | 70%+ mouths open simultaneously | Don't penalize — positive event |
| 10 | External Interruption | 70%+ heads turn same direction suddenly | Pause scoring entirely |
| 11 | Group Discussion | Teacher marks 'D' OR 70%+ faces turn toward neighbors | Switch to participation mode |
| 12 | Break | 0 faces detected for >30 seconds | Pause scoring, measure recovery after |

### Predictive Signals (tracked, not a "state")

| # | Signal | Detection | Output |
|---|--------|-----------|--------|
| 13 | Fatigue Building | Blink rate >25/min | Warning to teacher |
| 14 | Engagement Decay | Score declining for 3+ minutes continuously | Warning to teacher |
| 15 | Contagion Spreading | Neighbor becomes distracted within 30 sec of adjacent face | Logged as event |

---

## Engagement Score Calculation

### Formula (Weighted)

```
For each face: get weight based on current state
Total score = sum of all face weights
Max possible = total_faces × 1.0
Engagement % = (total_score / max_possible) × 100
```

### Example

4 students: 1 attentive (1.0) + 1 looking down notes (0.7) + 1 briefly distracted (0.5) + 1 drowsy (0.0)
Engagement = (1.0 + 0.7 + 0.5 + 0.0) / (4 × 1.0) × 100 = 55%

### Smoothing

Live display uses rolling average of last 3-5 seconds (~50 frames at 15fps). This prevents single-frame noise from causing score jumps.

---

## Edge Cases — How We Handle Each One

### Edge Case 1: Student Taking Notes (Head Down)

Problem: Head pitch negative. Is it notes or phone?

Solution: Temporal pattern analysis.
- Down → up → down → up (alternating within 60 sec) = likely notes → weight 0.7
- Continuously down >30 sec with no upward glance = likely phone/disengaged → weight 0.2
- Brief downward look <10 sec = grace period → weight 0.7

### Edge Case 2: Student Thinks Briefly (Looks Away 2 Seconds)

Problem: Head turns, but they're thinking about the lecture.

Solution: 3-second grace period. Any head turn <3 seconds is ignored — state remains "attentive." Only after 3 seconds does it become "briefly distracted."

### Edge Case 3: Normal Blinking vs Drowsiness

Problem: Everyone blinks. EAR drops briefly every blink.

Solution: Duration threshold. Normal blink = <0.5 seconds. Drowsiness = EAR below threshold for >3 continuous seconds.

### Edge Case 4: Whole Class Laughs

Problem: Mouths open, eyes squint, heads tilt — looks like "drowsy" or "yawning" individually.

Solution: Collective detection. If 70%+ of faces show same unusual signal simultaneously, it's a collective reaction (positive engagement), not individual disengagement. Score is not penalized.

### Edge Case 5: External Interruption (Announcement, Someone Enters)

Problem: All students look toward door. System would label everyone "distracted."

Solution: If 70%+ of heads turn the same direction within 2 seconds, it's an external interruption. Scoring is paused until faces return to normal. Event is logged but excluded from teacher's engagement score.

### Edge Case 6: Teacher Asks a Question

Problem: Students look up, think, one answers. Engagement might look chaotic for 30 seconds.

Solution: Event marker system. Teacher presses 'Q'. System then measures engagement response in the next 30 seconds and reports "Question caused +14% engagement boost."

### Edge Case 7: Break Time

Problem: Students leave frame. Face count drops to 0.

Solution: If 0 faces for >30 seconds, system enters "break" mode. Pauses scoring. When faces return, measures post-break engagement vs pre-break engagement. Reports break effectiveness.

### Edge Case 8: Group Discussion

Problem: Teacher says "discuss with your neighbor." Everyone looks sideways. System labels everyone "distracted."

Solution: Teacher presses 'D' for discussion mode. System switches to participation tracking (are faces animated/moving vs blank/still). OR auto-detects: if 70%+ faces turn toward neighbors simultaneously, infers group activity.

### Edge Case 9: Student Answering Question (Stands Up)

Problem: Face leaves frame or changes angle dramatically.

Solution: If a tracked face disappears for <60 seconds, mark as "temporarily unavailable." Don't penalize engagement score.

### Edge Case 10: Engagement Contagion

Problem: One student's disengagement influences neighbors.

Solution: Track when Face A becomes distracted, then check if adjacent Face B becomes distracted within 30 seconds. Log as contagion event. Report which positions are susceptible.

---

## Event Marker System (Teacher Keyboard Shortcuts)

During live session, teacher can press keys to mark moments:

| Key | Event | What System Does |
|-----|-------|-----------------|
| Q | Question asked | Measures engagement response in next 30 sec |
| B | Break started | Pauses monitoring, measures recovery after |
| D | Discussion mode | Switches to participation tracking |
| A | Activity/demo started | Measures engagement boost |
| L | Lecture resumed | Returns to normal monitoring mode |
| S | Slide changed | Correlates slide transitions with engagement |

These markers enable the Methodology Effectiveness Report — correlating teacher actions with engagement responses.

---

## Thresholds (Configurable)

| Parameter | Default Value | What It Controls |
|-----------|--------------|-----------------|
| EAR threshold | 0.2 | Below this = eyes considered closed |
| Blink grace period | 3 seconds | How long eyes must be closed to count as drowsy |
| Head yaw threshold | 20° | Beyond this = looking away |
| Distraction grace period | 3 seconds | Brief looks away are ignored |
| Full distraction threshold | 8 seconds | After this = definitely distracted |
| Head pitch (down) threshold | -15° | Below this = looking down |
| Note-taking grace | 10 seconds | Brief down-looks assumed to be notes |
| Extended down threshold | 30 seconds | Too long to be just notes |
| Collective event threshold | 70% of faces | Percentage needed to trigger collective detection |
| Fatigue blink rate | 25 blinks/min | Above this = fatigue warning |
| Highly engaged duration | 60 seconds | Continuous attention needed for "highly engaged" label |

All configurable in a config file. Teacher can adjust sensitivity.

---

## What's Shown DURING Session (Live)

### Video Feed Window (OpenCV)

- Colored bounding box around each detected face (green/yellow/red)
- State label below each box
- Duration in current state shown in parentheses
- Bottom status bar showing:
  - Engagement percentage (updates every 3 seconds)
  - Visual engagement bar (●●●●●○○○○○)
  - Face count
  - Session timer
- Warning messages (only when triggered):
  - "⚠️ Fatigue building"
  - "⚠️ Engagement declining"
  - "⚠️ Contagion detected"
  - "🔔 Consider a break or question"
- Event marker confirmation flash (appears 2 sec when teacher presses key)
- Blue boxes during collective events (laughter/interruption)

### Teacher Minimal Display (Small Separate Window)

- Large engagement percentage number
- Color-coded status dot (green/yellow/orange/red)
- Status word (EXCELLENT / GOOD / DECLINING / LOW / CRITICAL)
- Warning text (only when relevant)

---

## What's Shown AFTER Session (Streamlit Dashboard)

### Page 1: Session Overview
- 4 summary cards: Overall Engagement %, Attention Half-Life, Average Students, Collective Reactions count
- Peak and lowest engagement with timestamps
- First half vs second half comparison with percentage change

### Page 2: Engagement Timeline (Main Graph)
- Line chart: engagement score over entire session
- Vertical dotted lines at event markers (Q, B, D, A)
- Shaded red zones where engagement was below 40%
- Shaded green zones where engagement was above 80%
- Annotations at key moments

### Page 3: State Distribution
- Stacked area chart: proportion of each state over time
- Pie chart: overall session state distribution

### Page 4: Fatigue Analysis
- Line chart: blink rate over time
- Horizontal threshold line at 25 blinks/min
- Annotation where fatigue zone was entered

### Page 5: Interval Breakdown Table
- Color-coded table with 5-minute intervals
- Columns: interval, engagement %, attentive count, distracted count, drowsy count, notes count, events
- Green/yellow/red cell coloring based on engagement level

### Page 6: Methodology Effectiveness
- Bar chart: engagement boost per intervention type (question, break, activity, discussion)
- Before/after comparison bars
- Average recovery duration per intervention type
- Pattern detection: "Engagement drops below 60% after ~19 min of continuous lecture"

### Page 7: Social Dynamics (Contagion)
- Position diagram showing detected faces
- Arrows showing contagion spread direction and delay
- Summary: which positions are susceptible to neighbor influence

### Page 8: Auto-Generated Recommendations
- Timing recommendation (when to insert interactions)
- Most effective intervention identified
- Fatigue pattern description with suggested break timing
- Social dynamics observation
- Comparison with previous sessions (if available)

---

## Unique Features — What Makes This Uncopyable

| # | Feature | Why Nobody Else Will Have It |
|---|---------|------------------------------|
| 1 | Engagement decay model (continuous, not binary) | Predicts disengagement BEFORE it happens |
| 2 | Blink rate fatigue prediction | Early warning 5 min before class falls asleep |
| 3 | Contagion detection | Tracks social spread of disengagement |
| 4 | Event marker system | Correlates teaching methods with engagement response |
| 5 | Methodology effectiveness analysis | Answers "what works" not just "what happened" |
| 6 | Collective reaction detection | Distinguishes laughter from drowsiness |
| 7 | External interruption exclusion | Fair scoring — doesn't blame teacher for announcements |
| 8 | Note-taking pattern recognition | Temporal alternation analysis reduces false positives |
| 9 | Auto-generated teaching recommendations | System gives actionable advice, not just data |
| 10 | Attention half-life calculation | "Your class loses 50% attention at 18 min" |

Anyone can pip install mediapipe and detect faces. Nobody will build this full intelligence layer.

---

## What We're Building (CORE — Must Implement)

| # | Feature |
|---|---------|
| 1 | Camera feed (laptop webcam → Pixel 6 via DroidCam USB) |
| 2 | Face detection (MediaPipe Face Mesh) |
| 3 | EAR calculation (eye open/closed detection) |
| 4 | Head pose estimation (yaw + pitch via solvePnP) |
| 5 | Time-aware classification with grace periods (8 states) |
| 6 | Weighted engagement score (rolling 3-5 sec average) |
| 7 | Note-taking pattern detection (up-down alternation) |
| 8 | Collective reaction detection (laughter/interruption) |
| 9 | Event marker system (Q/B/D/A/L/S keyboard shortcuts) |
| 10 | Blink rate fatigue prediction |
| 11 | Engagement decay tracking |
| 12 | Contagion detection |
| 13 | Live video overlay (colored boxes, labels, score, warnings) |
| 14 | Teacher minimal display (small window with score + status) |
| 15 | CSV logging every 30 seconds |
| 16 | End-of-session Matplotlib report (timeline, pie, fatigue, table) |
| 17 | Streamlit dashboard (all 8 pages) |
| 18 | Methodology effectiveness report |
| 19 | Auto-generated recommendations |
| 20 | OOP structure (multiple classes, multiple files) |
| 21 | Exception handling (camera lost, no face, errors) |
| 22 | Git repo with proper commits |

---

## What We Add If Time Allows (EXTENSIONS)

| # | Feature | What It Adds |
|---|---------|-------------|
| 23 | DeepFace emotion layer (every 20 frames) | "Interested" and "Confused" states |
| 24 | Session comparison across lectures | "Monday was better than Friday" |
| 25 | PDF report export | Professional document output |
| 26 | Auto-detect group discussion (without teacher pressing D) | Smarter mode switching |
| 27 | Attention half-life stat | "Your class loses focus at 18 min" |
| 28 | Video file input mode | Process pre-recorded lectures for testing |
| 29 | Configurable thresholds via UI sliders | Teacher adjusts sensitivity |
| 30 | Engagement prediction | "Based on pattern, engagement will drop in 5 min" |
| 31 | Per-student tracking with temporary IDs | Track individual engagement over session |
| 32 | Sound/notification alert | Audio warning when engagement is critical |

---

## What We Document as Future Work (Don't Build)

| Feature | Why Just Document |
|---------|-------------------|
| Multi-camera support (full 30-student classroom) | Needs hardware |
| Individual student identification (face recognition) | Privacy concerns + complex |
| Integration with LMS (Moodle/Google Classroom) | Needs API access |
| Cloud dashboard for administrators | Needs hosting |
| Mobile app for teacher alerts | Different platform |
| Historical database (PostgreSQL) | CSV works for demo |
| Real-time audio analysis (teacher's tone) | Different domain |
| Automated break suggestions pushed to phone | Needs mobile integration |
| Multi-language support | Scope creep |
| Accessibility features for visually impaired teachers | Important but out of scope |

---

## Project File Structure

```
classroom-engagement-monitor/
├── main.py                         # Entry point — starts session
├── config.py                       # All thresholds and settings
├── requirements.txt                # pip dependencies
├── README.md                       # Documentation
│
├── core/
│   ├── __init__.py
│   ├── camera.py                   # Camera setup (webcam/DroidCam/IP)
│   ├── face_detector.py            # MediaPipe face mesh wrapper
│   ├── attention_analyzer.py       # EAR + head pose + state classification
│   ├── engagement_scorer.py        # Weighted scoring + rolling average
│   └── session_manager.py          # Time tracking, CSV logging, session lifecycle
│
├── features/
│   ├── __init__.py
│   ├── collective_detection.py     # Laughter, interruption, group activity detection
│   ├── contagion_tracker.py        # Disengagement spread tracking
│   ├── fatigue_predictor.py        # Blink rate monitoring + warnings
│   ├── note_taking_detector.py     # Up-down alternation pattern
│   ├── event_markers.py            # Keyboard shortcut handling + event logging
│   └── decay_model.py              # Continuous engagement decay tracking
│
├── visualization/
│   ├── __init__.py
│   ├── overlay.py                  # OpenCV drawing (boxes, labels, score bar)
│   ├── teacher_display.py          # Minimal teacher window
│   ├── dashboard.py                # Streamlit post-session dashboard
│   └── reports.py                  # Matplotlib graphs + recommendations
│
├── data/
│   └── sessions/                   # CSV files stored here (one per session)
│
└── tests/
    └── demo_scenarios.py           # Scripts to test specific scenarios
```

---

## CLO Coverage

| CLO | Topic | How This Project Covers It |
|-----|-------|---------------------------|
| CLO 1 | Python basics, loops, file handling, exceptions, debugging | Main loop, CSV read/write, try/except for camera errors, threshold logic |
| CLO 2 | Data structures (lists, dicts, tuples), math, regression | Per-face state storage in dicts, landmark lists, rolling averages, decay math |
| CLO 3 | Object-Oriented Programming | Student class, EngagementTracker class, SessionManager class, modular design |
| CLO 4 | Libraries (NumPy, Pandas, Matplotlib), data analysis | NumPy for landmark math, Pandas for CSV/aggregation, Matplotlib for all graphs |
| CLO 5 | OpenCV, object detection/tracking, face detection, deep learning | OpenCV for video, MediaPipe CNN for face mesh, head pose estimation |
| CLO 6 | Version control (Git) | GitHub repo with proper commits, branches, README |

Every single CLO is covered by core functionality, not forced in artificially.

---

## Hardware Requirements

| Component | Minimum | We Have |
|-----------|---------|---------|
| CPU | Any modern quad-core | Ryzen 5 7000 series ✓ |
| RAM | 4GB | 8GB ✓ |
| Storage | 1GB free | 256GB ✓ |
| Camera | Any webcam OR phone | Pixel 6 ✓ |
| GPU | Not needed | — |
| Internet | Only for pip install | ✓ |
| OS | Windows/Mac/Linux | Windows ✓ |

---

## Performance Expectations

| Operation | Time Per Frame | Expected FPS |
|-----------|---------------|-------------|
| Camera read | ~1ms | — |
| MediaPipe face mesh | ~15-25ms | 40-60 fps alone |
| EAR calculation | <1ms | Instant |
| Head pose (solvePnP) | ~2ms | — |
| State classification | <1ms | — |
| Overlay drawing | ~2ms | — |
| **Total core pipeline** | **~25-35ms** | **28-40 fps** |
| DeepFace (if added, every 20 frames) | ~300-500ms | 2 fps on that frame |

Target: 15-20 fps sustained. More than enough for engagement detection.

---

## What We Cannot Do (Honest Limitations)

| Limitation | Why | How We Handle It |
|-----------|-----|-----------------|
| Can't detect daydreaming (staring blankly) | No camera can see internal thought | Document as fundamental limitation |
| Can't distinguish notes from phone (perfectly) | Both are "head down" | Use temporal patterns as best approximation |
| Can't cover 30 students from one phone | Faces too small at distance | Document as hardware limitation, suggest multi-camera |
| Can't detect true emotions | Same face = multiple possible emotions | We estimate observable states, not psychology |
| Can't work in darkness | Camera needs light | Document as environmental requirement |
| Can't handle extreme angles (>45° profile) | MediaPipe needs near-frontal face | Document as positioning requirement |

---

## Viva Defense Points

### "Where is the AI?"
MediaPipe Face Mesh is a CNN running real-time inference. Our classification logic is a custom algorithm. The engagement decay model uses mathematical modeling. The contagion detection uses spatial-temporal reasoning.

### "How is this different from existing tools?"
Commercial tools (Proctorio, Honorlock) focus on surveillance and cost money. Research projects (EduSense) require expensive hardware. Our system is free, local, privacy-respecting, and focuses on helping teachers — not monitoring students.

### "Can it really detect emotions?"
No, and we don't claim to. We detect observable physical states — head direction, eye openness, blink rate. We estimate engagement from behaviour, not psychology. That's more honest and more reliable.

### "What about privacy?"
No video is stored. No student is identified. Only aggregate anonymous statistics are saved. Everything runs locally — no data leaves the room.

### "What's the accuracy?"
Attentive/Distracted/Sleepy detection based on head pose and EAR is geometrically precise — if the head is turned 25°, it's turned 25°. The classification thresholds are configurable. We don't claim psychological accuracy — we claim geometric accuracy.

---

## Team (3 People)

| Person | Role | Responsibilities |
|--------|------|-----------------|
| Experienced dev | Lead + Core AI | MediaPipe integration, head pose math, classification logic, architecture, contagion, decay model |
| Member 2 | Data + Dashboard | CSV logging, Pandas analysis, Matplotlib graphs, Streamlit dashboard, reports, recommendations |
| Member 3 | UI + Features | OpenCV overlay, teacher display, event markers, collective detection, note-taking patterns, config |

---

## Demo Strategy

### Live Demo (5 minutes)
1. Start system with webcam
2. Show attentive state (face forward, eyes open) — green box
3. Look away — show transition to "briefly distracted" then "distracted"
4. Close eyes — show "drowsy" detection
5. Look down then up repeatedly — show "notes" detection
6. Have 2 people look at each other — show peer interaction
7. Everyone open mouth — show collective reaction detection
8. Press 'Q' — show event marker
9. Show engagement score changing throughout
10. End session — show Streamlit dashboard with all graphs

### Backup
- Pre-recorded video file as input (same pipeline, different source)
- Pre-generated CSV + dashboard from a longer test session

---

## Similar Products in Market (For Report Context)

| Product | Type | Our Difference |
|---------|------|---------------|
| Proctorio | Paid exam proctoring | We're for engagement, not surveillance |
| Honorlock | Paid exam proctoring | Same |
| Engageli | Paid enterprise platform | We're free and local |
| 4 Little Trees (HK) | Commercial classroom AI | We're open-source |
| EduSense (CMU) | Research project | We run on a phone + laptop |
| OpenFace | Academic toolkit | We're classroom-specific with full pipeline |

---

## Key Design Decisions Made

1. Camera: Laptop webcam for dev → Pixel 6 DroidCam USB for demo
2. States: 8 individual + 4 collective + 3 predictive signals
3. Scoring: Weighted (not binary), rolling average (not per-frame)
4. Edge cases: Handled via temporal patterns + collective detection + grace periods
5. Live display: Video overlay + minimal teacher window (not full dashboard)
6. Post-session: Full Streamlit dashboard with 8 pages
7. Storage: CSV files (no database)
8. DeepFace: Optional bonus, not core
9. Individual tracking: Not doing it (count states, not people)
10. Object detection (pen/phone): Not doing it (temporal patterns instead)
11. Framing: "Engagement estimation from observable behaviour" — never "emotion detection"
12. Privacy: No video stored, no identification, anonymous aggregate only
