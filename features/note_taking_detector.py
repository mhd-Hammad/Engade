"""Note-taking pattern detector — distinguishes notes from phone/disengagement."""

import time

from config import CONFIG


class NoteTakingDetector:
    """Detects note-taking by tracking head up-down alternation patterns per face."""

    # Result constants
    NOTES = "looking_down_notes"
    EXTENDED = "looking_down_extended"
    UNDETERMINED = "looking_down"

    def __init__(self):
        """Initialize per-face tracking storage."""
        # face_id → tracking data
        self._faces = {}

    def update(self, face_id, is_looking_down):
        """
        Update tracking for a face and return note-taking classification.

        Call this every frame for each face that is currently looking down
        OR has recently been looking down.

        Args:
            face_id: Unique identifier for this face.
            is_looking_down: Boolean — is pitch below threshold right now?

        Returns:
            String — one of:
                "looking_down_notes": alternation detected (weight 0.7)
                "looking_down_extended": down too long, no alternation (weight 0.2)
                "looking_down": undetermined yet (within grace period)
                None: face is not looking down (no classification needed)
        """
        now = time.time()

        # Get or create tracking for this face
        if face_id not in self._faces:
            self._faces[face_id] = {
                "is_down": False,
                "transitions": [],       # List of timestamps when state changed
                "down_start": None,      # When current down period started
                "last_update": now,
                "state_start": now,      # When current up/down state started
            }

        face = self._faces[face_id]

        # Detect transition (only count if held for at least 1 second)
        was_down = face["is_down"]

        if is_looking_down and not was_down:
            # Transition: UP → DOWN (only count if was UP for at least 1 sec)
            if now - face.get("state_start", 0) >= 1.0:
                face["is_down"] = True
                face["down_start"] = now
                face["state_start"] = now
                face["transitions"].append(now)
            # else: ignore — too quick, probably just wobble

        elif not is_looking_down and was_down:
            # Transition: DOWN → UP (only count if was DOWN for at least 1 sec)
            if now - face.get("state_start", 0) >= 1.0:
                face["is_down"] = False
                face["state_start"] = now
                face["transitions"].append(now)
            # else: ignore — too quick

        face["last_update"] = now

        # Clean old transitions (only keep last 60 seconds)
        cutoff = now - 60.0
        face["transitions"] = [t for t in face["transitions"] if t > cutoff]

        # If not currently looking down, no classification needed
        if not is_looking_down:
            return None

        # Currently looking down — classify the pattern
        return self._classify_pattern(face, now)

    def _classify_pattern(self, face, now):
        """Classify the looking-down pattern based on alternation count and duration."""
        down_duration = now - face["down_start"] if face["down_start"] else 0

        # Priority 1: If continuously down for >30 sec, it's extended
        if down_duration > CONFIG["EXTENDED_DOWN_TIME"]:
            return self.EXTENDED

        # Priority 2: Count only RECENT transitions (last 30 seconds, not 60)
        # This prevents old note-taking from permanently labeling future down-looks as notes
        recent_cutoff = now - 30.0
        recent_transitions = [t for t in face["transitions"] if t > recent_cutoff]

        if len(recent_transitions) >= 3 and down_duration < CONFIG["EXTENDED_DOWN_TIME"]:
            return self.NOTES

        # Still within grace period — undetermined (shows as "looking_down")
        return self.UNDETERMINED

    def reset_face(self, face_id):
        """Remove tracking for a face that disappeared."""
        if face_id in self._faces:
            del self._faces[face_id]

    def get_alternation_count(self, face_id):
        """Get current alternation count for a face (useful for display)."""
        if face_id not in self._faces:
            return 0
        return len(self._faces[face_id]["transitions"])
