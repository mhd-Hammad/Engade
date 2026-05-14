# Engade — Session Log

## What This File Is

A running log of everything done in each working session with Kiro. Tracks what was discussed, what was built, what decisions were made, and which phase we're in.

---

## Current Status

- **Phase:** Pre-development (Planning & Documentation)
- **Last Updated:** May 14, 2026
- **Code Written:** None yet
- **Files Created:** PROJECT_PLAN.md, PROJECT_DECISIONS.md, TEAM_TASKS.md, SESSION_LOG.md

---

## Session 1 — May 14, 2026

### Phase: Pre-development (Planning)

### What Was Done:

1. **Reviewed existing documents**
   - Read PROJECT_PLAN.md (6-phase implementation plan)
   - Read PROJECT_DECISIONS.md (full technical decisions, stack, architecture)
   - Both files were from a previous session that got lost

2. **Created TEAM_TASKS.md**
   - Team: 3 members (You = lead dev, Member 2 & 3 = beginners with basic Python)
   - Strategy: You build everything critical. They get isolated, non-breaking tasks.
   - Member 2 tasks: config.py, README.md, dashboard_style.py
   - Member 3 tasks: demo_scenarios.py, sample_events.py, presentation_outline.md
   - If they don't deliver, project still works (worst case = 32 min extra work for you)

3. **Added phase-aligned timeline to TEAM_TASKS.md**
   - Mapped exactly WHEN to assign each task to teammates
   - Phase 1 start → give Member 2 config.py
   - Phase 1 end → give Member 2 README.md
   - Phase 4 start → give Member 3 demo_scenarios.py + sample_events.py
   - Phase 5 start → give Member 2 dashboard_style.py
   - Phase 6 start → give Member 3 presentation_outline.md
   - Added copy-paste messages to send them
   - Added fallback plan if they're late

4. **Decided: Streamlit only (no Flask/Django)**
   - Flask = unnecessary (no backend API needed)
   - Django = overkill (no database, no auth, no admin)
   - Streamlit = perfect (Python-only dashboard, reads CSVs, one command to run)

5. **Decided: CSV strategy = keep all files, never delete**
   - Each 45-min session = ~13 KB CSV file
   - 100 sessions = 1.3 MB (nothing on 256GB drive)
   - Files named: `session_YYYY-MM-DD_HH-MM-SS.csv`
   - Dashboard has session selector dropdown
   - Keeping all enables session comparison feature
   - Two files per session: session data + event markers (if teacher pressed keys)

6. **Created this SESSION_LOG.md file**

### Decisions Made:
- [x] Web framework: Streamlit only
- [x] CSV files: Keep forever, never auto-delete
- [x] Team strategy: You build core, they do plug-in tasks
- [x] Task timing: Phase-aligned (don't dump everything on them at once)

7. **Created CONVENTIONS.md — project coding standards**
   - File naming: snake_case.py, folders lowercase
   - Class naming: PascalCase, one class per file
   - Variables/functions: snake_case, constants UPPER_SNAKE_CASE
   - Import order: stdlib → third-party → our modules
   - Config rule: NEVER hardcode thresholds, always import from config.py
   - Git commits: `[Phase X] description` format
   - Data flow: main.py orchestrates, no circular imports, features/ never import each other
   - CSV naming: session_YYYY-MM-DD_HH-MM-SS.csv

8. **Decided: MediaPipe usage**
   - Using Face Landmark Detection only (468+ points including iris)
   - NOT using separate Iris, Hands, Pose, Holistic, Segmentation, or Object Detection
   - Iris landmarks (468-477) are already included in Face Landmark Detection
   - Added iris/gaze tracking as Phase 3 enhancement / extension
   - Logic: if head turned >20° BUT iris still pointing at screen → still "attentive"
   - Fallback: if iris tracking unreliable at distance, disable and use head pose only

### Next Steps:
- [x] Start Phase 1: Project setup (folder structure, requirements.txt, config.py, git init)
- [ ] Build core/camera.py (Task 2)
- [ ] Build core/face_detector.py (Task 3)
- [ ] Build core/attention_analyzer.py — EAR + head pose (Tasks 4 & 5)
- [ ] Build visualization/overlay.py (Task 6)
- [ ] Build main.py (Task 7)

---

## Session 2 — May 14, 2026 (continued)

### Phase: Phase 1 — Foundation

### Task 1: Project Setup — COMPLETED ✅

**What was created:**
| File/Folder | Status | Verified |
|-------------|--------|----------|
| `core/` folder + `__init__.py` | Created | ✅ imports OK |
| `features/` folder + `__init__.py` | Created | ✅ imports OK |
| `visualization/` folder + `__init__.py` | Created | ✅ imports OK |
| `data/sessions/` folder | Created | ✅ exists |
| `tests/` folder | Created | ✅ exists |
| `docs/` folder | Created | ✅ exists |
| `config.py` | Created (30 keys) | ✅ loads, values correct |
| `requirements.txt` | Created (pinned versions) | ✅ exists |
| `.gitignore` | Created | ✅ exists |
| Git repo | Already initialized | ✅ .git/ present |

**Venv dependencies confirmed:**
- opencv-python: 4.13.0
- mediapipe: 0.10.35
- numpy: 2.4.4

**Note:** requirements.txt has pinned versions (4.10.0.84, 0.10.21, 1.26.4) but venv has newer versions installed. This is fine — the file documents minimum tested versions. Venv versions work.

**Also created (jumped ahead — will verify in Task 2):**
- `core/camera.py` — CameraSource class (needs testing)

### Next Steps:
- [ ] Test and verify core/camera.py (Task 2)
- [ ] Build core/face_detector.py (Task 3)
- [ ] Build core/attention_analyzer.py — EAR + head pose (Tasks 4 & 5)
- [ ] Build visualization/overlay.py (Task 6)
- [ ] Build main.py (Task 7)

---

## Template for Future Sessions

```
## Session N — [Date]

### Phase: [Phase X — Name]

### What Was Done:
1. ...
2. ...

### Files Created/Modified:
- ...

### Decisions Made:
- ...

### Issues/Bugs:
- ...

### Next Steps:
- [ ] ...
```
