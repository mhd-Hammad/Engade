<p align="center">
  <img src="engade-logo.svg" alt="Engade logo" height="80">
</p>

# Engade

**"See how your class feels before they tell you."**

Engade is a real-time classroom engagement monitor. A camera faces the students, a face-landmark model finds each face, and rule-based logic turns head pose, eye openness and mouth movement into an engagement score. The teacher sees that score live and gets a post-lecture dashboard that shows which teaching methods held attention.

> **Semester project.** Built as a semester project for the **Introduction to AI** course.

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-blue">
  <img alt="OpenCV" src="https://img.shields.io/badge/OpenCV-4.10-green">
  <img alt="MediaPipe" src="https://img.shields.io/badge/MediaPipe-0.10-orange">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-dashboard-red">
</p>

Engade estimates engagement from observable signals such as head direction and blink rate. It does not read emotions, identify students, or store video.

![Architecture](docs/architecture.svg)

## About this project

### Decisions

- **Behaviour, not emotion.** We measure geometry such as "head turned 30° for 10 s". Emotion models like DeepFace take about 300 to 500 ms per face on CPU, which would drop the app to about 2 FPS.
- **Pre-trained model plus our own rules.** We had no labelled classroom dataset, and explicit thresholds are easy to explain and tune.
- **Time matters.** A single frame of a turned head says little, so durations and grace periods do most of the work.
- **Privacy.** Everything runs locally. No video is stored, only per-30-second aggregates.
- **Live loop and dashboard are separate.** They share data through CSV files, so the dashboard works without a camera.

### What we learned

- Turning landmarks into meaningful states took far more work than running the model.
- Grace periods cut false alarms more than tuning any single threshold.
- Laughter, announcements, breaks and note-taking each break a naive "head turned means distracted" rule.
- Being clear about what the system can't measure made the design simpler and easier to defend.

### Limitations

- Can't detect daydreaming: a blank stare with open eyes looks attentive.
- Notes vs. phone is an approximation, since both are "head down".
- Reliable for about 2 to 4 faces per camera, and needs front-facing light.
- Starting and stopping sessions from the dashboard only works on Windows.

## Features

![Features](docs/features.svg)

## Quick start

You need Python 3.10+ and a webcam (or a phone camera via DroidCam). The face model is already in `models/`.

```bash
git clone https://github.com/mhd-Hammad/Engade.git
cd Engade
pip install -r requirements.txt

python main.py                              # live monitoring
streamlit run visualization/dashboard.py    # dashboard
```

**Keys on the camera window:** `1` question · `2` break · `3` discussion · `4` activity · `5` resume · `q` quit and save.

## Dashboard

- **Teacher accounts.** A teacher registers with a name and optional department, gets an ID (for example `ab-1234`), and logs in with name and ID.
- **Classes.** Create classes by degree, program, course, semester, term and section. Each class keeps its own session history.
- **Start a session.** Pick a class, name the session and start monitoring from the browser.
- **Session analytics.** Filter by class and session to see the engagement timeline, state mix, fatigue, first vs. second half, method effectiveness and recommendations.

Data is stored locally in `data/teachers/<teacher>/<class>/` and is git-ignored.

## Technical details

### Open source stack

| Library | Role |
|---|---|
| [MediaPipe](https://github.com/google-ai-edge/mediapipe) 0.10 | Face detection and landmarks (the AI model) |
| [OpenCV](https://github.com/opencv/opencv-python) 4.10 | Camera, head pose, drawing, windows |
| [NumPy](https://numpy.org) / [pandas](https://pandas.pydata.org) | Math, regression, CSV logging |
| [Matplotlib](https://matplotlib.org) / [Seaborn](https://seaborn.pydata.org) / [Plotly](https://plotly.com/python/) | Charts |
| [Streamlit](https://streamlit.io) 1.41 | Dashboard |

All are free and open source. No API keys or cloud services are needed.

### Face model

MediaPipe **FaceLandmarker** is a pre-trained neural network from Google. It returns **478 landmarks** per face and tracks up to 5 faces on the CPU. Engade uses **20** of them:

- **12 eye points** (6 per eye) for the eye aspect ratio (EAR), which detects blinks and drowsiness
- **6 anchor points** (nose, chin, eye corners, mouth corners) for head pose
- **4 lip points** for the mouth aspect ratio (MAR), which detects yawns and laughter

### Head pose

The 6 anchor points are matched to a generic 3D face model and solved with OpenCV `solvePnP`. This gives **yaw** (left/right, used for "looking away") and **pitch** (up/down, used for "looking down"). The angles are approximate because the camera isn't calibrated, but they are enough to tell "facing the board" from "turned away".

### Attention logic

Each frame, every face gets one condition, checked in this order. A timer then decides when the condition becomes a state. Until then, the face keeps its previous state.

| Condition | Becomes | Weight |
|---|---|---|
| Eyes closed (EAR < 0.2) | Drowsy after 3 s (blinks under 0.5 s ignored) | 0.0 |
| Mouth open (MAR > 0.6) | Yawning after 2 s | 0.1 |
| Head turned (yaw beyond 20°) | Briefly distracted after 2 s, distracted after 5 s | 0.5 / 0.2 |
| Head down (pitch below -12°) | After 10 s: notes if the head keeps coming up (3+ moves in 30 s), extended if down over 30 s | 0.7 / 0.2 |
| Facing forward | Attentive, highly engaged after 60 s | 1.0 |

The class score is the average weight across faces, smoothed over 50 frames. If 70% or more of faces react together, the class is treated as a group. Shared laughter isn't penalised, and a shared turn toward the door pauses scoring. All thresholds are in [`config.py`](config.py).

## Project structure

```
main.py          entry point and main loop
config.py        all thresholds
core/            camera, face detection, classification, scoring, logging
features/        note-taking, collective events, breaks, fatigue, decay, contagion, event markers
visualization/   live overlay, teacher display, Streamlit dashboard
models/          MediaPipe face model
docs/            diagrams
```
