"""Session manager — handles CSV logging, data accumulation, and session lifecycle.

Storage approach: 3 fixed files per class folder, rows appended with session_id.
  data/teachers/<teacher>/<class>/
  ├── sessions.csv        (all engagement data, session_id column to distinguish)
  ├── events.csv          (all event markers, session_id column)
  └── meta.json           (list of all session metadata)
"""

import csv
import json
import os
import re
import time
from datetime import datetime

from config import CONFIG


# CSV column headers (session_id added as first column)
CSV_COLUMNS = [
    "session_id",
    "session_name",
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
    "contagion_events",
    "collective_event",
    "frames_in_window",
]


def _sanitize_folder_name(name):
    """Convert a display name to a safe folder name."""
    safe = re.sub(r'[<>:"/\\|?*\[\]().,]', '', name)
    safe = re.sub(r'\s+', '_', safe.strip())
    safe = re.sub(r'_+', '_', safe)
    return safe[:80]


class SessionManager:
    """Manages session lifecycle: appends data to fixed CSV files per class."""

    def __init__(self, subject_name=""):
        """
        Start a new session. Appends to existing class CSV files.

        Args:
            subject_name: Optional session name for metadata.
        """
        self._start_time = datetime.now()
        self._accumulator = []
        self._last_flush_time = time.time()

        # Base data directory
        self._data_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "data"
        )
        self._legacy_sessions_dir = os.path.join(self._data_dir, "sessions")

        # Try to read session info from dashboard
        self._subject_name = subject_name
        self._class_name = ""
        self._teacher_name = ""
        meta_file = os.path.join(self._legacy_sessions_dir, "_current_session.json")
        if os.path.exists(meta_file):
            try:
                with open(meta_file, "r") as f:
                    meta = json.load(f)
                self._subject_name = meta.get("name", subject_name)
                self._class_name = meta.get("class", "")
                self._teacher_name = meta.get("teacher", "")
                os.remove(meta_file)
            except Exception:
                pass

        # Fallback teacher name
        if not self._teacher_name:
            teacher_file = os.path.join(self._data_dir, "_teacher.json")
            if os.path.exists(teacher_file):
                try:
                    with open(teacher_file, "r") as f:
                        teacher_data = json.load(f)
                    self._teacher_name = teacher_data.get("name", "")
                except Exception:
                    pass

        # Generate unique session ID
        self._session_id = self._start_time.strftime("%Y%m%d_%H%M%S")

        # Resolve class directory
        self._session_dir = self._resolve_session_dir()
        os.makedirs(self._session_dir, exist_ok=True)

        # Fixed file paths
        self._csv_path = os.path.join(self._session_dir, "sessions.csv")
        self._meta_path = os.path.join(self._session_dir, "meta.json")

        # Open sessions.csv in append mode (create with header if new or empty)
        file_exists = os.path.exists(self._csv_path) and os.path.getsize(self._csv_path) > 0
        self._csv_file = open(self._csv_path, "a", newline="")
        self._writer = csv.DictWriter(self._csv_file, fieldnames=CSV_COLUMNS)
        if not file_exists:
            self._writer.writeheader()
            self._csv_file.flush()

        self._rows_written = 0
        self._first_flush = True  # Flush quickly on first data

    def _resolve_session_dir(self):
        """Determine the correct directory: data/teachers/<teacher>/<class>/"""
        teacher_folder = _sanitize_folder_name(self._teacher_name) if self._teacher_name else "Default_Teacher"
        class_folder = _sanitize_folder_name(self._class_name) if self._class_name else "General"
        return os.path.join(self._data_dir, "teachers", teacher_folder, class_folder)

    @property
    def csv_path(self):
        """Get path to the sessions CSV file."""
        return self._csv_path

    @property
    def session_dir(self):
        """Get the directory where this class's files are stored."""
        return self._session_dir

    @property
    def session_id(self):
        """Get the unique session ID."""
        return self._session_id

    @property
    def session_duration(self):
        """Get session duration in seconds."""
        return (datetime.now() - self._start_time).total_seconds()

    @property
    def rows_written(self):
        """Get number of CSV rows written so far."""
        return self._rows_written

    def on_frame(self, frame_result):
        """Called every frame with current detection results."""
        self._accumulator.append(frame_result)

        elapsed = time.time() - self._last_flush_time
        # First flush after 5 seconds (so short sessions still get data)
        # Subsequent flushes every 30 seconds
        flush_interval = 5 if self._first_flush else CONFIG["CSV_LOG_INTERVAL"]
        if elapsed >= flush_interval:
            self._flush()
            self._first_flush = False

    def _flush(self):
        """Average accumulated data, append one CSV row, clear accumulator."""
        if not self._accumulator:
            return

        frames = self._accumulator
        num_frames = len(frames)

        state_counts = {
            "attentive": 0, "highly_engaged": 0, "briefly_distracted": 0,
            "distracted": 0, "looking_down_notes": 0, "looking_down_extended": 0,
            "drowsy": 0, "yawning": 0,
        }

        for frame in frames:
            for state in frame.get("states", []):
                # Map plain "looking_down" to "looking_down_notes" for CSV storage
                if state == "looking_down":
                    state_counts["looking_down_notes"] += 1
                elif state in state_counts:
                    state_counts[state] += 1

        avg_faces = sum(f.get("face_count", 0) for f in frames) / num_frames
        avg_engagement = sum(f.get("engagement", 0) for f in frames) / num_frames
        avg_blink_rate = sum(f.get("blink_rate", 0) for f in frames) / num_frames

        # Contagion events in this window
        contagion_count = sum(f.get("contagion_events", 0) for f in frames)

        events = [f.get("collective_event") for f in frames if f.get("collective_event")]
        collective = events[0] if events else "none"

        row = {
            "session_id": self._session_id,
            "session_name": self._subject_name or "Unnamed",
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
            "contagion_events": contagion_count,
            "collective_event": collective,
            "frames_in_window": num_frames,
        }

        self._writer.writerow(row)
        self._csv_file.flush()
        self._rows_written += 1

        self._accumulator = []
        self._last_flush_time = time.time()

    def end_session(self):
        """End the session — flush remaining data, update meta.json, close file."""
        if self._accumulator:
            self._flush()

        self._csv_file.close()

        duration = self.session_duration

        # Update meta.json (append this session's info to the list)
        meta_list = []
        if os.path.exists(self._meta_path):
            try:
                with open(self._meta_path, "r") as f:
                    meta_list = json.load(f)
            except Exception:
                meta_list = []

        meta_list.append({
            "session_id": self._session_id,
            "name": self._subject_name or "Unnamed Session",
            "class": self._class_name or "General",
            "teacher": self._teacher_name or "Default Teacher",
            "start_time": self._start_time.strftime("%Y-%m-%d %H:%M:%S"),
            "duration_minutes": round(duration / 60, 1),
            "rows": self._rows_written,
        })

        with open(self._meta_path, "w") as f:
            json.dump(meta_list, f, indent=2)

        print(f"\n[SESSION] Teacher: {self._teacher_name or 'Default Teacher'}")
        print(f"[SESSION] Class: {self._class_name or 'General'}")
        print(f"[SESSION] Name: {self._subject_name}")
        print(f"[SESSION] ID: {self._session_id}")
        print(f"[SESSION] Duration: {duration / 60:.1f} minutes")
        print(f"[SESSION] Rows appended: {self._rows_written}")
        print(f"[SESSION] File: {self._csv_path}")

        return self._csv_path
