"""Break detection — pauses scoring when no faces detected for extended period."""

import time

from config import CONFIG


class BreakDetector:
    """Detects break periods when all students leave the frame."""

    def __init__(self):
        """Initialize break tracking."""
        self._no_face_start = None
        self._is_on_break = False
        self._break_start = None
        self._pre_break_engagement = 0.0
        self._total_break_time = 0.0

    @property
    def is_on_break(self):
        """Check if currently in break mode."""
        return self._is_on_break

    @property
    def break_duration(self):
        """Get current break duration in seconds."""
        if not self._is_on_break or self._break_start is None:
            return 0.0
        return time.time() - self._break_start

    @property
    def pre_break_engagement(self):
        """Get engagement score from before the break started."""
        return self._pre_break_engagement

    @property
    def total_break_time(self):
        """Get total break time accumulated during session."""
        if self._is_on_break and self._break_start:
            return self._total_break_time + (time.time() - self._break_start)
        return self._total_break_time

    def update(self, face_count, current_engagement):
        """
        Update break detection state.

        Args:
            face_count: Number of faces currently detected.
            current_engagement: Current engagement score (to store pre-break).

        Returns:
            String or None:
                "break_started" — just entered break mode
                "on_break" — currently on break
                "break_ended" — just returned from break
                None — normal operation (faces present)
        """
        now = time.time()

        if face_count == 0:
            # No faces detected
            if self._no_face_start is None:
                self._no_face_start = now

            no_face_duration = now - self._no_face_start

            if not self._is_on_break and no_face_duration >= CONFIG["BREAK_TIMEOUT"]:
                # Enter break mode
                self._is_on_break = True
                self._break_start = now
                self._pre_break_engagement = current_engagement
                return "break_started"

            if self._is_on_break:
                return "on_break"

        else:
            # Faces detected
            self._no_face_start = None

            if self._is_on_break:
                # Returning from break
                self._total_break_time += (now - self._break_start)
                self._is_on_break = False
                self._break_start = None
                return "break_ended"

        return None
