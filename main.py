"""
Engade — Main entry point.
Starts the classroom engagement monitoring session.
Press 'q' to quit.
"""

import sys
import time

import cv2

from core.camera import CameraSource
from core.face_detector import FaceDetector
from core.attention_analyzer import calculate_ear, calculate_head_pose, calculate_mar, AttentionAnalyzer
from core.engagement_scorer import EngagementScorer
from features.note_taking_detector import NoteTakingDetector
from features.collective_detection import CollectiveDetector
from features.break_detector import BreakDetector
from features.position_tracker import PositionTracker
from visualization.overlay import OverlayRenderer
from config import CONFIG


def main():
    """Run the Engade engagement monitoring system."""
    print("=" * 50)
    print("  ENGADE — Classroom Engagement Monitor")
    print("  'See how your class feels before they tell you'")
    print("=" * 50)
    print()

    # Initialize modules
    print("[1/4] Opening camera...")
    try:
        camera = CameraSource()
    except ConnectionError as e:
        print(f"\n{e}")
        print("Make sure your webcam is connected or DroidCam is running.")
        sys.exit(1)

    print("[2/4] Loading face detection model...")
    detector = FaceDetector()

    print("[3/4] Initializing analyzers...")
    analyzer = AttentionAnalyzer()
    scorer = EngagementScorer()
    note_detector = NoteTakingDetector()
    collective_detector = CollectiveDetector()
    break_detector = BreakDetector()
    position_tracker = PositionTracker()

    print("[4/4] Initializing overlay...")
    overlay = OverlayRenderer()

    # Warm up camera
    print("\nWarming up camera...")
    time.sleep(1)
    for _ in range(10):
        camera.get_frame()

    print("\n--- SESSION STARTED ---")
    print("Press 'q' to quit.\n")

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

            # Classify each face and build data for overlay
            faces_data = []
            states_list = []

            for i, landmarks in enumerate(faces):
                ear = calculate_ear(landmarks)
                yaw, pitch, roll = calculate_head_pose(landmarks, frame.shape)
                mar = calculate_mar(landmarks)

                # Classify state
                result = analyzer.classify(ear, yaw, pitch, face_id=i, mar=mar)
                state = result["state"]

                # Refine "looking_down" with note-taking pattern
                is_down = pitch < CONFIG["PITCH_DOWN_THRESHOLD"]
                note_result = note_detector.update(i, is_down)
                if state == "looking_down" and note_result:
                    state = note_result
                elif state != "looking_down":
                    note_detector.update(i, is_down)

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

            # Calculate engagement (with collective/break overrides)
            if break_detector.is_on_break:
                engagement = current_engagement
            elif collective_state == "class_reaction":
                engagement = scorer.calculate(["attentive"] * len(states_list))
            elif collective_state == "external_interruption":
                engagement = scorer._get_smoothed()
            else:
                engagement = scorer.calculate(states_list)

            # Position tracking
            positions = position_tracker.assign_positions(faces_data, w)

            # Display
            if break_detector.is_on_break:
                cv2.rectangle(frame, (0, 0), (w, h), (80, 80, 80), -1)
                cv2.putText(frame, "BREAK MODE", (w // 2 - 120, h // 2 - 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 200, 255), 3)
                cv2.putText(frame, f"Duration: {break_detector.break_duration:.0f}s",
                            (w // 2 - 80, h // 2 + 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
                cv2.putText(frame, "Scoring paused. Waiting for faces...",
                            (w // 2 - 160, h // 2 + 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
            else:
                overlay.draw(frame, faces_data, engagement, collective_state)

            cv2.imshow("Engade", frame)

            # Handle quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nInterrupted by user.")

    # Clean exit
    print("\n--- SESSION ENDED ---")
    print(f"Total break time: {break_detector.total_break_time:.0f}s")
    camera.release()
    detector.release()
    cv2.destroyAllWindows()
    print("All resources released. Goodbye.")


if __name__ == "__main__":
    main()
