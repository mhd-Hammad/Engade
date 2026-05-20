"""Teacher minimal display — small window showing just engagement score and status."""

import time

import cv2
import numpy as np

from config import CONFIG


class TeacherDisplay:
    """Minimal display window for teacher — shows engagement score and status only."""

    # Status levels
    LEVELS = [
        {"name": "EXCELLENT", "min": 80, "color": (0, 200, 0)},      # Green
        {"name": "GOOD", "min": 60, "color": (0, 200, 200)},         # Yellow
        {"name": "DECLINING", "min": 40, "color": (0, 140, 255)},    # Orange
        {"name": "LOW", "min": 20, "color": (0, 0, 220)},            # Red
        {"name": "CRITICAL", "min": 0, "color": (0, 0, 150)},        # Dark red
    ]

    WINDOW_NAME = "Engade - Teacher"
    WIDTH = 300
    HEIGHT = 270

    def __init__(self):
        """Initialize teacher display."""
        self._last_update = 0
        self._current_score = 0.0
        self._current_warning = ""
        self._face_count = 0
        self._states_list = []
        self._event_counts = {}
        self._frame = np.zeros((self.HEIGHT, self.WIDTH, 3), dtype=np.uint8)

        # Create window
        cv2.namedWindow(self.WINDOW_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.WINDOW_NAME, self.WIDTH, self.HEIGHT)

    def update(self, engagement_score, face_count=0, states_list=None, warning="", event_counts=None):
        """
        Update the teacher display.

        Only redraws every 3 seconds to avoid distraction.

        Args:
            engagement_score: Float (0-100).
            face_count: Number of faces detected.
            states_list: List of state strings (for breakdown).
            warning: Optional warning text to show.
            event_counts: Dict of event type → count (e.g. {"question": 2, "activity": 1})
        """
        now = time.time()

        # Only update every 3 seconds
        if now - self._last_update < CONFIG["TEACHER_DISPLAY_UPDATE"]:
            cv2.imshow(self.WINDOW_NAME, self._frame)
            return

        self._last_update = now
        self._current_score = engagement_score
        self._current_warning = warning
        self._face_count = face_count
        self._states_list = states_list or []
        self._event_counts = event_counts or {}

        self._draw()
        cv2.imshow(self.WINDOW_NAME, self._frame)

    def _draw(self):
        """Redraw the display frame."""
        score = self._current_score
        level = self._get_level(score)

        # Background — dark
        self._frame[:] = (30, 30, 30)

        # Large engagement number
        score_text = f"{score:.0f}%"
        cv2.putText(self._frame, score_text, (60, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.2, level["color"], 4)

        # Color dot
        cv2.circle(self._frame, (30, 65), 15, level["color"], -1)

        # Status word
        cv2.putText(self._frame, level["name"], (80, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, level["color"], 2)

        # Face count
        cv2.putText(self._frame, f"Faces: {self._face_count}", (10, 140),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

        # State breakdown (compact)
        if self._states_list:
            engaged = sum(1 for s in self._states_list if s in ("attentive", "highly_engaged"))
            distracted = sum(1 for s in self._states_list if s in ("distracted", "briefly_distracted"))
            other = len(self._states_list) - engaged - distracted

            breakdown = f"Engaged:{engaged} Distracted:{distracted} Other:{other}"
            cv2.putText(self._frame, breakdown, (10, 160),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)

        # Warning text (if any) — shows active mode or engagement warning
        if self._current_warning:
            cv2.putText(self._frame, self._current_warning, (10, 185),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 150, 255), 1)

        # Event counts (bottom)
        if self._event_counts:
            counts_parts = []
            if self._event_counts.get("question", 0) > 0:
                counts_parts.append(f"Q:{self._event_counts['question']}")
            if self._event_counts.get("activity", 0) > 0:
                counts_parts.append(f"Act:{self._event_counts['activity']}")
            if self._event_counts.get("discussion", 0) > 0:
                counts_parts.append(f"Disc:{self._event_counts['discussion']}")

            if counts_parts:
                counts_text = " | ".join(counts_parts)
                cv2.putText(self._frame, counts_text, (10, 210),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.38, (150, 200, 150), 1)

        # Key hints (always visible at very bottom)
        cv2.putText(self._frame, "1:Q 2:Break 3:Disc 4:Act 5:Resume",
                    (10, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (100, 100, 100), 1)

    def _get_level(self, score):
        """Get status level for a given score."""
        for level in self.LEVELS:
            if score >= level["min"]:
                return level
        return self.LEVELS[-1]

    def close(self):
        """Close the teacher display window."""
        cv2.destroyWindow(self.WINDOW_NAME)
