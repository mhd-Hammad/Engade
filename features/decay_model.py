"""Engagement decay model — tracks score trend and predicts attention loss."""

import time
from collections import deque

import numpy as np


class DecayModel:
    """Tracks engagement trend over time and warns when attention is fading."""

    def __init__(self, window_seconds=180):
        """
        Initialize decay tracking.

        Args:
            window_seconds: How many seconds of history to analyze (default 3 min).
        """
        self._window = window_seconds
        self._history = deque(maxlen=500)  # (timestamp, score) pairs
        self._peak_score = 0.0
        self._peak_time = time.time()

    def update(self, engagement_score):
        """
        Add current engagement score to history and analyze trend.

        Args:
            engagement_score: Current engagement (0-100).

        Returns:
            Dict with:
                "slope": float (change per minute, negative = declining)
                "is_declining": bool
                "warning": str or None
                "half_life_minutes": float or None (time until 50% of peak)
        """
        now = time.time()
        self._history.append((now, engagement_score))

        # Track peak
        if engagement_score > self._peak_score:
            self._peak_score = engagement_score
            self._peak_time = now

        # Need at least 30 seconds of data to analyze
        if len(self._history) < 10:
            return {
                "slope": 0.0,
                "is_declining": False,
                "warning": None,
                "half_life_minutes": None,
            }

        # Get data from last 3 minutes
        cutoff = now - self._window
        recent = [(t, s) for t, s in self._history if t > cutoff]

        if len(recent) < 5:
            return {
                "slope": 0.0,
                "is_declining": False,
                "warning": None,
                "half_life_minutes": None,
            }

        # Calculate slope (linear regression)
        times = np.array([(t - recent[0][0]) / 60.0 for t, s in recent])  # minutes
        scores = np.array([s for t, s in recent])

        # Simple linear fit: slope = change in score per minute
        if len(times) > 1 and times[-1] > times[0]:
            slope = np.polyfit(times, scores, 1)[0]  # score change per minute
        else:
            slope = 0.0

        # Determine if declining
        is_declining = slope < -2.0  # Dropping more than 2% per minute

        # Generate warning
        warning = None
        if slope < -5.0:
            warning = "Attention fading rapidly"
        elif slope < -2.0:
            warning = "Attention fading"

        # Calculate half-life (time until score drops to 50% of peak)
        half_life = None
        if slope < -1.0 and engagement_score > 0:
            target = self._peak_score * 0.5
            if engagement_score > target:
                points_to_drop = engagement_score - target
                half_life = abs(points_to_drop / slope)  # minutes

        return {
            "slope": round(slope, 2),
            "is_declining": is_declining,
            "warning": warning,
            "half_life_minutes": round(half_life, 1) if half_life else None,
        }

    @property
    def peak_score(self):
        """Get the highest engagement score seen this session."""
        return self._peak_score

    def reset(self):
        """Reset decay tracking (e.g. after a break)."""
        self._history.clear()
        self._peak_score = 0.0
        self._peak_time = time.time()
