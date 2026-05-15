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
from visualization.overlay import OverlayRenderer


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

    print("[3/4] Initializing attention analyzer...")
    analyzer = AttentionAnalyzer()
    scorer = EngagementScorer()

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

                faces_data.append({
                    "landmarks": landmarks,
                    "ear": ear,
                    "yaw": yaw,
                    "pitch": pitch,
                    "roll": roll,
                    "state": result["state"],
                    "duration": result["duration"],
                })
                states_list.append(result["state"])

            # Calculate engagement score
            engagement = scorer.calculate(states_list)

            # Draw overlay
            overlay.draw(frame, faces_data, engagement)

            # Display
            cv2.imshow("Engade", frame)

            # Handle quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nInterrupted by user.")

    # Clean exit
    print("\n--- SESSION ENDED ---")
    camera.release()
    detector.release()
    cv2.destroyAllWindows()
    print("All resources released. Goodbye.")


if __name__ == "__main__":
    main()
