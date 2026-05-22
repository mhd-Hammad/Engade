# Engade — Phased Implementation Plan

## Project Name: Engade
## Tagline: "See how your class feels before they tell you"

---

## Design Principle for This Plan

Each phase produces a WORKING, DEMO-ABLE product. If you stop at any phase, you still have something complete. No phase is useless without the next one. Each phase ADDS to what already works.

```
Phase 1: "Look, it detects faces and tracks eyes"         → WORKS ALONE
Phase 2: "Now it classifies attention states"              → WORKS ALONE (better)
Phase 3: "Now it handles edge cases intelligently"         → WORKS ALONE (smarter)
Phase 4: "Now it gives you reports and insights"           → WORKS ALONE (useful)
Phase 5: "Now it has a professional dashboard"             → WORKS ALONE (impressive)
Phase 6: "Now it predicts and correlates"                  → WORKS ALONE (unique)
```

---

## PHASE 1: Foundation — "It Sees Faces"

### What It Does When Complete
Camera opens → detects faces → draws boxes → shows EAR value and head angles on screen. That's it. A working face detection + measurement tool.

### What You Can Demo
"Here's our system reading a live camera feed, detecting faces in real-time, and extracting eye and head measurements using a deep learning model."

### Tasks

1. **Project setup**
   - Create folder structure (core/, visualization/, data/, etc.)
   - Create `requirements.txt` with opencv-python, mediapipe, numpy
   - Create `config.py` with initial thresholds
   - Initialize Git repo, first commit

2. **Camera module** (`core/camera.py`)
   - Class: `CameraSource`
   - Accepts source parameter (0 for webcam, 1 for DroidCam, URL for IP)
   - Opens VideoCapture
   - Method: `get_frame()` → returns latest frame
   - Method: `release()` → cleanup
   - Exception handling: camera not found, connection lost
   - Buffer size set to 1 (prevent frame pile-up)

3. **Face detector module** (`core/face_detector.py`)
   - Class: `FaceDetector`
   - Initializes MediaPipe Face Mesh (max_num_faces=5, min_detection_confidence=0.5)
   - Method: `detect(frame)` → returns list of face landmark sets
   - Each face: 468 landmarks with (x, y, z) coordinates
   - Handles: no face detected (returns empty list)

4. **EAR calculation** (inside `core/attention_analyzer.py`)
   - Function: `calculate_ear(landmarks)` → float
   - Uses 6 eye landmarks per eye
   - Formula: EAR = (|p2-p6| + |p3-p5|) / (2 × |p1-p4|)
   - Returns average of left and right eye EAR

5. **Head pose estimation** (inside `core/attention_analyzer.py`)
   - Function: `calculate_head_pose(landmarks, frame_shape)` → (yaw, pitch, roll)
   - Uses 6 anchor points: nose tip, chin, left/right eye corners, left/right mouth corners
   - Uses `cv2.solvePnP` with a 3D face model
   - Returns angles in degrees

6. **Basic overlay** (`visualization/overlay.py`)
   - Draw green rectangle around each detected face
   - Display EAR value next to each face
   - Display yaw and pitch angles next to each face
   - Display face count in corner
   - Display FPS counter

7. **Main loop** (`main.py`)
   - Initialize camera, face detector
   - Loop: read frame → detect faces → calculate EAR + pose → draw overlay → display
   - Handle 'q' key to quit
   - Clean exit (release camera, close windows)

### End Result of Phase 1
```
┌─────────────────────────────────────┐
│                                     │
│   ┌──────┐        ┌──────┐         │
│   │ Face │        │ Face │         │
│   └──────┘        └──────┘         │
│   EAR: 0.28       EAR: 0.31       │
│   Yaw: -5°        Yaw: 22°        │
│   Pitch: 3°       Pitch: -8°      │
│                                     │
│   Faces: 2 | FPS: 18              │
└─────────────────────────────────────┘
```

### Dependencies
- opencv-python
- mediapipe
- numpy

---

## PHASE 2: Intelligence — "It Knows Who's Paying Attention"

### What It Does When Complete
Everything from Phase 1 + classifies each face into a state (Attentive/Distracted/Sleepy/Looking Down) + shows engagement score. The core product is now visible.

### What You Can Demo
"The system classifies each student's attention state in real-time and calculates an overall engagement score for the class."

### Tasks

1. **State classification logic** (`core/attention_analyzer.py`)
   - Class: `AttentionAnalyzer`
   - Stores per-face temporal data (how long in current condition)
   - Method: `classify(ear, yaw, pitch, face_id)` → state string
   - Implements:
     - Attentive: yaw <20°, pitch >-15°, EAR >0.2
     - Distracted: yaw >20° for >3 seconds (grace period)
     - Sleepy/Drowsy: EAR <0.2 for >3 seconds
     - Looking Down: pitch <-15°
   - Tracks duration in each condition per face
   - Resets timers when condition changes

2. **Grace period system**
   - Blink grace: EAR drops <0.5 sec → ignore (normal blink)
   - Distraction grace: head turn <3 sec → still "attentive"
   - Looking down grace: <10 sec → "looking down brief" (probably notes)

3. **Engagement scorer** (`core/engagement_scorer.py`)
   - Class: `EngagementScorer`
   - Weights dictionary: attentive=1.0, looking_down_brief=0.7, briefly_distracted=0.5, distracted=0.2, drowsy=0.0
   - Method: `calculate(states_list)` → float (0-100%)
   - Rolling average over last 50 frames (~3 seconds at 15fps)
   - Smooths out single-frame noise

4. **Colored overlay upgrade** (`visualization/overlay.py`)
   - Green box + "ATTENTIVE" for engaged faces
   - Yellow box + "LOOKING DOWN" or "BRIEFLY DISTRACTED" for partial
   - Red box + "DISTRACTED" or "DROWSY" for disengaged
   - Show duration in parentheses: "DISTRACTED (7 sec)"
   - Bottom bar: "ENGAGEMENT: 72% ●●●●●●●○○○ | Faces: 4"

5. **Highly Engaged state**
   - If attentive continuously for >60 seconds → label changes to "HIGHLY ENGAGED"
   - Same weight (1.0) but different label — shows sustained focus

6. **Yawning detection**
   - Calculate Mouth Aspect Ratio (MAR) from lip landmarks
   - If MAR >0.6 for 2-4 seconds → "YAWNING"
   - Weight: 0.1

### End Result of Phase 2
```
┌─────────────────────────────────────────────┐
│                                             │
│   ┌──GREEN──┐     ┌──YELLOW─┐   ┌──RED──┐  │
│   │  Face   │     │  Face   │   │ Face  │  │
│   └─────────┘     └─────────┘   └───────┘  │
│   ATTENTIVE       LOOKING DOWN   DROWSY     │
│   (34 sec)        (Notes)        (5 sec)    │
│                                             │
│   ENGAGEMENT: 57% ●●●●●●○○○○ | Faces: 3   │
└─────────────────────────────────────────────┘
```

### Dependencies (New)
- None (same libraries, just more logic)

---

## PHASE 3: Edge Cases — "It's Smart About Real Situations"

### What It Does When Complete
Everything from Phase 2 + handles laughter, interruptions, note-taking patterns, and doesn't give false readings for normal classroom events.

### What You Can Demo
"Watch — when everyone laughs, the system recognizes it as a positive collective reaction instead of marking everyone as confused. When a student looks down and back up repeatedly, it knows they're taking notes."

### Tasks

1. **Note-taking pattern detector** (`features/note_taking_detector.py`)
   - Class: `NoteTakingDetector`
   - Tracks per-face: timestamps of "looking down" and "looking up" transitions
   - If alternation count >3 in last 60 seconds → classify as "LOOKING DOWN (Notes)" (weight 0.7)
   - If continuously down >30 sec with no alternation → "LOOKING DOWN (Extended)" (weight 0.2)

2. **Collective reaction detection** (`features/collective_detection.py`)
   - Class: `CollectiveDetector`
   - Every frame: check what percentage of faces show same unusual signal
   - If 70%+ mouths open simultaneously → "CLASS REACTION" (don't penalize)
   - If 70%+ heads turn same direction within 2 seconds → "EXTERNAL INTERRUPTION" (pause scoring)
   - Method: `check(faces_data)` → collective_state or None
   - When collective state active: override individual scoring

3. **Break detection**
   - If 0 faces detected for >30 seconds → enter "BREAK" mode
   - Pause all scoring and logging
   - When faces return → resume, log break duration
   - Store pre-break engagement for later comparison

4. **Overlay updates for collective states**
   - Blue boxes during collective events
   - Banner: "🎉 CLASS REACTION DETECTED" or "⏸ EXTERNAL INTERRUPTION — SCORING PAUSED"
   - "☕ BREAK MODE" when no faces

5. **Face position tracking (basic)**
   - Assign temporary position labels based on x-coordinate in frame
   - Left, Center-Left, Center-Right, Right
   - Used later for contagion detection
   - Don't track across disappearances — just current frame positions

### End Result of Phase 3
System handles real classroom situations without false readings. Demo: have everyone laugh → system shows blue boxes and "CLASS REACTION" instead of penalizing. Have someone look down and up repeatedly → shows "Notes" not "Distracted."

### Dependencies (New)
- None (pure logic additions)

---

## PHASE 4: Data & Reports — "It Remembers and Analyzes"

### What It Does When Complete
Everything from Phase 3 + logs data to CSV every 30 seconds + generates end-of-session report with graphs. Now it's actually USEFUL — teacher gets a report they can study.

### What You Can Demo
"After the session ends, here's the full report — engagement timeline, state breakdown, interval table, and when the class was most/least engaged."

### Tasks

1. **Session manager** (`core/session_manager.py`)
   - Class: `SessionManager`
   - Starts session: creates CSV file with timestamp name
   - Stores session metadata (subject, teacher name — input at start)
   - Method: `log_interval(data)` → writes one row to CSV every 30 seconds
   - Method: `end_session()` → finalizes CSV, triggers report generation
   - CSV columns: timestamp, total_faces, attentive, highly_engaged, briefly_distracted, distracted, looking_down_notes, looking_down_extended, drowsy, yawning, engagement_score, blink_rate, collective_event

2. **Data accumulator**
   - Between CSV writes (every 30 sec), accumulate frame-by-frame results
   - Calculate averages/counts for the interval
   - Reset accumulator after each CSV write

3. **End-of-session report** (`visualization/reports.py`)
   - Triggered when session ends (teacher presses 'E' or Ctrl+C)
   - Reads the session CSV with Pandas
   - Generates:

4. **Graph 1: Engagement Timeline (Line Chart)**
   - X-axis: time (minutes)
   - Y-axis: engagement % (0-100)
   - Color zones: green background above 70%, red background below 40%
   - Title: "Engagement Over Time"

5. **Graph 2: State Distribution (Pie Chart)**
   - Slices: % of total time in each state (across all faces)
   - Colors matching box colors (green, yellow, red)
   - Title: "Overall State Distribution"

6. **Graph 3: Interval Breakdown (Bar Chart)**
   - One group of bars per 5-minute interval
   - Stacked bars showing count of each state
   - Title: "State Composition Per Interval"

7. **Graph 4: Fatigue Indicator (Line Chart)**
   - X-axis: time
   - Y-axis: average blink rate (blinks/min)
   - Horizontal threshold line at 25 blinks/min
   - Title: "Fatigue Indicator (Blink Rate)"

8. **Summary statistics (printed + saved)**
   - Overall engagement %
   - Peak engagement (value + time)
   - Lowest engagement (value + time)
   - First half vs second half comparison
   - Total session duration
   - Average face count

### End Result of Phase 4
Session ends → 4 graphs pop up + summary printed to console + CSV saved in data/sessions/. Teacher has a complete lecture report.

### Dependencies (New)
- pandas
- matplotlib

---

## PHASE 5: Dashboard — "It Looks Professional"

### What It Does When Complete
Everything from Phase 4 + a Streamlit browser dashboard for post-session analysis + a minimal teacher live display window. Now it looks like a real product.

### What You Can Demo
"Here's the live teacher view — just a score and status. And here's the post-session dashboard in the browser with all the analytics."

### Tasks

1. **Teacher minimal display** (`visualization/teacher_display.py`)
   - Separate small OpenCV window (300×200 pixels)
   - Shows ONLY:
     - Large engagement percentage number
     - Color-coded dot (green/yellow/orange/red)
     - Status word (EXCELLENT/GOOD/DECLINING/LOW/CRITICAL)
     - Warning text when relevant
   - Updates every 3 seconds
   - Non-distracting — teacher glances at it like a clock

2. **Streamlit dashboard** (`visualization/dashboard.py`)
   - Run separately: `streamlit run visualization/dashboard.py`
   - Reads latest session CSV from data/sessions/
   - Page 1: Session Overview (4 metric cards + key stats)
   - Page 2: Engagement Timeline (interactive line chart)
   - Page 3: State Distribution (area chart + pie chart)
   - Page 4: Fatigue Analysis (blink rate chart)
   - Page 5: Interval Breakdown (color-coded table)
   - Page 6: Half-session comparison (first half vs second half)
   - Session selector dropdown (pick which session to view)

3. **Dashboard styling**
   - Color theme matching Engade branding
   - Clean layout with proper spacing
   - Responsive (works on different screen sizes)

4. **Session history**
   - Dashboard lists all past sessions in data/sessions/
   - Can select any session to view its report
   - Shows basic comparison: "This session vs your average"

### End Result of Phase 5
Two outputs: (1) tiny live window for teacher during class, (2) full browser dashboard after class. Looks like a real product, not a student project.

### Dependencies (New)
- streamlit

---

## PHASE 6: Unique Intelligence — "It Predicts and Correlates"

### What It Does When Complete
Everything from Phase 5 + event markers + fatigue prediction + contagion detection + methodology effectiveness report + auto-generated recommendations. This is what makes it uncopyable.

### What You Can Demo
"Watch — I press Q when I ask a question. The system measures the engagement response. At the end, it tells me which teaching methods worked best and when I should have taken a break."

### Tasks

1. **Event marker system** (`features/event_markers.py`)
   - Class: `EventMarker`
   - Listens for keyboard shortcuts during session:
     - Q = question asked
     - B = break started
     - D = discussion mode
     - A = activity/demo started
     - L = lecture resumed
     - S = slide changed
   - Logs event with timestamp and current engagement score
   - Flash confirmation on screen: "✓ QUESTION MARKED"
   - Stores engagement_before for each event
   - After 30 seconds, records engagement_after

2. **Discussion mode**
   - When 'D' pressed: switch scoring to participation mode
   - In participation mode: measure face movement/animation instead of forward-facing
   - When 'L' pressed: return to normal mode
   - Log participation rate during discussion

3. **Fatigue predictor** (`features/fatigue_predictor.py`)
   - Class: `FatiguePredictor`
   - Counts blinks per face per minute (EAR drops below threshold briefly = 1 blink)
   - Calculates rolling blink rate (blinks in last 60 seconds)
   - If blink rate >25/min → warning: "Fatigue building"
   - If blink rate >30/min → warning: "Engagement drop likely in 5 min"

4. **Engagement decay model** (`features/decay_model.py`)
   - Class: `DecayModel`
   - Tracks engagement score trend over last 3 minutes
   - If consistently declining (negative slope) → warning: "Attention fading"
   - Calculates "attention half-life": how many minutes until engagement drops 50% from peak

5. **Contagion tracker** (`features/contagion_tracker.py`)
   - Class: `ContagionTracker`
   - When Face A becomes distracted, start a 30-second watch window
   - If adjacent Face B (based on x-position proximity) becomes distracted within that window → log contagion event
   - Store: source position, target position, delay time
   - Report: which positions are susceptible, how many contagion events per session

6. **Methodology effectiveness report** (added to `visualization/reports.py`)
   - For each event marker type, calculate:
     - Average engagement before event
     - Average engagement after event (30 sec later)
     - Engagement boost = after - before
     - Duration of effect (how long until engagement drops back)
   - Generate bar chart: boost per intervention type
   - Generate before/after comparison

7. **Auto-generated recommendations** (added to `visualization/reports.py`)
   - Rule-based text generation:
     - If engagement drops below 60% after X minutes → "Consider interaction every X-5 minutes"
     - If questions show highest boost → "Questions are your most effective tool"
     - If fatigue threshold crossed at Y minutes → "A break at Y-2 minutes could prevent the dip"
     - If contagion detected → "Position [X] appears susceptible to neighbor influence"
   - Output as text section in report + dashboard page

8. **Dashboard additions** (update `visualization/dashboard.py`)
   - Page 7: Methodology Effectiveness (bar charts + before/after)
   - Page 8: Social Dynamics / Contagion (position diagram + events)
   - Page 9: Recommendations (auto-generated text)

### End Result of Phase 6
The full Engade system. Predicts fatigue, tracks social dynamics, correlates teaching methods with engagement, and gives actionable recommendations. Nobody can copy this in a semester.

### Dependencies (New)
- None (pure logic + existing libraries)

---

## Phase Summary Table

| Phase | Name | What Works After | Can Demo? | Key Addition |
|-------|------|-----------------|-----------|--------------|
| 1 | Foundation | Face detection + measurements on screen | ✓ | "It sees faces" |
| 2 | Intelligence | State classification + engagement score | ✓ | "It knows attention states" |
| 3 | Edge Cases | Handles laughter, notes, interruptions | ✓ | "It's smart about real situations" |
| 4 | Data & Reports | CSV logging + matplotlib graphs | ✓ | "It generates useful reports" |
| 5 | Dashboard | Streamlit browser UI + teacher display | ✓ | "It looks professional" |
| 6 | Unique Intelligence | Prediction + correlation + recommendations | ✓ | "It's uncopyable" |

---

## What Each Phase Adds to the Demo

| Phase | Demo Script |
|-------|-------------|
| After Phase 1 | "Open camera, show face boxes with numbers" (30 sec demo) |
| After Phase 2 | "Show states changing: look away → distracted, close eyes → drowsy" (1 min demo) |
| After Phase 3 | "Everyone laugh → system handles it. Look down/up → notes detected" (2 min demo) |
| After Phase 4 | "Run 3-min session, show CSV + graphs at end" (4 min demo) |
| After Phase 5 | "Show teacher display + full browser dashboard" (5 min demo) |
| After Phase 6 | "Press Q for question, show methodology report, show predictions" (5 min demo) |

---

## Risk Management

| Risk | Impact | Mitigation |
|------|--------|-----------|
| MediaPipe doesn't work on your laptop | Project dead | Test in Phase 1, day 1. If it fails, switch to dlib (backup) |
| DroidCam USB doesn't connect | Can't use phone | Develop on laptop webcam, phone is just for final demo |
| DeepFace too slow | Bonus feature lost | It's in extensions, not core. Project works without it |
| Streamlit confusing to set up | No dashboard | Matplotlib graphs from Phase 4 are still a complete report |
| 45-min session crashes | Demo fails | Test 10-min session first. Memory leak = bug in your code, fixable |
| Contagion detection unreliable | Unique feature weakened | It's Phase 6 — everything before it still works perfectly |

---

## Git Strategy

| Phase | Branch | Merge to main when |
|-------|--------|-------------------|
| Phase 1 | `feature/foundation` | Face detection + EAR + pose working |
| Phase 2 | `feature/classification` | States + scoring working |
| Phase 3 | `feature/edge-cases` | Collective + notes detection working |
| Phase 4 | `feature/reports` | CSV + graphs generating correctly |
| Phase 5 | `feature/dashboard` | Streamlit + teacher display working |
| Phase 6 | `feature/intelligence` | Events + prediction + contagion working |

Each merge = a working version on main. Teacher can check any commit and it runs.

---

## OOP Structure (Classes We Build)

| Class | File | Responsibility |
|-------|------|---------------|
| `CameraSource` | core/camera.py | Camera connection + frame retrieval |
| `FaceDetector` | core/face_detector.py | MediaPipe wrapper + landmark extraction |
| `AttentionAnalyzer` | core/attention_analyzer.py | EAR + pose + state classification + grace periods |
| `EngagementScorer` | core/engagement_scorer.py | Weighted scoring + rolling average |
| `SessionManager` | core/session_manager.py | CSV logging + session lifecycle |
| `NoteTakingDetector` | features/note_taking_detector.py | Up-down alternation pattern |
| `CollectiveDetector` | features/collective_detection.py | Laughter + interruption detection |
| `EventMarker` | features/event_markers.py | Keyboard shortcuts + event logging |
| `FatiguePredictor` | features/fatigue_predictor.py | Blink rate tracking + warnings |
| `DecayModel` | features/decay_model.py | Engagement trend analysis |
| `ContagionTracker` | features/contagion_tracker.py | Social spread detection |
| `OverlayRenderer` | visualization/overlay.py | Drawing on video frames |
| `TeacherDisplay` | visualization/teacher_display.py | Minimal score window |
| `ReportGenerator` | visualization/reports.py | Matplotlib graphs + recommendations |

14 classes across 14 files. Clean separation of concerns. Each class does one thing.

---

## Extensions (After All 6 Phases — If Time Allows)

| Extension | What It Adds | Depends On |
|-----------|-------------|-----------|
| Iris/Gaze tracking refinement | Reduces false positives — detects "head turned but eyes still on screen" | Phase 2 complete |
| Sleeping state escalation | Eyes closed >15 sec escalates from DROWSY to SLEEPING (different label + warning) | Phase 2 complete |
| Smile/emotion classification | Distinguish laughter from shock/surprise in collective events via DeepFace | Phase 3 complete |
| DeepFace emotion layer | "Interested" + "Confused" states | Phase 2 complete |
| Lighting quality score | Detect low-light conditions, reduce confidence or mark state "UNCERTAIN" | Phase 2 complete |
| Adaptive confidence threshold | Raise detection confidence in poor conditions to reject noisy detections | Phase 1 complete |
| CLAHE frame preprocessing | Histogram equalization to improve detection in dim/bright classrooms | Phase 1 complete |
| Adaptive frame skipping | Skip frames when FPS drops below target to maintain responsiveness | Phase 1 complete |
| Calibration phase | 30-sec "learn your normal" at session start to personalize yaw/pitch baselines | Phase 2 complete |
| Confidence-aware state output | Add "UNCERTAIN" state when detection confidence is low instead of guessing | Phase 2 complete |
| Session comparison | "Monday vs Friday" analysis | Phase 4 complete |
| PDF export | Professional document output | Phase 4 complete |
| Auto-discussion detection | No need for teacher to press 'D' | Phase 3 complete |
| Video file input | Process recorded .mp4 files | Phase 1 complete |
| Configurable thresholds UI | Sliders in Streamlit | Phase 5 complete |
| Engagement prediction | "Will drop in 5 min" | Phase 6 complete |
| Sound alerts | Audio warning for critical engagement | Phase 2 complete |
| Multi-scale detection | Run detection at multiple zoom levels to catch distant faces | Phase 1 complete |
| Spatial bounds filtering | Reject detections outside valid classroom area (reduce false positives) | Phase 1 complete |

---

## Known Limitations & Design Decisions

| Issue | Current Behavior | Why It's Correct | Future Improvement |
|-------|-----------------|------------------|-------------------|
| Dark room false "attentive" | System detects face with low confidence, assigns attentive | Classroom has lights on — dark is not a valid use case | Lighting quality score + CLAHE preprocessing |
| Drowsy detection 3 sec delay | Waits 3 sec before labeling drowsy | Prevents false triggers on normal/slow blinks | Could reduce to 2.5 sec if too slow for demo |
| Engagement score feels slow | Rolling average over 50 frames (~3 sec) | Prevents jittery score jumps from single-frame noise | Reduce to 30 frames in config if needed |
| Yaw threshold 20° | Head turn >20° starts distraction timer | Reasonable for camera facing students head-on | Bump to 25° in config, or add calibration phase |
| Looking down unreliable | Depends on camera angle (pitch measurement) | Works better with camera above students | Phase 3 note-taking pattern helps regardless |
| Max 5 faces | System targets 2-5 faces (single camera) | Hardware limitation of phone/webcam at 1-2m | Multi-camera setup for full classroom (future work) |
| No persistent identity | Face disappears → timer resets, new ID on return | Aggregate engagement doesn't need individual tracking | Hungarian algorithm tracking (future work, needs scipy) |
| No body pose analysis | Only face geometry used (EAR, yaw, pitch, MAR) | Face signals are most reliable for engagement | Body pose via MediaPipe Pose (different model, future work) |
| Glasses may affect EAR | Reflections can distort eye landmark detection | Most students don't wear reflective glasses | Document as environmental requirement |

---

## How to Start (Day 1)

1. Create project folder: `engade/`
2. Run: `pip install opencv-python mediapipe numpy`
3. Write 10 lines: open webcam, show frame, quit on 'q'
4. If that works → you're in Phase 1
5. Add MediaPipe face detection
6. If faces detected → Phase 1 is 50% done
7. Add EAR + head pose calculations
8. Phase 1 complete → commit, move to Phase 2
