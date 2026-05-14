"""Overlay module — draws bounding boxes, labels, and stats on video frames."""

import time

import cv2


class OverlayRenderer:
    """Draws face boxes, EAR/pose values, face count, and FPS on frames."""

    def __init__(self):
        """Initialize FPS tracking."""
        self._prev_time = time.time()
        self._fps = 0.0

    def draw(self, frame, faces_data):
        """
        Draw overlay on frame with all face info and stats.

        Args:
            frame: BGR image (numpy array) to draw on.
            faces_data: List of dicts, one per face:
                {
                    "landmarks": landmark list,
                    "ear": float,
                    "yaw": float,
                    "pitch": float,
                    "roll": float,
                    "bbox": (x, y, w, h) or None
                }

        Returns:
            Frame with overlay drawn (modifies in place and returns).
        """
        h, w = frame.shape[:2]

        # Draw each face
        for face in faces_data:
            self._draw_face(frame, face, h, w)

        # Draw stats bar at bottom
        self._draw_stats(frame, len(faces_data), h, w)

        return frame

    def _draw_face(self, frame, face_data, frame_h, frame_w):
        """Draw bounding box and values for a single face."""
        landmarks = face_data["landmarks"]
        ear = face_data["ear"]
        yaw = face_data["yaw"]
        pitch = face_data["pitch"]

        # Calculate bounding box from landmarks
        x_coords = [lm.x * frame_w for lm in landmarks]
        y_coords = [lm.y * frame_h for lm in landmarks]

        x_min = int(min(x_coords)) - 10
        y_min = int(min(y_coords)) - 10
        x_max = int(max(x_coords)) + 10
        y_max = int(max(y_coords)) + 10

        # Clamp to frame bounds
        x_min = max(0, x_min)
        y_min = max(0, y_min)
        x_max = min(frame_w, x_max)
        y_max = min(frame_h, y_max)

        # Draw green rectangle
        color = (0, 255, 0)
        cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, 2)

        # Display EAR value
        cv2.putText(frame, f"EAR: {ear:.2f}", (x_min, y_max + 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

        # Display yaw and pitch
        cv2.putText(frame, f"Yaw: {yaw:.0f} deg", (x_min, y_max + 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        cv2.putText(frame, f"Pitch: {pitch:.0f} deg", (x_min, y_max + 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

    def _draw_stats(self, frame, face_count, frame_h, frame_w):
        """Draw face count and FPS at bottom of frame."""
        # Calculate FPS
        current_time = time.time()
        elapsed = current_time - self._prev_time
        if elapsed > 0:
            self._fps = 1.0 / elapsed
        self._prev_time = current_time

        # Stats text at bottom-left
        stats_text = f"Faces: {face_count} | FPS: {self._fps:.0f}"
        cv2.putText(frame, stats_text, (10, frame_h - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
