"""
Engade — Main entry point.
Starts the classroom engagement monitoring session.

Features (Phase 1-5):
- Face detection with MediaPipe FaceLandmarker
- EAR calculation (eye openness)
- Head pose estimation (yaw, pitch, roll)
- State classification with grace periods
- Engagement scoring (weighted, rolling average)
- Yawning detection (MAR)
- Note-taking pattern detection
- Collective reaction detection
- Break detection
- Face position tracking
- CSV session logging (every 30 seconds)
- Teacher minimal display (separate window)
- End-of-session matplotlib report

Press 'q' to quit.
"""

import sys
import time
import os
import signal

import cv2

from core.camera import CameraSource
from core.face_detector import FaceDetector
from core.attention_analyzer import calculate_ear, calculate_head_pose, calculate_mar, AttentionAnalyzer
from core.engagement_scorer import EngagementScorer
from core.session_manager import SessionManager
from features.note_taking_detector import NoteTakingDetector
from features.collective_detection import CollectiveDetector
from features.break_detector import BreakDetector
from features.position_tracker import PositionTracker
from features.event_markers import EventMarker
from features.fatigue_predictor import FatiguePredictor
from features.decay_model import DecayModel
from features.contagion_tracker import ContagionTracker
from visualization.overlay import OverlayRenderer
from visualization.teacher_display import TeacherDisplay
from config import CONFIG


def main():
    """Run the Engade engagement monitoring system."""
    print("=" * 50)
    print("  ENGADE — Classroom Engagement Monitor")
    print("  'See how your class feels before they tell you'")
    print("=" * 50)
    print()

    # Initialize modules
    print("[1/5] Opening camera...")
    try:
        camera = CameraSource()
    except ConnectionError as e:
        print(f"\n{e}")
        print("Make sure your webcam is connected or DroidCam is running.")
        sys.exit(1)

    print("[2/5] Loading face detection model...")
    detector = FaceDetector()

    print("[3/5] Initializing analyzers...")
    analyzer = AttentionAnalyzer()
    scorer = EngagementScorer()
    note_detector = NoteTakingDetector()
    collective_detector = CollectiveDetector()
    break_detector = BreakDetector()
    position_tracker = PositionTracker()
    fatigue_predictor = FatiguePredictor()
    decay_model = DecayModel()
    contagion_tracker = ContagionTracker()

    print("[4/5] Starting session logger...")
    session = SessionManager()

    # Event marker uses same directory as session CSV (organized folder)
    event_marker = EventMarker(session.session_dir, session.session_id)

    print("[5/5] Initializing displays...")
    overlay = OverlayRenderer()
    teacher = TeacherDisplay()

    # Handle forced termination (from dashboard stop button)
    def _cleanup_on_signal(signum, frame):
        """Ensure session data is saved on forced termination."""
        print("\n[SIGNAL] Received termination signal, saving session...")
        try:
            session.end_session()
            event_marker.close()
        except Exception:
            pass
        sys.exit(0)

    signal.signal(signal.SIGBREAK, _cleanup_on_signal)
    signal.signal(signal.SIGINT, _cleanup_on_signal)

    # Warm up camera
    print("\nWarming up camera...")
    time.sleep(1)
    for _ in range(10):
        camera.get_frame()

    print("\n--- SESSION STARTED ---")
    print(f"CSV: {session.csv_path}")
    print("Press 'q' to quit and generate report.")
    print("\nEvent markers (press on camera window):")
    print("  1 = Question  |  2 = Break  |  3 = Discussion")
    print("  4 = Activity  |  5 = Resume Lecture")
    print()

    # Main loop
    try:
        while True:
            # Read frame
            frame = camera.get_frame()
            if frame is None:
                continue

            h, w = frame.shape[:2]

            # Detect faces
            faces = detector.detect(frame)

            # Classify each face
            faces_data = []
            states_list = []

            for i, landmarks in enumerate(faces):
                ear = calculate_ear(landmarks)
                yaw, pitch, roll = calculate_head_pose(landmarks, frame.shape)
                mar = calculate_mar(landmarks)

                # Track blinks for fatigue prediction
                fatigue_result = fatigue_predictor.update(i, ear)

                # Classify state
                result = analyzer.classify(ear, yaw, pitch, face_id=i, mar=mar)
                state = result["state"]

                # Refine with note-taking pattern
                is_down = pitch < CONFIG["PITCH_DOWN_THRESHOLD"]
                note_result = note_detector.update(i, is_down)
                if state == "looking_down" and note_result:
                    state = note_result
                # Don't call update twice — it's already called above

                faces_data.append({
                    "landmarks": landmarks,
                    "ear": ear,
                    "yaw": yaw,
                    "pitch": pitch,
                    "roll": roll,
                    "mar": mar,
                    "state": state,
                    "duration": result["duration"],
                })
                states_list.append(state)

            # Collective detection
            collective_state = collective_detector.check(faces_data)

            # Break detection
            current_engagement = scorer._get_smoothed()
            break_status = break_detector.update(len(faces), current_engagement)

            # Calculate engagement (with overrides)
            if break_detector.is_on_break:
                engagement = current_engagement
            elif collective_state == "class_reaction":
                engagement = scorer.calculate(["attentive"] * len(states_list))
            elif collective_state == "external_interruption":
                engagement = scorer._get_smoothed()
            else:
                engagement = scorer.calculate(states_list)

            # Engagement decay tracking
            decay_result = decay_model.update(engagement)

            # Position tracking
            positions = position_tracker.assign_positions(faces_data, w)

            # Contagion detection (needs 2+ faces)
            contagion_event = contagion_tracker.update(faces_data, positions)

            # Log to CSV — label with active mode, including breaks
            is_on_break = break_detector.is_on_break or event_marker.active_mode == "BREAK"

            if is_on_break:
                # Still log during break — but label it as "break"
                session.on_frame({
                    "face_count": 0,
                    "states": [],
                    "engagement": 0,
                    "collective_event": "break",
                    "blink_rate": 0,
                })
            else:
                # Determine event label for CSV
                csv_event = collective_state  # From collective detector
                if event_marker.active_mode == "DISCUSSION MODE":
                    csv_event = "discussion"
                elif event_marker.active_mode == "ACTIVITY MODE":
                    csv_event = "activity"

                session.on_frame({
                    "face_count": len(faces),
                    "states": states_list,
                    "engagement": engagement,
                    "collective_event": csv_event,
                    "blink_rate": fatigue_predictor.get_average_blink_rate(),
                    "contagion_events": 1 if contagion_event else 0,
                })

            # Display — main window
            if is_on_break:
                cv2.rectangle(frame, (0, 0), (w, h), (80, 80, 80), -1)
                cv2.putText(frame, "BREAK MODE", (w // 2 - 120, h // 2 - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 200, 255), 3)

                # Show duration from either auto-break or manual break
                if break_detector.is_on_break:
                    duration_text = f"Duration: {break_detector.break_duration:.0f}s"
                elif event_marker._mode_start_time:
                    manual_duration = time.time() - event_marker._mode_start_time
                    duration_text = f"Duration: {manual_duration:.0f}s"
                else:
                    duration_text = "Duration: 0s"

                cv2.putText(frame, duration_text,
                            (w // 2 - 80, h // 2 + 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
                cv2.putText(frame, "Press 5 to resume | Scoring paused",
                            (w // 2 - 150, h // 2 + 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
            else:
                overlay.draw(frame, faces_data, engagement, collective_state,
                            active_mode=event_marker.active_mode)

            # Draw event flash on frame if active (bottom-left, not overlapping mode badge)
            flash = event_marker.get_flash_text()
            if flash:
                flash_y = h - 55
                # Small pill background
                text_size = cv2.getTextSize(flash, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)[0]
                cv2.rectangle(frame, (8, flash_y - 14), (18 + text_size[0], flash_y + 4),
                              (30, 60, 30), -1)
                cv2.putText(frame, flash, (12, flash_y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (100, 255, 100), 1)

            cv2.imshow("Engade", frame)

            # Display — teacher window
            warning = ""
            # Show active mode with resume hint
            if event_marker.active_mode:
                warning = f"{event_marker.active_mode} | Press 5 to resume lecture"
            # Show last event flash (e.g. "QUESTION ASKED")
            elif event_marker.get_flash_text():
                warning = event_marker.get_flash_text()
            # Show fatigue warning
            elif fatigue_predictor.get_warning():
                warning = fatigue_predictor.get_warning()
            # Show decay warning
            elif decay_result.get("warning"):
                warning = decay_result["warning"]
            # Show engagement warning
            elif engagement < 40:
                warning = "Low engagement! Try a question (1)"
            elif break_detector.is_on_break:
                warning = "BREAK MODE"

            # Count events by type
            event_counts = {}
            for ev in event_marker.events:
                etype = ev["event_type"]
                event_counts[etype] = event_counts.get(etype, 0) + 1

            teacher.update(engagement, face_count=len(faces),
                          states_list=states_list, warning=warning,
                          event_counts=event_counts)

            # Update event markers (check pending 30-sec follow-ups)
            event_marker.update(engagement)

            # Handle keys
            key = cv2.waitKey(1) & 0xFF

            # Check event markers first (keys 1-5)
            if event_marker.handle_key(key, engagement):
                # Toggle discussion mode in analyzer
                if event_marker.active_mode == "DISCUSSION MODE":
                    analyzer.set_discussion_mode(True)
                elif event_marker.active_mode is None:
                    analyzer.set_discussion_mode(False)
                    # Also reset break detector when resuming (key 5)
                    break_detector._is_on_break = False
                    break_detector._no_face_start = None
            elif key == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nInterrupted by user.")

    # Clean exit
    print("\n--- SESSION ENDED ---")

    # If no session name was set, ask now
    if not session._subject_name or session._subject_name == "Unnamed Session":
        try:
            name = input("\nEnter a name for this session (or press Enter to skip): ").strip()
            if name:
                session._subject_name = name
        except (EOFError, KeyboardInterrupt):
            pass

    # End session and get CSV path
    csv_path = session.end_session()
    event_marker.close()
    print(f"Total break time: {break_detector.total_break_time:.0f}s")
    print(f"Events marked: {len(event_marker.events)}")
    print(f"Contagion events: {contagion_tracker.event_count}")

    # Release resources
    camera.release()
    detector.release()
    teacher.close()
    cv2.destroyAllWindows()

    # Remove session lock file (check both old and new locations)
    for lock_dir in [session.session_dir,
                     os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sessions")]:
        lock_file = os.path.join(lock_dir, "_session_active.lock")
        if os.path.exists(lock_file):
            os.remove(lock_file)

    # Generate end-of-session report (terminal summary only — graphs in Streamlit dashboard)
    if session.rows_written > 0:
        print("\nSession saved. View detailed graphs in the dashboard:")
        print(f"  streamlit run visualization/dashboard.py")
        print()

        # Print quick summary from CSV
        try:
            import pandas as pd
            df = pd.read_csv(csv_path)
            # Filter to only this session's data
            df = df[df["session_id"] == session.session_id]
            if df.empty:
                print("  (No data rows for this session)")
            else:
                duration_min = len(df) * 0.5  # Each row = ~30 sec
                avg_eng = df["engagement_score"].mean()
                peak = df["engagement_score"].max()
                lowest = df["engagement_score"].min()

                print("=" * 50)
                print("  ENGADE — SESSION SUMMARY")
                print("=" * 50)
                print(f"\n  Duration: {duration_min:.1f} minutes")
                print(f"  Data points: {len(df)} intervals")
                print(f"  Average faces: {df['total_faces'].mean():.1f}")
                print(f"\n  Overall Engagement: {avg_eng:.1f}%")
                print(f"  Peak: {peak:.1f}%")
                print(f"  Lowest: {lowest:.1f}%")
                print(f"\n  Average blink rate: {df['blink_rate'].mean():.1f} /min")
                print("\n" + "=" * 50)
        except Exception as e:
            print(f"  (Could not generate summary: {e})")
    else:
        print("\nSession too short for report (no data logged).")

    print("Goodbye.")


if __name__ == "__main__":
    main()
