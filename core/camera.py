"""Camera input module — handles webcam, DroidCam, and IP camera sources."""

import cv2

from config import CONFIG


class CameraSource:
    """Manages camera connection and frame retrieval."""

    def __init__(self, source=None):
        """
        Initialize camera connection.

        Args:
            source: Camera index (0, 1) or URL string. Defaults to CONFIG value.
        """
        self._source = source if source is not None else CONFIG["CAMERA_SOURCE"]
        self._cap = None
        self._failed_reads = 0
        self._max_failed_reads = 30  # ~1 second at 30fps before reconnect attempt
        self._connect()

    def _connect(self):
        """Open the video capture device."""
        self._cap = cv2.VideoCapture(self._source)

        if not self._cap.isOpened():
            raise ConnectionError(
                f"[ERROR] Cannot open camera source: {self._source}"
            )

        # Set buffer size to 1 — always get the latest frame, no pile-up
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self._failed_reads = 0

    @property
    def is_opened(self):
        """Check if camera is currently connected."""
        return self._cap is not None and self._cap.isOpened()

    def get_frame(self):
        """
        Read the latest frame from camera.

        Returns:
            numpy array (BGR image) or None if read failed.
        """
        if not self.is_opened:
            return None

        ret, frame = self._cap.read()

        if not ret:
            self._failed_reads += 1
            if self._failed_reads >= self._max_failed_reads:
                print("[WARNING] Camera connection lost. Attempting reconnect...")
                self._reconnect()
            return None

        self._failed_reads = 0
        return frame

    def _reconnect(self):
        """Attempt to reconnect to camera after connection loss."""
        self.release()
        try:
            self._connect()
            print("[INFO] Camera reconnected successfully.")
        except ConnectionError:
            print("[ERROR] Camera reconnect failed. Will retry on next frame.")

    def release(self):
        """Release camera resources."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
