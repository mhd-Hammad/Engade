"""Teacher minimal display — redesigned with dark purple theme, visual hierarchy."""

import time

import cv2
import numpy as np

from config import CONFIG


class TeacherDisplay:
    """Minimal display window for teacher — large score, progress bar, compact layout."""

    # Status levels (BGR colors for OpenCV)
    LEVELS = [
        {"name": "EXCELLENT", "min": 80, "color": (129, 185, 16)},   # Teal/green
        {"name": "GOOD", "min": 60, "color": (0, 200, 100)},         # Green
        {"name": "DECLINING", "min": 40, "color": (11, 158, 245)},   # Amber
        {"name": "LOW", "min": 20, "color": (68, 68, 239)},          # Red
        {"name": "CRITICAL", "min": 0, "color": (86, 60, 139)},      # Purple
    ]

    # Dark purple background
    BG_COLOR = (53, 16, 26)  # #1A1035 in BGR

    WINDOW_NAME = "Engade - Teacher"
    WIDTH = 340
    HEIGHT = 200

    def __init__(self):
        """Initialize teacher display."""
        self._last_update = 0
        self._current_score = 0.0
        self._current_warning = ""
        self._face_count = 0
        self._states_list = []
        self._event_counts = {}
        self._session_start = time.time()
        self._frame = np.zeros((self.HEIGHT, self.WIDTH, 3), dtype=np.uint8)

        cv2.namedWindow(self.WINDOW_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.WINDOW_NAME, self.WIDTH, self.HEIGHT)

    def update(self, engagement_score, face_count=0, states_list=None, warning="", event_counts=None):
        """Update the teacher display. Redraws every 3 seconds."""
        now = time.time()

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
        """Redraw the display frame with redesigned layout."""
        score = self._current_score
        level = self._get_level(score)

        # Dark purple background
        self._frame[:] = self.BG_COLOR

        # --- ROW 1: Score + Status ---
        # Color dot
        cv2.circle(self._frame, (25, 45), 8, level["color"], -1)

        # Large score number
        score_text = f"{score:.0f}%"
        if self._face_count == 0:
            score_text = "--"
        cv2.putText(self._frame, score_text, (42, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 3)

        # Status word (smaller, next to score)
        status_text = level["name"] if self._face_count > 0 else "Waiting..."
        # Position status word after the score
        score_width = cv2.getTextSize(score_text, cv2.FONT_HERSHEY_SIMPLEX, 1.8, 3)[0][0]
        cv2.putText(self._frame, status_text, (50 + score_width, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, level["color"], 2)

        # --- ROW 2: Progress bar ---
        bar_y = 75
        bar_x_start = 15
        bar_x_end = self.WIDTH - 15
        bar_width = bar_x_end - bar_x_start
        fill_width = int((score / 100.0) * bar_width) if self._face_count > 0 else 0

        # Bar background
        cv2.rectangle(self._frame, (bar_x_start, bar_y), (bar_x_end, bar_y + 6),
                      (60, 40, 50), -1)
        # Bar fill
        if fill_width > 0:
            cv2.rectangle(self._frame, (bar_x_start, bar_y), (bar_x_start + fill_width, bar_y + 6),
                          level["color"], -1)

        # --- ROW 3: Stats line ---
        stats_y = 100
        elapsed = time.time() - self._session_start
        mins = int(elapsed // 60)
        secs = int(elapsed % 60)

        cv2.putText(self._frame, f"{self._face_count} faces", (15, stats_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 200), 1)
        cv2.putText(self._frame, f"Session {mins:02d}:{secs:02d}", (120, stats_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 200), 1)
        cv2.putText(self._frame, f"{self._fps:.0f} fps", (270, stats_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 200), 1)

        # --- ROW 4: Warning / Mode (pill badge style) ---
        if self._current_warning:
            badge_y = 115
            # Draw pill background
            text_size = cv2.getTextSize(self._current_warning, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)[0]
            pill_w = text_size[0] + 16
            cv2.rectangle(self._frame, (15, badge_y), (15 + pill_w, badge_y + 20),
                          (80, 50, 60), -1)
            cv2.putText(self._frame, self._current_warning, (23, badge_y + 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, (100, 200, 255), 1)

        # --- ROW 5: Event counts ---
        event_y = 150
        shortcuts = [
            ("1 Question", self._event_counts.get("question", 0)),
            ("2 Break", self._event_counts.get("break", 0)),
            ("3 Discuss", self._event_counts.get("discussion", 0)),
            ("4 Activity", self._event_counts.get("activity", 0)),
            ("5 Resume", 0),
        ]

        x_pos = 10
        for label, count in shortcuts:
            display = f"{label}" if count == 0 else f"{label}({count})"
            # Draw as small pill
            text_size = cv2.getTextSize(display, cv2.FONT_HERSHEY_SIMPLEX, 0.3, 1)[0]
            pill_w = text_size[0] + 10
            cv2.rectangle(self._frame, (x_pos, event_y), (x_pos + pill_w, event_y + 16),
                          (70, 45, 55), -1)
            cv2.putText(self._frame, display, (x_pos + 5, event_y + 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.3, (200, 200, 220), 1)
            x_pos += pill_w + 4

    @property
    def _fps(self):
        """Calculate approximate FPS from update interval."""
        return 1.0 / CONFIG["TEACHER_DISPLAY_UPDATE"] if CONFIG["TEACHER_DISPLAY_UPDATE"] > 0 else 0

    def _get_level(self, score):
        """Get status level for a given score."""
        for level in self.LEVELS:
            if score >= level["min"]:
                return level
        return self.LEVELS[-1]

    def close(self):
        """Close the teacher display window."""
        cv2.destroyWindow(self.WINDOW_NAME)
