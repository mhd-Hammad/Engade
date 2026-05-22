# Engade — Feature Reference

## How to Run

Live monitoring:
  python main.py

Post-session dashboard:
  streamlit run visualization/dashboard.py


---

## Keyboard Shortcuts (press on camera window)

| Key | Action | What happens |
|-----|--------|-------------|
| 1 | Question marked | Records timestamp + engagement before/after (30 sec) |
| 2 | Break mode | Pauses scoring, shows break screen, logs as "break" in CSV |
| 3 | Discussion mode | Stops penalizing head turns (students face each other) |
| 4 | Activity mode | Marks activity period in CSV |
| 5 | Resume lecture | Clears any active mode, back to normal scoring |
| q | Quit session | Ends session, saves data, asks for session name |

---

## Attention States (Automatic Detection)

| State | How it activates | Color | Engagement Weight |
|-------|-----------------|-------|-------------------|
| ATTENTIVE | Face forward, eyes open, yaw <20°, pitch >-12° | Green | 1.0 |
| HIGHLY ENGAGED | Attentive continuously for 60+ seconds | Dark green | 1.0 |
| BRIEFLY DISTRACTED | Head turned >20° for 2-5 seconds | Orange | 0.5 |
| DISTRACTED | Head turned >20° for 5+ seconds | Red | 0.2 |
| LOOKING DOWN (Notes) | Head down + up-down alternation 3+ times in 60 sec | Dark yellow | 0.7 |
| LOOKING DOWN (Extended) | Head down continuously 30+ sec, no alternation | Dark orange | 0.2 |
| DROWSY | Eyes closed (EAR <0.2) for 3+ seconds | Purple | 0.0 |
| YAWNING | Mouth open (MAR >0.6) for 2+ seconds | Teal | 0.1 |

---

## Grace Periods (Prevents False Alarms)

| Situation | Grace period | What happens |
|-----------|-------------|-------------|
| Normal blink | <0.5 sec | Ignored — stays in previous state |
| Quick head turn | <2 sec | Ignored — stays ATTENTIVE |
| Brief look down | <10 sec | Stays in previous state |
| Yawn start | <2 sec | Ignored — might just be talking |

---

## Collective Events (Automatic, needs 2+ faces)

| Event | How it triggers | Effect |
|-------|----------------|--------|
| CLASS REACTION | 70%+ faces have mouth open simultaneously | Blue boxes, engagement NOT penalized |
| EXTERNAL INTERRUPTION | 70%+ faces turn same direction | Blue boxes, scoring PAUSED |
| BREAK (auto) | 0 faces detected for 30+ seconds | Gray screen, scoring paused |

---

## Warnings (Teacher Display)

| Warning | When it shows | What to do |
|---------|--------------|-----------|
| "Fatigue building" | Average blink rate >25/min | Consider a break soon |
| "Engagement drop likely in 5 min" | Blink rate >30/min | Take a break or change activity |
| "Attention fading" | Engagement declining >2%/min for 3 min | Ask a question or start activity |
| "Attention fading rapidly" | Engagement declining >5%/min | Immediate intervention needed |
| "Low engagement! Try a question (1)" | Engagement below 40% | Press 1 to mark a question |

---

## Data Storage

| File | Location | Content |
|------|----------|---------|
| Session CSV | data/sessions/session_YYYY-MM-DD_HH-MM-SS.csv | Engagement data every 30 sec |
| Events CSV | data/sessions/events_YYYY-MM-DD_HH-MM-SS.csv | Teacher event markers with before/after |
| Metadata | data/sessions/session_..._meta.json | Session name, duration, start time |

---

## CSV Columns (Session)

| Column | What it stores |
|--------|---------------|
| timestamp | End time of 30-sec window |
| total_faces | Average face count in window |
| attentive | Frame count in attentive state |
| highly_engaged | Frame count in highly engaged state |
| briefly_distracted | Frame count in briefly distracted state |
| distracted | Frame count in distracted state |
| looking_down_notes | Frame count in note-taking state |
| looking_down_extended | Frame count in extended down state |
| drowsy | Frame count in drowsy state |
| yawning | Frame count in yawning state |
| engagement_score | Average engagement % for this window |
| blink_rate | Average blinks per minute |
| collective_event | Label: none/break/discussion/activity/class_reaction/interruption |
| frames_in_window | Total frames processed in this 30 sec |

---

## Dashboard Pages (Streamlit)

| Page | What it shows |
|------|--------------|
| Home | Start/Stop session button, quick stats |
| Session Analytics → Engagement Timeline | Line chart of engagement over time |
| Session Analytics → State Distribution | Bar chart + percentages of each state |
| Session Analytics → Interval Breakdown | Full data table |
| Session Analytics → Fatigue | Blink rate over time |
| Session Analytics → Half-Session | First half vs second half comparison |
| Session Analytics → Methodology | Which teaching methods gave best boost |
| Session Analytics → Recommendations | Auto-generated text advice |

---

## Teacher Display (Small Window)

Shows at all times:
- Large engagement % number
- Color dot (green/yellow/orange/red)
- Status word (EXCELLENT/GOOD/DECLINING/LOW/CRITICAL)
- Face count
- State breakdown (Engaged:X Distracted:Y Other:Z)
- Active mode warning (if in discussion/activity/break)
- Event counts (Q:2 | Act:1 | Disc:1)
- Key hints (1:Q 2:Break 3:Disc 4:Act 5:Resume)

Updates every 3 seconds (non-distracting).

---

## Engagement Score Formula

Score = (sum of all face weights) / (total faces × 1.0) × 100%

Smoothed with rolling average over 50 frames (~3 seconds).

Example: 3 faces — attentive(1.0) + distracted(0.2) + notes(0.7) = 63%

---

## Unique Intelligence Features

| Feature | What it does | How it helps |
|---------|-------------|-------------|
| Fatigue prediction | Tracks blink rate, warns before engagement drops | Teacher can intervene early |
| Engagement decay | Tracks score trend over 3 min, calculates half-life | Predicts when class will lose focus |
| Contagion detection | Tracks distraction spreading between adjacent faces | Shows social dynamics |
| Methodology effectiveness | Compares engagement before/after each intervention | Shows what teaching methods work |
| Auto-recommendations | Rule-based advice from session data | Actionable teaching improvement |
| Note-taking pattern | Distinguishes notes from phone use via alternation | Fewer false positives |
| Collective reaction | Detects laughter/interruption, doesn't penalize | Fair scoring |

---

## Config (All Thresholds)

File: config.py — change any value without touching code.

Key thresholds:
- EAR_THRESHOLD: 0.2 (below = eyes closed)
- YAW_THRESHOLD: 20 (degrees, beyond = looking away)
- PITCH_DOWN_THRESHOLD: -12 (degrees, below = looking down)
- DISTRACTION_GRACE: 2 (seconds before "briefly distracted")
- FULL_DISTRACTION_TIME: 5 (seconds before "distracted")
- DROWSY_DURATION: 3 (seconds eyes closed = drowsy)
- FATIGUE_BLINK_RATE: 25 (blinks/min = fatigue warning)
- COLLECTIVE_THRESHOLD: 0.7 (70% of faces for collective event)
- CSV_LOG_INTERVAL: 30 (seconds between CSV writes)
