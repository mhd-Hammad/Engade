"""Face detection module — MediaPipe FaceLandmarker wrapper for landmark extraction."""

import os

import mediapipe as mp
import numpy as np

from config import CONFIG

# Resolve model path relative to project root
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MODEL_PATH = os.path.join(_PROJECT_ROOT, "models", "face_landmarker.task")


class FaceDetector:
    """Detects faces and extracts 478 landmarks per face using MediaPipe FaceLandmarker."""

    def __init__(self):
        """Initialize MediaPipe FaceLandmarker with config values."""
        BaseOptions = mp.tasks.BaseOptions
        FaceLandmarker = mp.tasks.vision.FaceLandmarker
        FaceLandmarkerOptions = mp.tasks.vision.FaceLandmarkerOptions
        RunningMode = mp.tasks.vision.RunningMode

        options = FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=_MODEL_PATH),
            running_mode=RunningMode.IMAGE,
            num_faces=CONFIG["MAX_FACES"],
            min_face_detection_confidence=CONFIG["DETECTION_CONFIDENCE"],
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self._landmarker = FaceLandmarker.create_from_options(options)

    def detect(self, frame):
        """
        Detect faces and return landmark sets.

        Args:
            frame: BGR image (numpy array) from camera.

        Returns:
            List of landmark lists. Each face contains 478 landmarks
            with (x, y, z) as normalized floats (0.0 to 1.0).
            Returns empty list if no faces detected.
        """
        if frame is None:
            return []

        # Convert BGR to RGB for MediaPipe
        rgb_frame = np.ascontiguousarray(frame[:, :, ::-1])

        # Create MediaPipe Image from numpy array
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Detect
        result = self._landmarker.detect(mp_image)

        if not result.face_landmarks:
            return []

        return result.face_landmarks

    def release(self):
        """Release MediaPipe resources."""
        self._landmarker.close()
