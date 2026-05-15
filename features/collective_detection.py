"""Collective reaction detection — laughter, interruptions, group events."""

import time

from config import CONFIG


class CollectiveDetector:
    """Detects collective classroom events that override individual scoring."""

    # Collective state constants
    CLASS_REACTION = "class_reaction"
    EXTERNAL_INTERRUPTION = "external_interruption"

    def __init__(self):
        """Initialize collective state tracking."""
        self._current_state = None
        self._state_start = None
        self._cooldown_end = 0  # Prevent rapid re-triggering

    @property
    def is_active(self):
        """Check if a collective state is currently active."""
        return self._current_state is not None

    @property
    def current_state(self):
        """Get current collective state or None."""
        return self._current_state

    def check(self, faces_data):
        """
        Check if a collective event is happening.

        Args:
            faces_data: List of dicts per face with keys:
                "mar": float (mouth aspect ratio)
                "yaw": float (head yaw angle)

        Returns:
            String — collective state name, or None if no collective event.
            One of: "class_reaction", "external_interruption", None
        """
        now = time.time()

        # Don't re-trigger during cooldown (3 seconds after last event ends)
        if now < self._cooldown_end:
            self._current_state = None
            return None

        # Need at least 2 faces for collective detection
        if len(faces_data) < 2:
            self._end_state(now)
            return None

        total_faces = len(faces_data)
        threshold = CONFIG["COLLECTIVE_THRESHOLD"]

        # Check for class reaction (70%+ mouths open — laughter)
        mouths_open = sum(
            1 for face in faces_data
            if face.get("mar", 0) > CONFIG["MAR_THRESHOLD"]
        )
        if mouths_open / total_faces >= threshold:
            self._set_state(self.CLASS_REACTION, now)
            return self.CLASS_REACTION

        # Check for external interruption (70%+ heads turned same direction)
        looking_left = sum(
            1 for face in faces_data
            if face.get("yaw", 0) < -CONFIG["YAW_THRESHOLD"]
        )
        looking_right = sum(
            1 for face in faces_data
            if face.get("yaw", 0) > CONFIG["YAW_THRESHOLD"]
        )

        if looking_left / total_faces >= threshold:
            self._set_state(self.EXTERNAL_INTERRUPTION, now)
            return self.EXTERNAL_INTERRUPTION

        if looking_right / total_faces >= threshold:
            self._set_state(self.EXTERNAL_INTERRUPTION, now)
            return self.EXTERNAL_INTERRUPTION

        # No collective event — end any active state
        self._end_state(now)
        return None

    def _set_state(self, state, now):
        """Set or maintain a collective state."""
        if self._current_state != state:
            self._current_state = state
            self._state_start = now

    def _end_state(self, now):
        """End current collective state and start cooldown."""
        if self._current_state is not None:
            self._cooldown_end = now + 3.0  # 3 second cooldown
            self._current_state = None
            self._state_start = None

    def get_duration(self):
        """Get how long current collective state has been active."""
        if self._current_state is None or self._state_start is None:
            return 0.0
        return time.time() - self._state_start
