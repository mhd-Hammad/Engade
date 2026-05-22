# Engade — Viva Preparation Guide

## Core System Questions

### Q: What does your system do?
It's a real-time classroom engagement monitoring system. A camera faces students, detects their faces using AI, classifies their attention state (attentive, distracted, drowsy, etc.), calculates an engagement score, and gives the teacher live feedback + post-session analytics.

### Q: Where is the AI in this project?
MediaPipe FaceLandmarker — a CNN (Convolutional Neural Network) trained by Google. It runs real-time inference on every frame, extracting 478 3D facial landmarks per face. We use those landmarks to calculate EAR (eye openness), head pose angles, and mouth aspect ratio. The AI detects faces and gives us geometric data — our classification logic on top is rule-based.

### Q: What's the difference between what the AI does and what you built?
- **AI (MediaPipe):** Detects faces, returns 478 landmark coordinates per face
- **Our code:** Takes those coordinates and calculates EAR, head pose, MAR. Then classifies states using temporal logic (grace periods, duration tracking). Then scores engagement. Then logs data. Then visualizes it. The AI is the eyes — we built the brain.

---

## Frame & Data Flow Questions

### Q: How does the 30-second reading work?
Every frame (~15 per second), we classify each face's state and store the result in a Python list (accumulator) in RAM. After 30 seconds, we average/sum everything in that list, write ONE row to the CSV, and clear the list. So 450 frames become 1 data point.

### Q: What happens in a single frame?
1. Camera gives us a BGR image (numpy array, 480×720×3)
2. MediaPipe detects faces → returns 478 landmarks per face
3. For each face: calculate EAR (eye openness), head pose (yaw, pitch), MAR (mouth)
4. Classify state based on measurements + duration tracking
5. Calculate engagement score (weighted average of all face states)
6. Store result in accumulator
7. Display overlay on screen

### Q: How many frames in a 45-minute session?
~15 FPS × 60 seconds × 45 minutes = ~40,500 frames processed. But only ~90 rows written to CSV (one every 30 seconds).

### Q: Why 30 seconds? Why not every frame?
- Every frame = 40,500 rows for a 45-min session = huge CSV, slow dashboard
- 30 seconds = 90 rows = tiny file (~5KB), fast to load, enough resolution for charts
- Configurable in config.py: `CSV_LOG_INTERVAL: 30`

### Q: Where is the data stored during those 30 seconds before writing?
In RAM — a Python list called `self._accumulator` in `session_manager.py`. Each element is a dict with face_count, states, engagement, blink_rate, contagion_events.

---

## Engagement Score Questions

### Q: How is engagement calculated?
Each state has a weight:
- attentive = 1.0, highly_engaged = 1.0
- looking_down_notes = 0.7
- briefly_distracted = 0.5
- distracted = 0.2, looking_down_extended = 0.2
- yawning = 0.1
- drowsy = 0.0

Formula: `(sum of all face weights) / (total faces × 1.0) × 100`

Example: 3 faces — attentive(1.0) + distracted(0.2) + notes(0.7) = 1.9/3 = 63%

### Q: Why use a rolling average?
To prevent single-frame noise. If someone blinks (EAR drops for 0.1 sec), we don't want the score to jump. Rolling average over 50 frames (~3 seconds) smooths it out.

### Q: What does 100% engagement mean?
All detected faces are in "attentive" or "highly_engaged" state. Everyone is facing forward with eyes open.

### Q: What does 0% mean?
All faces are "drowsy" (eyes closed). In practice you'd never see exactly 0% unless everyone fell asleep.

---

## State Classification Questions

### Q: How do you detect "attentive"?
- Head yaw < 20° (facing forward)
- Head pitch > -12° (not looking down)
- EAR > 0.2 (eyes open)
All three must be true simultaneously.

### Q: What is EAR?
Eye Aspect Ratio. Formula: `(|p2-p6| + |p3-p5|) / (2 × |p1-p4|)` where p1-p6 are 6 landmarks around each eye. When eyes are open: ~0.25-0.35. When closed: <0.2.

### Q: How does head pose estimation work?
We take 6 facial anchor points (nose tip, chin, eye corners, mouth corners), map them to a 3D face model, and use OpenCV's `solvePnP` to solve the Perspective-n-Point problem. This gives us rotation angles: yaw (left/right), pitch (up/down), roll (tilt).

### Q: What are grace periods?
Time buffers to prevent false positives:
- Blink grace: EAR drop < 0.5 sec = ignored (normal blink, not drowsy)
- Distraction grace: head turn < 2 sec = ignored (quick glance, not distracted)
- Looking down grace: < 10 sec = probably notes

### Q: How do you distinguish note-taking from phone use?
Temporal pattern analysis. If head goes down→up→down→up (3+ alternations in 60 sec) = note-taking (weight 0.7). If continuously down for 30+ sec with no alternation = extended down/phone (weight 0.2).

### Q: What triggers "highly engaged"?
Continuous attentive state for 60+ seconds without any interruption. Same weight as attentive (1.0) but different label — shows sustained focus.

---

## Feature-Specific Questions

### Q: How does contagion detection work?
When Face A becomes distracted, we start a 30-second watch window. If adjacent Face B (determined by x-position zones: Left, Center-Left, Center-Right, Right) also becomes distracted within that window → contagion event logged. Shows social spread of disengagement.

### Q: How does collective reaction detection work?
Every frame, check what percentage of faces show the same unusual signal:
- 70%+ mouths open simultaneously → "CLASS REACTION" (don't penalize — it's laughter/surprise)
- 70%+ heads turn same direction → "EXTERNAL INTERRUPTION" (pause scoring — someone entered the room)

### Q: What does the fatigue predictor do?
Counts blinks per face per minute. A blink = EAR drops below 0.2 for 0.1-0.5 seconds then comes back up. Normal: 15-20 blinks/min. Warning at 25+/min ("Fatigue building"). Critical at 30+/min ("Engagement drop likely in 5 min").

### Q: What is the decay model?
Tracks engagement trend over the last 3 minutes using linear regression (numpy polyfit). If slope < -2%/min → "Attention fading" warning. Calculates "attention half-life" — how many minutes until engagement drops to 50% of peak.

### Q: What does discussion mode do?
When teacher presses 3, head turns are no longer penalized (students face each other during discussion). The system stops counting yaw-based distraction. Press 5 to resume normal scoring.

---

## Data & Storage Questions

### Q: How is data organized?
```
data/teachers/<teacher_name>/<class_name>/
├── sessions.csv    (all session data, session_id column separates sessions)
├── events.csv      (teacher event markers, session_id column)
└── meta.json       (list of session metadata)
```

### Q: How do you separate sessions in one CSV?
Every row has a `session_id` column (timestamp-based: "20260521_114330"). Dashboard filters by session_id to show one session's data.

### Q: What's in meta.json?
A JSON array where each session adds one object:
```json
{"session_id": "20260521_114330", "name": "Week 3 Lecture", "class": "BS AI...", "teacher": "Dr Ali", "start_time": "...", "duration_minutes": 5.2, "rows": 10}
```

### Q: How does the event marker system work?
Teacher presses keys 1-5 during session. System records engagement_before immediately. After 30 seconds, records engagement_after. The difference = "boost" from that intervention. Stored in events.csv.

---

## Dashboard & Visualization Questions

### Q: How is CSS implemented in Streamlit?
Streamlit doesn't support external CSS files. We inject CSS using `st.markdown("<style>...</style>", unsafe_allow_html=True)`. We target Streamlit's internal components using `data-testid` selectors like `[data-testid="stMetric"]`.

### Q: Why Plotly for the timeline and matplotlib for other charts?
Plotly gives interactivity (hover, zoom, event markers on hover). Matplotlib is simpler for static charts (pie, bar, fatigue line). The timeline benefits most from interactivity — you can hover to see exact engagement at any moment and see when events happened.

### Q: What does the methodology effectiveness report show?
For each event type (question, break, discussion, activity), it calculates:
- Average engagement BEFORE the event
- Average engagement 30 seconds AFTER
- Boost = after - before
- Ranks methods by effectiveness

### Q: How does the live session card in sidebar work?
When a session is running, the dashboard reads the last row from sessions.csv (which is being written to by main.py). Shows the latest engagement score. Updates on page refresh.

---

## Architecture Questions

### Q: Why separate main.py (camera) from dashboard (Streamlit)?
They serve different purposes and can't run in the same process:
- main.py: Real-time loop at 15 FPS, OpenCV windows, keyboard input
- dashboard: Web app, reads CSV files, generates charts
- main.py writes data → dashboard reads data (file-based communication)

### Q: How does the dashboard start/stop sessions?
Dashboard launches main.py as a subprocess (`subprocess.Popen`). Writes a lock file with the PID. To stop: sends SIGBREAK signal. main.py has a signal handler that calls `end_session()` before exiting.

### Q: What's the teacher display vs the main camera window?
- Main window: Full camera feed with colored face boxes, state labels, engagement bar
- Teacher display: Small 340×200 window showing ONLY the score + status. Non-distracting — teacher glances at it like a clock.

---

## Technical Defense Questions

### Q: Can this detect emotions?
No. We detect observable physical states (head direction, eye openness, blink rate). We estimate engagement from behavior, not psychology. We never claim to read minds.

### Q: What about privacy?
No video is stored. No student is identified. Only aggregate anonymous statistics saved. Everything runs locally — no data leaves the machine.

### Q: What are the limitations?
- Can't detect daydreaming (staring blankly with eyes open)
- Looking down detection depends on camera angle
- Max 5 faces reliably from one camera
- Can't distinguish notes from phone perfectly (uses temporal patterns as approximation)
- Needs reasonable lighting

### Q: Why not use DeepFace for emotion detection?
Too slow on CPU (~300-500ms per face). Our system runs at 15+ FPS. DeepFace would drop it to 2 FPS. Also, emotion detection from faces is unreliable (65-70% accuracy on posed photos, worse on natural expressions). Listed as optional extension.

### Q: What's the accuracy of your system?
Head pose and EAR are geometrically precise — if the head is turned 25°, it IS turned 25°. The classification thresholds are configurable. We don't claim psychological accuracy — we claim geometric accuracy of observable behavior.

---

## Libraries & CLO Coverage

### Q: What does each library do?
| Library | Role |
|---------|------|
| OpenCV | Camera access, head pose (solvePnP), drawing overlay, display windows |
| MediaPipe | Face detection + 478 landmark extraction (the AI model) |
| NumPy | EAR calculation, distance math, array operations |
| Pandas | CSV read/write, data aggregation, dashboard data loading |
| Matplotlib | Static charts (pie, bar, fatigue, state composition) |
| Plotly | Interactive engagement timeline with hover + event markers |
| Streamlit | Web dashboard (browser-based analytics UI) |

### Q: How does this cover CLOs?
- CLO 1 (Python basics): Main loop, file handling, exceptions, config
- CLO 2 (Data structures): Dicts for per-face tracking, lists for accumulator, deques for rolling average
- CLO 3 (OOP): 14 classes across 14 files, clean separation of concerns
- CLO 4 (Libraries): NumPy, Pandas, Matplotlib — all used for core functionality
- CLO 5 (CV/AI): OpenCV + MediaPipe for face detection, head pose, EAR
- CLO 6 (Git): GitHub repo with proper commits

---

## Quick Numbers to Remember

| Metric | Value |
|--------|-------|
| FPS | ~15 on Ryzen 5 |
| Landmarks per face | 478 |
| States detected | 8 individual + 4 collective |
| CSV interval | 30 seconds |
| Grace period (distraction) | 2 seconds |
| Grace period (drowsy) | 3 seconds |
| Fatigue threshold | 25 blinks/min |
| Collective threshold | 70% of faces |
| Contagion window | 30 seconds |
| Engagement weights | attentive=1.0, drowsy=0.0 |
| Rolling average | 50 frames (~3 sec) |
| Max faces | 5 |
| EAR threshold | 0.2 |
| Yaw threshold | 20° |
| Pitch threshold | -12° |


---

## Library Usage — Exactly Where Each Library Is Used

### OpenCV (cv2)
| File | What it does |
|------|-------------|
| `core/camera.py` | `cv2.VideoCapture()` — opens camera, reads frames |
| `core/attention_analyzer.py` | `cv2.solvePnP()` — head pose estimation from 3D-2D point mapping |
| `core/attention_analyzer.py` | `cv2.Rodrigues()` — rotation vector to matrix conversion |
| `core/attention_analyzer.py` | `cv2.decomposeProjectionMatrix()` — extract Euler angles |
| `visualization/overlay.py` | `cv2.rectangle()`, `cv2.putText()`, `cv2.circle()` — drawing on frames |
| `visualization/teacher_display.py` | `cv2.namedWindow()`, `cv2.imshow()` — teacher display window |
| `main.py` | `cv2.imshow()`, `cv2.waitKey()` — display + keyboard input |

### MediaPipe
| File | What it does |
|------|-------------|
| `core/face_detector.py` | `mp.tasks.vision.FaceLandmarker` — detects faces, returns 478 landmarks per face |
| `core/face_detector.py` | `mp.Image()` — converts numpy array to MediaPipe image format |

### NumPy
| File | What it does |
|------|-------------|
| `core/attention_analyzer.py` | `np.array()` — 3D face model points, image points for solvePnP |
| `core/attention_analyzer.py` | `np.sqrt()` — Euclidean distance for EAR calculation |
| `core/attention_analyzer.py` | `np.zeros()`, `np.hstack()` — matrix operations for head pose |
| `core/face_detector.py` | `np.ascontiguousarray()` — BGR to RGB conversion |
| `features/decay_model.py` | `np.polyfit()` — linear regression for engagement trend |
| `features/decay_model.py` | `np.array()` — time series data for slope calculation |
| `visualization/teacher_display.py` | `np.zeros()` — create blank frame for teacher display |
| `visualization/dashboard.py` | `np.linspace()`, `np.mean()`, `np.cos()`, `np.sin()` — gauge arc + chart data |

### Pandas
| File | What it does |
|------|-------------|
| `visualization/dashboard.py` | `pd.read_csv()` — loads session data for charts |
| `visualization/dashboard.py` | `df.groupby()`, `df.sum()`, `df.mean()` — aggregations for charts |
| `visualization/methodology_report.py` | `pd.read_csv()` — loads events data |
| `visualization/methodology_report.py` | `pd.to_numeric()`, `groupby().agg()` — methodology analysis |
| `visualization/reports.py` | `pd.read_csv()` — loads data for matplotlib reports |
| `main.py` | `pd.read_csv()` — end-of-session summary |

### Matplotlib
| File | What it does |
|------|-------------|
| `visualization/dashboard.py` | `plt.subplots()` — engagement zones bar chart |
| `visualization/dashboard.py` | `plt.subplots()` — engagement gauge (arc) |
| `visualization/dashboard.py` | `plt.subplots()` — half comparison bar chart |
| `visualization/dashboard.py` | `plt.subplots()` — fatigue analysis line chart |
| `visualization/dashboard.py` | `ax.pie()` — state breakdown pie chart |
| `visualization/reports.py` | All 4 end-of-session graphs (timeline, pie, stacked bar, fatigue) |

### Seaborn
| File | What it does |
|------|-------------|
| `visualization/dashboard.py` | `sns.heatmap()` — state heatmap showing % of each state per 5-min interval |

### Plotly
| File | What it does |
|------|-------------|
| `visualization/dashboard.py` | `go.Scatter()` — interactive engagement timeline with hover |
| `visualization/dashboard.py` | `go.Figure()` — event markers (diamonds) on timeline |
| `visualization/dashboard.py` | `add_vline()`, `add_hline()` — threshold lines + event vertical lines |

### Streamlit
| File | What it does |
|------|-------------|
| `visualization/dashboard.py` | `st.set_page_config()` — page title, icon, layout |
| `visualization/dashboard.py` | `st.markdown()` — HTML/CSS injection for custom UI |
| `visualization/dashboard.py` | `st.columns()`, `st.tabs()` — layout |
| `visualization/dashboard.py` | `st.text_input()`, `st.selectbox()`, `st.button()` — forms |
| `visualization/dashboard.py` | `st.metric()` — metric cards (Duration, Engagement, etc.) |
| `visualization/dashboard.py` | `st.pyplot()` — render matplotlib charts |
| `visualization/dashboard.py` | `st.plotly_chart()` — render interactive Plotly chart |
| `visualization/dashboard.py` | `st.session_state` — login state persistence |
| `visualization/dashboard.py` | `st.sidebar` — sidebar navigation |
| `visualization/dashboard.py` | `subprocess.Popen()` — launch main.py from dashboard |

### Python Standard Library (no pip install)
| Module | File | What it does |
|--------|------|-------------|
| `csv` | `core/session_manager.py`, `features/event_markers.py` | Write CSV rows |
| `json` | `core/session_manager.py`, `visualization/dashboard.py` | Read/write meta.json, registry, classes |
| `time` | Most files | Timestamps, duration tracking, grace periods |
| `os` | Most files | File paths, directory creation, file existence checks |
| `signal` | `main.py` | Handle SIGBREAK for clean session termination |
| `hashlib` | `visualization/dashboard.py` | Generate teacher IDs |
| `re` | `core/session_manager.py`, `visualization/dashboard.py` | Sanitize folder names |
| `collections.deque` | `core/engagement_scorer.py`, `features/fatigue_predictor.py` | Rolling average buffer |
| `subprocess` | `visualization/dashboard.py` | Launch main.py as background process |
| `glob` | `visualization/dashboard.py` | Find session files across directories |

---

## Summary: 8 External Libraries

| # | Library | Primary Purpose | Files Used In |
|---|---------|----------------|---------------|
| 1 | **OpenCV** | Camera + head pose + drawing | camera.py, attention_analyzer.py, overlay.py, teacher_display.py, main.py |
| 2 | **MediaPipe** | Face detection + 478 landmarks | face_detector.py |
| 3 | **NumPy** | Math (EAR, distances, regression) | attention_analyzer.py, decay_model.py, face_detector.py, dashboard.py |
| 4 | **Pandas** | CSV handling + data aggregation | dashboard.py, methodology_report.py, reports.py, main.py |
| 5 | **Matplotlib** | Static charts (bar, pie, line, gauge) | dashboard.py, reports.py |
| 6 | **Seaborn** | State heatmap visualization | dashboard.py |
| 7 | **Plotly** | Interactive engagement timeline | dashboard.py |
| 8 | **Streamlit** | Web dashboard UI | dashboard.py |


---

## Deep Dive: Blink Rate & Fatigue System

### Q: How does the FatiguePredictor store data?
It stores only **blink timestamps** (the exact time each blink happened) per face in RAM. Not frames, not EAR values — just timestamps like `[120.3, 124.7, 128.1]`. Each number means "a blink happened at this many seconds since program start."

### Q: What is a timestamp?
A single number from `time.time()` — seconds since January 1, 1970. Example: `1716278400.5`. We use it to mark WHEN something happened. To count blinks per minute: count how many timestamps fall within the last 60 seconds.

### Q: How much memory does it use?
- Max 100 timestamps per face (deque with maxlen=100)
- Each timestamp = 8 bytes (a float)
- 5 faces × 100 × 8 bytes = 4KB
- 20 faces × 100 × 8 bytes = 16KB
- Memory is CONSTANT — never grows. Old entries auto-drop when new ones are added.

### Q: Does the FatiguePredictor read from the CSV or accumulator?
No. It's completely independent. It runs frame-by-frame in its own memory. The CSV just records a snapshot of its output for the dashboard to display later.

### Q: How is blink rate calculated with multiple students?
Each face tracked independently. Then averaged:
- Face 0: 18 blinks/min, Face 1: 28 blinks/min, Face 2: 12 blinks/min
- Average: (18+28+12)/3 = 19.3 blinks/min
- Warning triggers on the CLASS average, not individual faces.

### Q: When is old blink data removed?
Two mechanisms:
1. `deque(maxlen=100)` — automatically drops oldest when 101st blink is added
2. When calculating rate: `[t for t in timestamps if t > now - 60]` — only counts last 60 seconds

---

## Deep Dive: Rolling Average

### Q: What is a rolling average?
Instead of showing the raw engagement score each frame (which jumps around), we average the LAST 50 scores. This smooths out noise.

Example without rolling average:
```
Frame 1: 85%
Frame 2: 40%  ← someone blinked, false drop
Frame 3: 88%
Frame 4: 82%
```
The display would flicker wildly between 40% and 88%.

With rolling average (window of 4):
```
Frame 1: avg(85) = 85%
Frame 2: avg(85,40) = 62%
Frame 3: avg(85,40,88) = 71%
Frame 4: avg(85,40,88,82) = 74%
```
Smooth, stable number that doesn't jump on single-frame noise.

### Q: Where is it implemented?
In `core/engagement_scorer.py`:
```python
self._history = deque(maxlen=50)  # keeps last 50 scores

def calculate(self, states_list):
    raw_score = ...  # calculate from current frame
    self._history.append(raw_score)
    return sum(self._history) / len(self._history)  # average of last 50
```

### Q: Why 50 frames?
At 15 FPS, 50 frames = ~3.3 seconds. So the displayed score represents the average of the last 3 seconds. Short enough to respond to real changes, long enough to filter out blinks and micro-movements.

### Q: What's a deque?
`collections.deque(maxlen=50)` — a fixed-size list. When you append the 51st item, the oldest (first) item is automatically removed. Perfect for sliding windows. No manual cleanup needed.


---

## Deep Dive: Engagement Score Layers

### Q: How many layers of averaging exist in the engagement score?
Four layers, bottom to top:

**Layer 1 — Single Frame Raw Score:**
- 5 faces: weights [1.0, 0.2, 1.0, 0.0, 0.7] → sum/5 = 58%
- Function: `EngagementScorer.calculate()` in `core/engagement_scorer.py`
- Called: every frame in `main.py` line ~185

**Layer 2 — Rolling Average (smoothing):**
- Average of last 50 raw scores → displayed score (e.g. 60%)
- Function: `EngagementScorer._get_smoothed()` in `core/engagement_scorer.py`
- Uses: `collections.deque(maxlen=50)`
- Purpose: prevents flickering on screen

**Layer 3 — 30-Second CSV Row:**
- Average of ~450 displayed scores → one number in CSV
- Function: `SessionManager._flush()` in `core/session_manager.py`
- Stored in: `sessions.csv` column `engagement_score`

**Layer 4 — Session Average (dashboard):**
- Average of all CSV rows → "Avg Engagement" metric
- Function: `df["engagement_score"].mean()` in `visualization/dashboard.py`
- Displayed in: metric card at top of analytics page

### Q: Does the rolling average reduce the number of accumulator entries?
No. Every frame produces one accumulator entry. The rolling average is just a filter that smooths the VALUE before storing. 15 FPS × 30 sec = 450 entries regardless.

### Q: What's the relationship between rolling average window and accumulator?
- Rolling average: 50 frames (~3.3 sec) — for smooth DISPLAY
- Accumulator: 450 frames (30 sec) — for CSV STORAGE
- They overlap. Rolling average runs continuously while accumulator fills.

---

## Deep Dive: Function Call Chain (One Frame)

### Q: Walk through exactly what happens when one frame is processed.

```python
# main.py — main loop (runs ~15 times per second)

frame = camera.get_frame()                    # core/camera.py → CameraSource.get_frame()
                                              # Returns: numpy array (480×720×3 BGR)

faces = detector.detect(frame)                # core/face_detector.py → FaceDetector.detect()
                                              # Calls: MediaPipe FaceLandmarker.detect()
                                              # Returns: list of 478-landmark lists

for i, landmarks in enumerate(faces):
    ear = calculate_ear(landmarks)            # core/attention_analyzer.py → calculate_ear()
                                              # Calls: _single_eye_ear() for left + right
                                              # Uses: _euclidean_distance() with np.sqrt()
                                              # Returns: float (0.0-0.4)

    yaw, pitch, roll = calculate_head_pose(landmarks, frame.shape)
                                              # core/attention_analyzer.py → calculate_head_pose()
                                              # Calls: cv2.solvePnP() with 3D model + 2D points
                                              # Calls: cv2.Rodrigues() → rotation matrix
                                              # Calls: cv2.decomposeProjectionMatrix() → angles
                                              # Returns: (yaw°, pitch°, roll°)

    mar = calculate_mar(landmarks)            # core/attention_analyzer.py → calculate_mar()
                                              # Uses: lip landmarks 13, 14, 78, 308
                                              # Returns: float (0.0-1.0)

    fatigue_result = fatigue_predictor.update(i, ear)
                                              # features/fatigue_predictor.py → FatiguePredictor.update()
                                              # Detects blink transitions (open→closed→open)
                                              # Appends timestamp to deque if blink detected
                                              # Returns: {"blink_rate": float, "warning": str|None}

    result = analyzer.classify(ear, yaw, pitch, face_id=i, mar=mar)
                                              # core/attention_analyzer.py → AttentionAnalyzer.classify()
                                              # Calls: _get_raw_condition() → "forward"/"looking_away"/etc
                                              # Calls: _apply_grace_periods() → final state
                                              # Returns: {"state": str, "duration": float}

    note_result = note_detector.update(i, is_down)
                                              # features/note_taking_detector.py → NoteTakingDetector.update()
                                              # Tracks transitions, counts alternations in 60 sec
                                              # Returns: "looking_down_notes" or "looking_down_extended" or None

engagement = scorer.calculate(states_list)    # core/engagement_scorer.py → EngagementScorer.calculate()
                                              # Calculates weighted sum / total faces
                                              # Appends to rolling average deque
                                              # Returns: smoothed float (0-100)

collective_state = collective_detector.check(faces_data)
                                              # features/collective_detection.py → CollectiveDetector.check()
                                              # Checks: 70%+ mouths open? 70%+ heads same direction?
                                              # Returns: "class_reaction" or "external_interruption" or None

break_status = break_detector.update(len(faces), engagement)
                                              # features/break_detector.py → BreakDetector.update()
                                              # If 0 faces for 30+ sec → break mode
                                              # Returns: "break_started"/"on_break"/"break_ended"/None

decay_result = decay_model.update(engagement)
                                              # features/decay_model.py → DecayModel.update()
                                              # Appends to history deque, runs np.polyfit() for slope
                                              # Returns: {"slope": float, "is_declining": bool, "warning": str|None}

positions = position_tracker.assign_positions(faces_data, w)
                                              # features/position_tracker.py → PositionTracker.assign_positions()
                                              # Divides frame into 4 zones by x-coordinate
                                              # Returns: ["left", "center_left", "center_right", "right"]

contagion_event = contagion_tracker.update(faces_data, positions)
                                              # features/contagion_tracker.py → ContagionTracker.update()
                                              # Checks if adjacent face became distracted within 30 sec
                                              # Returns: event dict or None

session.on_frame({...})                       # core/session_manager.py → SessionManager.on_frame()
                                              # Appends to self._accumulator
                                              # If 30 sec passed → calls self._flush() → writes CSV row

overlay.draw(frame, faces_data, engagement)   # visualization/overlay.py → OverlayRenderer.draw()
                                              # Draws: thin colored borders, state labels, bottom bar
                                              # Calls: _draw_face(), _draw_bottom_bar(), _draw_mode_badge()

teacher.update(engagement, ...)               # visualization/teacher_display.py → TeacherDisplay.update()
                                              # Redraws every 3 sec: score, status, progress bar, shortcuts

event_marker.handle_key(key, engagement)      # features/event_markers.py → EventMarker.handle_key()
                                              # If key 1-5 pressed → records event, sets mode
                                              # Returns: True if handled, False otherwise
```

---

## Deep Dive: Key Functions & Where They Live

### Q: What does `_euclidean_distance()` do and where?
- **File:** `core/attention_analyzer.py`
- **Does:** `sqrt((p1.x - p2.x)² + (p1.y - p2.y)²)` — distance between two landmark points
- **Used by:** `_single_eye_ear()` to calculate vertical and horizontal eye distances for EAR

### Q: What does `_single_eye_ear()` do?
- **File:** `core/attention_analyzer.py`
- **Does:** Takes 6 eye landmark indices, calculates `(vertical1 + vertical2) / (2 × horizontal)`
- **Used by:** `calculate_ear()` — called twice (left eye + right eye), then averaged

### Q: What does `_sanitize_folder_name()` do?
- **File:** `core/session_manager.py`
- **Does:** Converts "Dr. Ahmed Khan" → "Dr_Ahmed_Khan" (removes special chars, replaces spaces with underscores)
- **Used by:** `_resolve_session_dir()` to create safe folder paths

### Q: What does `_get_raw_condition()` do?
- **File:** `core/attention_analyzer.py` (inside AttentionAnalyzer class)
- **Does:** Checks EAR, yaw, pitch, MAR thresholds and returns raw condition string: "forward", "eyes_closed", "looking_away", "looking_down", "yawning"
- **Used by:** `classify()` — before grace periods are applied

### Q: What does `_apply_grace_periods()` do?
- **File:** `core/attention_analyzer.py` (inside AttentionAnalyzer class)
- **Does:** Takes raw condition + duration, applies time-based rules to determine final state
- **Logic:** If eyes_closed < 0.5s → ignore (blink). If looking_away < 2s → ignore (glance). If looking_away 2-5s → briefly_distracted. If > 5s → distracted.
- **Used by:** `classify()` — converts raw condition to final state

### Q: What does `_flush()` do?
- **File:** `core/session_manager.py`
- **Does:** Takes all dicts in `self._accumulator`, averages face_count/engagement/blink_rate, sums state counts and contagion events, writes ONE row to CSV, clears accumulator
- **Called by:** `on_frame()` when 30 seconds have passed, and `end_session()` for remaining data

### Q: What does `get_average_blink_rate()` do?
- **File:** `features/fatigue_predictor.py`
- **Does:** For each tracked face, counts blinks in last 60 seconds. Then averages across all faces.
- **Used by:** `main.py` to pass blink_rate to `session.on_frame()`

### Q: What does `get_adjacent_faces()` do?
- **File:** `features/position_tracker.py`
- **Does:** Given position labels, finds pairs of faces in adjacent zones (left↔center_left, center_left↔center_right, etc.)
- **Used by:** ContagionTracker internally (via `_are_adjacent()` method)

### Q: What does `analyze_session_by_id()` do?
- **File:** `visualization/methodology_report.py`
- **Does:** Reads events.csv, filters by session_id, excludes lecture_resumed, calculates boost per event type, ranks methods
- **Used by:** Dashboard analytics page — methodology section

---

## Tricky Questions

### Q: If a student blinks normally, why doesn't it trigger "drowsy"?
Because of the grace period. A normal blink lasts 0.1-0.5 seconds. The drowsy threshold is 3 seconds of continuous eyes closed. The `_apply_grace_periods()` function checks: if `eyes_closed` duration < 0.5s → keep previous state (it's just a blink). Only after 3+ seconds → "drowsy."

### Q: What happens if MediaPipe returns faces in different order between frames?
The face_id (array index) might swap. Face 0 in frame 1 could become face 1 in frame 2. This means the AttentionAnalyzer might briefly confuse two faces' state histories. In practice, MediaPipe returns faces in consistent left-to-right order, so this rarely happens with 2-3 people.

### Q: Why does engagement stay at 100% when only one face is detected and it's attentive?
Because the formula is: `sum(weights) / total_faces × 100`. With 1 face at weight 1.0: `1.0 / 1 × 100 = 100%`. The score represents "what percentage of detected students are engaged" — not absolute class size.

### Q: What if the camera detects 0 faces?
`EngagementScorer.calculate([])` returns the last smoothed value (doesn't change). The system doesn't penalize for missing faces — it just holds the previous score. If 0 faces persist for 30+ seconds, `BreakDetector` triggers break mode.

### Q: How does the system handle someone walking in front of the camera?
MediaPipe might briefly detect their face. If they pass quickly (< 2 seconds), the grace period prevents any state change. If they stay, they become a new tracked face. When they leave, their face_id data stays in memory but stops being updated.

### Q: What's the difference between `on_frame()` and `_flush()`?
- `on_frame()`: Called EVERY frame (~15/sec). Just appends to accumulator list. Fast, no disk I/O.
- `_flush()`: Called every 30 seconds. Processes all accumulated data, writes to disk. Slower but infrequent.

### Q: Why use `deque(maxlen=50)` instead of a regular list?
A regular list would grow forever — you'd need to manually trim it. A deque with maxlen automatically drops the oldest item when a new one is added. Zero maintenance, constant memory, O(1) append.

### Q: What does `cv2.solvePnP()` actually solve?
Given: 6 points on a 2D image + their known 3D positions on a face model + camera parameters.
Find: The rotation and translation that maps the 3D model to the 2D image.
Result: We know exactly how the head is rotated in 3D space (yaw, pitch, roll).

### Q: Why is the 3D face model in millimeters?
It's a generic face model with approximate real-world proportions (nose tip at origin, chin 330mm below, eyes 170mm above and 225mm to the sides). The actual scale doesn't matter — solvePnP only needs the RATIOS between points to determine rotation. The absolute size cancels out.


---

## Deep Dive: Note-Taking Detection Logic

### Q: How does the system distinguish note-taking from just looking down?
It uses **temporal alternation pattern analysis**. The NoteTakingDetector tracks head direction transitions (up→down, down→up) and counts how many happen within a 30-second window.

- 3+ transitions in 30 sec = **note-taking** (student looking at notes then back at board repeatedly)
- 0-2 transitions + 30 sec continuous down = **extended down** (phone/disengaged)
- 0-2 transitions + < 30 sec = **undetermined** (plain looking down, within grace period)

### Q: What counts as a "transition"?
A direction change that is held for at least 1 second. If your head wobbles around the -12° threshold for less than 1 second, it's ignored (prevents false transitions from micro-movements).

### Q: What's the timeline for looking-down classification?
```
0-10 sec:   Grace period — stays in PREVIOUS state (attentive)
            AttentionAnalyzer handles this via NOTE_TAKING_GRACE = 10
            
10-30 sec:  "looking_down" (undetermined)
            Note detector checks transitions:
            - If 3+ recent transitions → "looking_down_notes" (weight 0.7)
            - If < 3 transitions → stays "looking_down" (stored as notes in CSV)
            
30+ sec:    "looking_down_extended" (weight 0.2)
            Regardless of past transitions — you stopped alternating
```

### Q: Why is plain "looking_down" stored as "looking_down_notes" in the CSV?
Because the CSV only has two columns: `looking_down_notes` and `looking_down_extended`. There's no separate column for undetermined "looking_down." We give the benefit of the doubt — if someone is looking down for 10-30 seconds, they're likely taking notes (weight 0.7) rather than being disengaged. Only after 30+ seconds of continuous down do we classify it as extended/disengaged (weight 0.2).

### Q: How do you trigger "notes" in a demo?
Look down for 1+ sec, look up for 1+ sec, look down for 1+ sec, look up for 1+ sec, look down. That's 4-5 transitions in a few seconds — well above the 3 threshold. The system sees the alternation and labels it "NOTES."

### Q: How do you trigger "extended down" in a demo?
Look down and STAY down for 30+ seconds without looking up. Even if you did note-taking earlier, the current continuous duration takes priority.

### Q: What's the difference between the 30-second transition window and the 30-second extended threshold?
- **30-second transition window:** Only counts transitions from the last 30 seconds toward the "3 transitions = notes" rule. Old transitions expire.
- **30-second extended threshold (CONFIG["EXTENDED_DOWN_TIME"]):** If the current continuous down period exceeds 30 seconds, it's classified as extended regardless of past transitions.

### Q: Where does each piece of this logic live?
- `core/attention_analyzer.py` → `_apply_grace_periods()`: Handles the 0-10 sec grace period, returns "looking_down" after 10 sec
- `features/note_taking_detector.py` → `update()`: Tracks transitions with 1-sec minimum hold
- `features/note_taking_detector.py` → `_classify_pattern()`: Decides notes vs extended vs undetermined
- `main.py` line ~148: Calls note_detector and overrides state if result is returned
- `core/session_manager.py` → `_flush()`: Maps plain "looking_down" to "looking_down_notes" for CSV storage
