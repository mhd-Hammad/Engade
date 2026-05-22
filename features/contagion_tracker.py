"""Contagion tracker — detects when distraction spreads between adjacent students."""

import time


class ContagionTracker:
    """Tracks how disengagement spreads between students sitting near each other."""

    def __init__(self, watch_window=30):
        """
        Initialize contagion tracking.

        Args:
            watch_window: Seconds to watch for spread after someone becomes distracted.
        """
        self._watch_window = watch_window
        self._distraction_starts = {}  # face_id → timestamp when they became distracted
        self._contagion_events = []  # List of detected contagion events
        self._previous_states = {}  # face_id → previous state

    def update(self, faces_data, positions):
        """
        Check for contagion spread between adjacent faces.

        Args:
            faces_data: List of face dicts with "state" key.
            positions: List of position strings from PositionTracker.

        Returns:
            Contagion event dict if detected this frame, else None.
        """
        now = time.time()

        if len(faces_data) < 2 or len(positions) < 2:
            return None

        # Track when each face becomes distracted
        for i, face in enumerate(faces_data):
            state = face.get("state", "attentive")
            prev_state = self._previous_states.get(i, "attentive")

            # Detect transition TO distracted
            is_distracted = state in ("distracted", "briefly_distracted")
            was_distracted = prev_state in ("distracted", "briefly_distracted")

            if is_distracted and not was_distracted:
                # Just became distracted — start watch window
                self._distraction_starts[i] = now

            self._previous_states[i] = state

        # Check for contagion: did an adjacent face become distracted
        # within the watch window of another face's distraction?
        event = None

        for i, face in enumerate(faces_data):
            state = face.get("state", "attentive")
            is_distracted = state in ("distracted", "briefly_distracted")
            prev_state = self._previous_states.get(i, "attentive")

            # Only check faces that JUST became distracted this frame
            # (transition already recorded above, check timing)
            if not is_distracted:
                continue

            # Check if any adjacent face was distracted recently (within watch window)
            for j, other_face in enumerate(faces_data):
                if i == j:
                    continue

                # Check if j started distraction before i (j is the "source")
                if j not in self._distraction_starts:
                    continue

                j_start = self._distraction_starts[j]
                i_start = self._distraction_starts.get(i, now)

                # j must have started BEFORE i, and within watch window
                if j_start < i_start and (i_start - j_start) <= self._watch_window:
                    # Check if they're adjacent (positions)
                    if i < len(positions) and j < len(positions):
                        if self._are_adjacent(positions[i], positions[j]):
                            delay = i_start - j_start
                            event = {
                                "source_face": j,
                                "target_face": i,
                                "source_position": positions[j],
                                "target_position": positions[i],
                                "delay_seconds": round(delay, 1),
                                "timestamp": now,
                            }
                            self._contagion_events.append(event)

                            # Remove from watch to avoid duplicate detection
                            if j in self._distraction_starts:
                                del self._distraction_starts[j]

                            print(f"  [CONTAGION] {positions[j]} → {positions[i]} "
                                  f"(delay: {delay:.1f}s)")
                            break

        # Clean old entries from watch window
        expired = [fid for fid, t in self._distraction_starts.items()
                   if now - t > self._watch_window]
        for fid in expired:
            del self._distraction_starts[fid]

        return event

    @staticmethod
    def _are_adjacent(pos_a, pos_b):
        """Check if two positions are adjacent zones."""
        zones = ["left", "center_left", "center_right", "right"]
        if pos_a not in zones or pos_b not in zones:
            return False
        return abs(zones.index(pos_a) - zones.index(pos_b)) <= 1

    @property
    def events(self):
        """Get all contagion events detected this session."""
        return self._contagion_events

    @property
    def event_count(self):
        """Get total number of contagion events."""
        return len(self._contagion_events)
