"""Event marker system — teacher keyboard shortcuts to mark teaching moments.

Appends to a fixed events.csv file per class (not a new file per session).
"""

import csv
import os
import time
from datetime import datetime


# Key → event type mapping
EVENT_KEYS = {
    ord('1'): "question",
    ord('2'): "break",
    ord('3'): "discussion",
    ord('4'): "activity",
    ord('5'): "lecture_resumed",
}

# Display names for overlay flash
EVENT_DISPLAY = {
    "question": "QUESTION MARKED",
    "break": "BREAK MARKED",
    "discussion": "DISCUSSION MODE",
    "activity": "ACTIVITY STARTED",
    "lecture_resumed": "LECTURE RESUMED",
}

# Events CSV columns
EVENTS_COLUMNS = [
    "session_id", "timestamp", "event_type", "engagement_before", "engagement_after"
]


class EventMarker:
    """Handles teacher keyboard event markers during a session."""

    def __init__(self, session_dir, session_id=""):
        """
        Initialize event marker system.

        Args:
            session_dir: Directory where class files are stored.
            session_id: Unique session identifier (from SessionManager).
        """
        self._events = []
        self._pending_after = []
        self._flash_text = ""
        self._flash_time = 0
        self._session_dir = session_dir
        self._session_id = session_id
        self._active_mode = None
        self._mode_start_time = None

        # Fixed events.csv file (append mode)
        self._csv_path = os.path.join(session_dir, "events.csv")
        os.makedirs(session_dir, exist_ok=True)

        file_exists = os.path.exists(self._csv_path) and os.path.getsize(self._csv_path) > 0
        self._csv_file = open(self._csv_path, "a", newline="")
        self._writer = csv.DictWriter(self._csv_file, fieldnames=EVENTS_COLUMNS)
        if not file_exists:
            self._writer.writeheader()
            self._csv_file.flush()

    def handle_key(self, key, current_engagement):
        """
        Check if a pressed key is an event marker.

        Args:
            key: Key code from cv2.waitKey().
            current_engagement: Current engagement score (float 0-100).

        Returns:
            True if key was an event marker, False otherwise.
        """
        if key not in EVENT_KEYS:
            return False

        event_type = EVENT_KEYS[key]
        now = time.time()

        # Track active mode
        if event_type == "discussion":
            self._active_mode = "DISCUSSION MODE"
            self._mode_start_time = now
        elif event_type == "activity":
            self._active_mode = "ACTIVITY MODE"
            self._mode_start_time = now
        elif event_type == "break":
            self._active_mode = "BREAK"
            self._mode_start_time = now
        elif event_type == "lecture_resumed":
            if self._active_mode and self._mode_start_time:
                mode_duration = now - self._mode_start_time
                print(f"  [MODE] {self._active_mode} lasted {mode_duration:.0f}s")
            self._active_mode = None
            self._mode_start_time = None

        # Record event
        event = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event_type": event_type,
            "engagement_before": round(current_engagement, 1),
            "engagement_after": None,
            "time_recorded": now,
        }

        self._events.append(event)
        self._pending_after.append(event)

        self._flash_text = f"{EVENT_DISPLAY.get(event_type, event_type.upper())}"
        self._flash_time = now

        print(f"  [EVENT] {event_type} at {event['timestamp']} "
              f"(engagement: {current_engagement:.0f}%)")

        return True

    def update(self, current_engagement):
        """Called every frame to check pending events that need engagement_after."""
        now = time.time()

        completed = []
        for event in self._pending_after:
            if now - event["time_recorded"] >= 30:
                event["engagement_after"] = round(current_engagement, 1)

                # Append to events.csv
                self._writer.writerow({
                    "session_id": self._session_id,
                    "timestamp": event["timestamp"],
                    "event_type": event["event_type"],
                    "engagement_before": event["engagement_before"],
                    "engagement_after": event["engagement_after"],
                })
                self._csv_file.flush()

                boost = event["engagement_after"] - event["engagement_before"]
                print(f"  [EVENT] {event['event_type']} -> "
                      f"boost: {boost:+.1f}% "
                      f"(before: {event['engagement_before']:.0f}%, "
                      f"after: {event['engagement_after']:.0f}%)")

                completed.append(event)

        for event in completed:
            self._pending_after.remove(event)

    def get_flash_text(self):
        """Get current flash text (shown for 2 seconds after event marked)."""
        if time.time() - self._flash_time < 2.0:
            return self._flash_text
        return ""

    @property
    def active_mode(self):
        """Get current active mode or None."""
        return self._active_mode

    @property
    def events(self):
        """Get all recorded events."""
        return self._events

    @property
    def csv_path(self):
        """Get path to events CSV file."""
        return self._csv_path

    def close(self):
        """Close the events CSV file."""
        for event in self._pending_after:
            self._writer.writerow({
                "session_id": self._session_id,
                "timestamp": event["timestamp"],
                "event_type": event["event_type"],
                "engagement_before": event["engagement_before"],
                "engagement_after": "N/A",
            })
        self._csv_file.close()
