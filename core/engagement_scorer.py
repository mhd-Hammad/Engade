"""Engagement scoring module — calculates weighted class engagement percentage."""

from collections import deque

from config import CONFIG


class EngagementScorer:
    """Calculates overall engagement score from individual face states."""

    # State → weight mapping
    WEIGHTS = {
        "attentive": CONFIG["WEIGHT_ATTENTIVE"],
        "highly_engaged": CONFIG["WEIGHT_HIGHLY_ENGAGED"],
        "looking_down": CONFIG["WEIGHT_LOOKING_DOWN_NOTES"],
        "looking_down_notes": CONFIG["WEIGHT_LOOKING_DOWN_NOTES"],
        "looking_down_extended": CONFIG["WEIGHT_DISTRACTED"],
        "briefly_distracted": CONFIG["WEIGHT_BRIEFLY_DISTRACTED"],
        "distracted": CONFIG["WEIGHT_DISTRACTED"],
        "yawning": CONFIG["WEIGHT_YAWNING"],
        "drowsy": CONFIG["WEIGHT_DROWSY"],
    }

    def __init__(self):
        """Initialize rolling average buffer."""
        self._history = deque(maxlen=CONFIG["ROLLING_AVERAGE_FRAMES"])

    def calculate(self, states_list):
        """
        Calculate engagement percentage from list of face states.

        Args:
            states_list: List of state strings (one per detected face).
                         e.g. ["attentive", "distracted", "attentive"]

        Returns:
            Float — engagement percentage (0.0 to 100.0), smoothed by rolling average.
            Returns 0.0 if no faces.
        """
        if not states_list:
            return self._get_smoothed()

        # Calculate raw score for this frame
        total_weight = sum(
            self.WEIGHTS.get(state, 0.5) for state in states_list
        )
        max_possible = len(states_list) * 1.0
        raw_score = (total_weight / max_possible) * 100.0

        # Add to rolling history
        self._history.append(raw_score)

        return self._get_smoothed()

    def _get_smoothed(self):
        """Return rolling average of recent scores."""
        if not self._history:
            return 0.0
        return sum(self._history) / len(self._history)

    def get_raw_score(self, states_list):
        """Get instantaneous score without smoothing (for logging)."""
        if not states_list:
            return 0.0

        total_weight = sum(
            self.WEIGHTS.get(state, 0.5) for state in states_list
        )
        max_possible = len(states_list) * 1.0
        return (total_weight / max_possible) * 100.0

    def reset(self):
        """Clear rolling history (e.g. after a break)."""
        self._history.clear()
