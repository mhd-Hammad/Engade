"""Overlay module — redesigned with thin colored borders, compact bottom bar, mode badges."""

import time

import cv2


# State → color mapping (BGR format for OpenCV)
STATE_COLORS = {
    "attentive": (129, 185, 16),         # Teal green
    "highly_engaged": (105, 150, 5),     # Darker green
    "briefly_distracted": (11, 158, 245), # Amber/orange
    "distracted": (68, 68, 239),          # Red
    "looking_down": (11, 158, 245),       # Yellow
    "looking_down_notes": (0, 180, 200),  # Dark yellow (notes — acceptable)
    "looking_down_extended": (50, 80, 220), # Dark orange (bad)
    "drowsy": (230, 92, 139),             # Purple
    "yawning": (180, 130, 70),            # Teal
}

# Short display labels
STATE_LABELS = {
    "attentive": "ATTENTIVE",
    "highly_engaged": "ENGAGED",
    "briefly_distracted": "DISTRACTED",
    "distracted": "DISTRACTED",
    "looking_down": "LOOKING DOWN",
    "looking_down_notes": "NOTES",
    "looking_down_extended": "EXTENDED DOWN",
    "drowsy": "DROWSY",
    "yawning": "YAWNING",
}


class OverlayRenderer:
    """Draws thin colored face borders, state labels, engagement bar, and mode badges."""

    def __init__(self):
        """Initialize FPS tracking."""
        self._prev_time = time.time()
        self._fps = 0.0

    def draw(self, frame, faces_data, engagement_score=0.0, collective_state=None, active_mode=None):
        """
        Draw full overlay on frame.

        Args:
            frame: BGR image (numpy array) to draw on.
            faces_data: List of dicts, one per face.
            engagement_score: Float (0-100), overall class engagement.
            collective_state: String or None.
            active_mode: String or None — current mode badge text.

        Returns:
            Frame with overlay drawn.
        """
        h, w = frame.shape[:2]

        # Draw mode badge at top center (pill style)
        if active_mode:
            self._draw_mode_badge(frame, active_mode, w)
        elif collective_state:
            badge_text = "CLASS REACTION" if collective_state == "class_reaction" else "INTERRUPTION"
            self._draw_mode_badge(frame, badge_text, w)

        # Draw each face (thin border + small label)
        for face in faces_data:
            self._draw_face(frame, face, h, w, collective_state)

        # Draw compact bottom bar
        self._draw_bottom_bar(frame, engagement_score, len(faces_data), h, w)

        return frame

    def _draw_face(self, frame, face_data, frame_h, frame_w, collective_state=None):
        """Draw thin colored border and compact state label for a single face."""
        landmarks = face_data["landmarks"]
        state = face_data.get("state", "attentive")
        duration = face_data.get("duration", 0.0)

        # Blue during collective events
        if collective_state:
            color = (230, 150, 50)  # Light blue
        else:
            color = STATE_COLORS.get(state, (255, 255, 255))

        # Calculate bounding box from landmarks
        x_coords = [lm.x * frame_w for lm in landmarks]
        y_coords = [lm.y * frame_h for lm in landmarks]

        x_min = max(0, int(min(x_coords)) - 8)
        y_min = max(0, int(min(y_coords)) - 8)
        x_max = min(frame_w, int(max(x_coords)) + 8)
        y_max = min(frame_h, int(max(y_coords)) + 8)

        # Thin colored border (not thick box)
        cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, 2)

        # State label below face (compact)
        label = STATE_LABELS.get(state, state.upper())
        if duration >= 2.0:
            label += f" {duration:.0f}s"

        # Small label background
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)[0]
        label_x = x_min
        label_y = y_max + 4

        # Semi-transparent label background
        cv2.rectangle(frame, (label_x, label_y), (label_x + label_size[0] + 6, label_y + 16),
                      (30, 20, 30), -1)
        cv2.putText(frame, label, (label_x + 3, label_y + 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

    def _draw_mode_badge(self, frame, mode_text, frame_w):
        """Draw a pill badge at top center for active mode."""
        text_size = cv2.getTextSize(mode_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
        pill_w = text_size[0] + 20
        pill_h = 26
        pill_x = (frame_w - pill_w) // 2
        pill_y = 8

        # Dark pill background
        cv2.rectangle(frame, (pill_x, pill_y), (pill_x + pill_w, pill_y + pill_h),
                      (50, 30, 40), -1)
        # Border
        cv2.rectangle(frame, (pill_x, pill_y), (pill_x + pill_w, pill_y + pill_h),
                      (150, 100, 200), 1)
        # Text
        cv2.putText(frame, mode_text, (pill_x + 10, pill_y + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    def _draw_bottom_bar(self, frame, score, face_count, frame_h, frame_w):
        """Draw compact engagement bar at bottom."""
        # Calculate FPS
        current_time = time.time()
        elapsed = current_time - self._prev_time
        if elapsed > 0:
            self._fps = 1.0 / elapsed
        self._prev_time = current_time

        # Bar area
        bar_h = 32
        bar_y = frame_h - bar_h

        # Semi-transparent dark background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, bar_y), (frame_w, frame_h), (30, 20, 30), -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)

        # "ENG" label + score
        cv2.putText(frame, "ENG", (8, bar_y + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 200), 1)
        cv2.putText(frame, f"{score:.0f}%", (42, bar_y + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

        # Progress bar
        bar_start_x = 110
        bar_end_x = frame_w - 130
        bar_width = bar_end_x - bar_start_x
        fill_width = int((score / 100.0) * bar_width)

        # Bar color
        if score >= 70:
            bar_color = (129, 185, 16)   # Green
        elif score >= 40:
            bar_color = (11, 158, 245)   # Amber
        else:
            bar_color = (68, 68, 239)    # Red

        # Background track
        cv2.rectangle(frame, (bar_start_x, bar_y + 13), (bar_end_x, bar_y + 19),
                      (60, 40, 50), -1)
        # Fill
        if fill_width > 0:
            cv2.rectangle(frame, (bar_start_x, bar_y + 13),
                          (bar_start_x + fill_width, bar_y + 19), bar_color, -1)

        # Right side stats
        stats_text = f"{face_count} faces  {self._fps:.0f} fps"
        cv2.putText(frame, stats_text, (bar_end_x + 8, bar_y + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (180, 180, 200), 1)
