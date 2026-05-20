"""Session manager — handles CSV logging, data accumulation, and session lifecycle."""

import csv
import os
import time
from datetime import datetime

from config import CONFIG


# CSV column headers
CSV_COLUMNS = [
    "timestamp",
    "total_faces",
    "attentive",
    "highly_engaged",
    "briefly_distracted",
    "distracted",
    "looking_down_notes",
    "looking_down_extended",
    "drowsy",
    "yawning",
    "engagement_score",
    "blink_rate",
    "collective_event",
    "frames_in_window",
]


class SessionManager:
    """Manages session lifecycle: CSV creation, data accumulation, periodic logging."""

    def __init__(self, subject_name=""):
        """
        Start a new session.

        Args:
            subject_name: Optional subject/class name for metadata.
        """
        self._start_time = datetime.now()
        self._accumulator = []
        self._last_flush_time = time.time()

        # Create session file
        self._session_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data", "sessions"
        )
        os.makedirs(self._session_dir, exist_ok=True)

        # Try to read session name from dashboard
        self._subject_name = subject_name
        meta_file = os.path.join(self._session_dir, "_current_session.json")
        if os.path.exists(meta_file):
            try:
                import json
                with open(meta_file, "r") as f:
                    meta = json.load(f)
                self._subject_name = meta.get("name", subject_name)
                os.remove(meta_file)  # Clean up
            except Exception:
                pass

        timestamp_str = self._start_time.strftime("%Y-%m-%d_%H-%M-%S")
        self._csv_path = os.path.join(
            self._session_dir, f"session_{timestamp_str}.csv"
        )

        # Open CSV file and write header
        self._csv_file = open(self._csv_path, "w", newline="")
        self._writer = csv.DictWriter(self._csv_file, fieldnames=CSV_COLUMNS)
        self._writer.writeheader()

        self._rows_written = 0

    @property
    def csv_path(self):
        """Get path to the session CSV file."""
        return self._csv_path

    @property
    def session_duration(self):
        """Get session duration in seconds."""
        return (datetime.now() - self._start_time).total_seconds()

    @property
    def rows_written(self):
        """Get number of CSV rows written so far."""
        return self._rows_written

    def on_frame(self, frame_result):
        """
        Called every frame with current detection results.

        Args:
            frame_result: Dict with keys:
                "face_count": int
                "states": list of state strings
                "engagement": float (0-100)
                "collective_event": string or None
        """
        self._accumulator.append(frame_result)

        # Check if it's time to flush (every 30 seconds)
        elapsed = time.time() - self._last_flush_time
        if elapsed >= CONFIG["CSV_LOG_INTERVAL"]:
            self._flush()

    def _flush(self):
        """Average accumulated data, write one CSV row, clear accumulator."""
        if not self._accumulator:
            return

        frames = self._accumulator
        num_frames = len(frames)

        # Count states across all frames
        state_counts = {
            "attentive": 0,
            "highly_engaged": 0,
            "briefly_distracted": 0,
            "distracted": 0,
            "looking_down_notes": 0,
            "looking_down_extended": 0,
            "drowsy": 0,
            "yawning": 0,
        }

        for frame in frames:
            for state in frame.get("states", []):
                if state in state_counts:
                    state_counts[state] += 1

        # Total state observations (faces × frames)
        total_observations = sum(state_counts.values())
        if total_observations == 0:
            total_observations = 1  # Avoid division by zero

        # Average face count
        avg_faces = sum(f.get("face_count", 0) for f in frames) / num_frames

        # Average engagement
        avg_engagement = sum(f.get("engagement", 0) for f in frames) / num_frames

        # Blink rate (placeholder — will be populated when fatigue predictor is added)
        avg_blink_rate = sum(f.get("blink_rate", 0) for f in frames) / num_frames

        # Most significant collective event in this window
        events = [f.get("collective_event") for f in frames if f.get("collective_event")]
        collective = events[0] if events else "none"

        # Build row
        row = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_faces": round(avg_faces, 1),
            "attentive": state_counts["attentive"],
            "highly_engaged": state_counts["highly_engaged"],
            "briefly_distracted": state_counts["briefly_distracted"],
            "distracted": state_counts["distracted"],
            "looking_down_notes": state_counts["looking_down_notes"],
            "looking_down_extended": state_counts["looking_down_extended"],
            "drowsy": state_counts["drowsy"],
            "yawning": state_counts["yawning"],
            "engagement_score": round(avg_engagement, 1),
            "blink_rate": round(avg_blink_rate, 1),
            "collective_event": collective,
            "frames_in_window": num_frames,
        }

        # Write to CSV
        self._writer.writerow(row)
        self._csv_file.flush()  # Ensure data is on disk
        self._rows_written += 1

        # Clear accumulator
        self._accumulator = []
        self._last_flush_time = time.time()

    def end_session(self):
        """
        End the session — flush remaining data, save metadata, close file.

        Returns:
            Path to the completed CSV file.
        """
        # Flush any remaining accumulated data
        if self._accumulator:
            self._flush()

        # Close CSV file
        self._csv_file.close()

        duration = self.session_duration

        # Save metadata JSON alongside CSV
        import json
        meta_path = self._csv_path.replace(".csv", "_meta.json")
        metadata = {
            "name": self._subject_name or "Unnamed Session",
            "start_time": self._start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "duration_minutes": round(duration / 60, 1),
            "rows": self._rows_written,
            "csv_file": os.path.basename(self._csv_path),
        }
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=2)

        print(f"\n[SESSION] Name: {self._subject_name}")
        print(f"[SESSION] Duration: {duration / 60:.1f} minutes")
        print(f"[SESSION] CSV rows: {self._rows_written}")
        print(f"[SESSION] File: {self._csv_path}")

        return self._csv_path
