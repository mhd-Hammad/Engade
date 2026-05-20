"""Fatigue predictor — tracks blink rate per face to detect tiredness early."""

import time
from collections import deque

from config import CONFIG


class FatiguePredictor:
    """Tracks blink rate and predicts fatigue before engagement drops."""

    def __init__(self):
        """Initialize per-face blink tracking."""
        # face_id → tracking data
        self._faces = {}

    def update(self, face_id, ear):
        """
        Update blink tracking for a face.

        Call every frame with the current EAR value.

        Args:
            face_id: Unique face identifier.
            ear: Current Eye Aspect Ratio value.

        Returns:
            Dict with:
                "blink_rate": float (blinks per minute)
                "warning": str or None
        """
        now = time.time()

        # Get or create tracking for this face
        if face_id not in self._faces:
            self._faces[face_id] = {
                "is_closed": False,
                "blink_timestamps": deque(maxlen=100),  # Last 100 blinks
                "close_start": None,
            }

        face = self._faces[face_id]

        # Detect blink: EAR drops below threshold then comes back up
        is_closed_now = ear < CONFIG["EAR_THRESHOLD"]

        if is_closed_now and not face["is_closed"]:
            # Eyes just closed
            face["is_closed"] = True
            face["close_start"] = now

        elif not is_closed_now and face["is_closed"]:
            # Eyes just opened — was it a blink?
            face["is_closed"] = False

            if face["close_start"]:
                close_duration = now - face["close_start"]

                # A blink is 0.1-0.5 seconds. Longer = drowsy (handled elsewhere)
                if CONFIG["BLINK_DURATION_MAX"] >= close_duration >= 0.1:
                    face["blink_timestamps"].append(now)

            face["close_start"] = None

        # Calculate blink rate (blinks in last 60 seconds)
        cutoff = now - 60.0
        recent_blinks = [t for t in face["blink_timestamps"] if t > cutoff]
        blink_rate = len(recent_blinks)  # blinks per minute

        # Generate warning
        warning = None
        if blink_rate >= CONFIG["CRITICAL_BLINK_RATE"]:
            warning = "Engagement drop likely in 5 min"
        elif blink_rate >= CONFIG["FATIGUE_BLINK_RATE"]:
            warning = "Fatigue building"

        return {
            "blink_rate": blink_rate,
            "warning": warning,
        }

    def get_average_blink_rate(self):
        """Get average blink rate across all tracked faces."""
        if not self._faces:
            return 0.0

        now = time.time()
        cutoff = now - 60.0
        rates = []

        for face in self._faces.values():
            recent = [t for t in face["blink_timestamps"] if t > cutoff]
            rates.append(len(recent))

        return sum(rates) / len(rates) if rates else 0.0

    def get_warning(self):
        """Get the most severe warning across all faces."""
        avg_rate = self.get_average_blink_rate()

        if avg_rate >= CONFIG["CRITICAL_BLINK_RATE"]:
            return "Engagement drop likely in 5 min"
        elif avg_rate >= CONFIG["FATIGUE_BLINK_RATE"]:
            return "Fatigue building"
        return None

    def reset_face(self, face_id):
        """Remove tracking for a face that disappeared."""
        if face_id in self._faces:
            del self._faces[face_id]
