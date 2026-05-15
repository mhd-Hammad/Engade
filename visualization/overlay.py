"""Overlay module — draws colored boxes, state labels, engagement bar on frames."""

import time

import cv2


# State → color mapping (BGR format for OpenCV)
STATE_COLORS = {
    "attentive": (0, 255, 0),           # Green
    "highly_engaged": (0, 200, 0),      # Dark green
    "briefly_distracted": (0, 165, 255), # Orange
    "distracted": (0, 0, 255),          # Red
    "looking_down": (0, 255, 255),      # Yellow
    "looking_down_notes": (0, 200, 200), # Dark yellow (notes — good)
    "looking_down_extended": (0, 100, 255), # Dark orange (extended — bad)
    "drowsy": (128, 0, 128),            # Purple
    "yawning": (128, 128, 0),           # Teal
}


class OverlayRenderer:
    """Draws colored face boxes, state labels, engagement bar, and FPS on frames."""

    def __init__(self):
        """Initialize FPS tracking."""
        self._prev_time = time.time()
        self._fps = 0.0

    def draw(self, frame, faces_data, engagement_score=0.0, collective_state=None):
        """
        Draw full overlay on frame.

        Args:
            frame: BGR image (numpy array) to draw on.
            faces_data: List of dicts, one per face.
            engagement_score: Float (0-100), overall class engagement.
            collective_state: String or None — "class_reaction" or "external_interruption"

        Returns:
            Frame with overlay drawn.
        """
        h, w = frame.shape[:2]

        # Draw collective event banner if active
        if collective_state:
            self._draw_collective_banner(frame, collective_state, h, w)

        # Draw each face
        for face in faces_data:
            self._draw_face(frame, face, h, w, collective_state)

        # Draw engagement bar at bottom
        self._draw_engagement_bar(frame, engagement_score, len(faces_data), h, w)

        return frame

    def _draw_face(self, frame, face_data, frame_h, frame_w, collective_state=None):
        """Draw colored bounding box and state label for a single face."""
        landmarks = face_data["landmarks"]
        state = face_data.get("state", "attentive")
        duration = face_data.get("duration", 0.0)

        # Use blue boxes during collective events
        if collective_state:
            color = (255, 150, 0)  # Blue
        else:
            color = STATE_COLORS.get(state, (255, 255, 255))

        # Calculate bounding box from landmarks
        x_coords = [lm.x * frame_w for lm in landmarks]
        y_coords = [lm.y * frame_h for lm in landmarks]

        x_min = max(0, int(min(x_coords)) - 10)
        y_min = max(0, int(min(y_coords)) - 10)
        x_max = min(frame_w, int(max(x_coords)) + 10)
        y_max = min(frame_h, int(max(y_coords)) + 10)

        # Draw colored rectangle
        cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, 2)

        # State label with duration
        label = state.upper().replace("_", " ")
        if duration >= 1.0:
            label += f" ({duration:.0f} sec)"

        cv2.putText(frame, label, (x_min, y_max + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)

    def _draw_collective_banner(self, frame, collective_state, frame_h, frame_w):
        """Draw a banner at top for collective events."""
        if collective_state == "class_reaction":
            text = "CLASS REACTION DETECTED"
            color = (255, 150, 0)  # Blue
        elif collective_state == "external_interruption":
            text = "EXTERNAL INTERRUPTION - SCORING PAUSED"
            color = (0, 100, 255)  # Dark orange
        else:
            return

        # Banner background
        cv2.rectangle(frame, (0, 0), (frame_w, 35), color, -1)
        cv2.putText(frame, text, (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    def _draw_engagement_bar(self, frame, score, face_count, frame_h, frame_w):
        """Draw engagement percentage bar and stats at bottom."""
        # Calculate FPS
        current_time = time.time()
        elapsed = current_time - self._prev_time
        if elapsed > 0:
            self._fps = 1.0 / elapsed
        self._prev_time = current_time

        # Background bar
        bar_y = frame_h - 45
        cv2.rectangle(frame, (0, bar_y), (frame_w, frame_h), (30, 30, 30), -1)

        # Engagement fill bar
        bar_start_x = 160
        bar_end_x = frame_w - 150
        bar_width = bar_end_x - bar_start_x
        fill_width = int((score / 100.0) * bar_width)

        # Bar color based on score
        if score >= 70:
            bar_color = (0, 200, 0)     # Green
        elif score >= 40:
            bar_color = (0, 165, 255)   # Orange
        else:
            bar_color = (0, 0, 200)     # Red

        # Draw bar background
        cv2.rectangle(frame, (bar_start_x, bar_y + 12),
                      (bar_end_x, bar_y + 32), (60, 60, 60), -1)
        # Draw bar fill
        cv2.rectangle(frame, (bar_start_x, bar_y + 12),
                      (bar_start_x + fill_width, bar_y + 32), bar_color, -1)

        # Dot indicators (●○)
        dots_filled = int(score / 10)
        dots_str = "●" * dots_filled + "○" * (10 - dots_filled)

        # Text: "ENGAGEMENT: 72%"
        cv2.putText(frame, f"ENGAGEMENT: {score:.0f}%", (10, bar_y + 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Right side: "Faces: X | FPS: XX"
        stats_text = f"Faces: {face_count} | FPS: {self._fps:.0f}"
        cv2.putText(frame, stats_text, (bar_end_x + 10, bar_y + 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
