"""Attention analysis module — EAR calculation, head pose estimation, state classification."""

import cv2
import numpy as np

from config import CONFIG

# MediaPipe FaceLandmarker landmark indices for eyes
# Left eye (from viewer's perspective — actually person's right eye)
LEFT_EYE = [33, 160, 158, 133, 153, 144]
# Right eye (from viewer's perspective — actually person's left eye)
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

# Landmark indices for head pose estimation (6 anchor points)
# Nose tip, Chin, Left eye corner, Right eye corner, Left mouth, Right mouth
POSE_LANDMARKS = [1, 152, 33, 263, 61, 291]

# Lip landmarks for Mouth Aspect Ratio (yawning detection)
# Upper lip top, Lower lip bottom, Left mouth corner, Right mouth corner
UPPER_LIP = 13
LOWER_LIP = 14
LEFT_MOUTH = 78
RIGHT_MOUTH = 308

# 3D model points for a generic face (approximate real-world coordinates in mm)
# These correspond to the 6 POSE_LANDMARKS above
_3D_FACE_MODEL = np.array([
    [0.0, 0.0, 0.0],          # Nose tip
    [0.0, -330.0, -65.0],     # Chin
    [-225.0, 170.0, -135.0],  # Left eye corner
    [225.0, 170.0, -135.0],   # Right eye corner
    [-150.0, -150.0, -125.0], # Left mouth corner
    [150.0, -150.0, -125.0],  # Right mouth corner
], dtype=np.float64)


def _euclidean_distance(point1, point2):
    """Calculate 2D Euclidean distance between two landmark points."""
    return np.sqrt((point1.x - point2.x) ** 2 + (point1.y - point2.y) ** 2)


def calculate_ear(landmarks):
    """
    Calculate Eye Aspect Ratio (EAR) — average of both eyes.

    EAR = (|p2-p6| + |p3-p5|) / (2 * |p1-p4|)

    Where p1-p6 are the 6 landmarks around each eye:
        p1 = outer corner, p4 = inner corner (horizontal)
        p2, p3 = upper lid points
        p5, p6 = lower lid points

    Args:
        landmarks: List of 478 face landmarks from MediaPipe.

    Returns:
        Float — average EAR of both eyes. ~0.25-0.35 when open, <0.2 when closed.
    """
    left_ear = _single_eye_ear(landmarks, LEFT_EYE)
    right_ear = _single_eye_ear(landmarks, RIGHT_EYE)

    return (left_ear + right_ear) / 2.0


def _single_eye_ear(landmarks, eye_indices):
    """Calculate EAR for a single eye given its 6 landmark indices."""
    p1 = landmarks[eye_indices[0]]  # Outer corner
    p2 = landmarks[eye_indices[1]]  # Upper lid (outer)
    p3 = landmarks[eye_indices[2]]  # Upper lid (inner)
    p4 = landmarks[eye_indices[3]]  # Inner corner
    p5 = landmarks[eye_indices[4]]  # Lower lid (inner)
    p6 = landmarks[eye_indices[5]]  # Lower lid (outer)

    # Vertical distances
    vertical_1 = _euclidean_distance(p2, p6)
    vertical_2 = _euclidean_distance(p3, p5)

    # Horizontal distance
    horizontal = _euclidean_distance(p1, p4)

    # Avoid division by zero
    if horizontal == 0:
        return 0.0

    ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
    return ear


def calculate_head_pose(landmarks, frame_shape):
    """
    Estimate head pose (yaw, pitch, roll) using solvePnP.

    Uses 6 facial anchor points mapped to a 3D face model to solve
    the Perspective-n-Point problem and extract rotation angles.

    Args:
        landmarks: List of 478 face landmarks from MediaPipe.
        frame_shape: Tuple (height, width) of the frame.

    Returns:
        Tuple (yaw, pitch, roll) in degrees.
        - yaw: left/right head turn (negative = looking left, positive = right)
        - pitch: up/down nod (negative = looking down, positive = looking up)
        - roll: head tilt (negative = tilt left, positive = tilt right)
    """
    h, w = frame_shape[:2]

    # Extract 2D image points from landmarks (convert normalized to pixel coords)
    image_points = np.array([
        [landmarks[idx].x * w, landmarks[idx].y * h]
        for idx in POSE_LANDMARKS
    ], dtype=np.float64)

    # Camera matrix (approximate — assumes center of image is principal point)
    focal_length = w
    camera_matrix = np.array([
        [focal_length, 0, w / 2],
        [0, focal_length, h / 2],
        [0, 0, 1]
    ], dtype=np.float64)

    # No lens distortion assumed
    dist_coeffs = np.zeros((4, 1), dtype=np.float64)

    # Solve PnP — find rotation and translation vectors
    success, rotation_vector, translation_vector = cv2.solvePnP(
        _3D_FACE_MODEL,
        image_points,
        camera_matrix,
        dist_coeffs,
        flags=cv2.SOLVEPNP_ITERATIVE
    )

    if not success:
        return 0.0, 0.0, 0.0

    # Convert rotation vector to rotation matrix
    rotation_matrix, _ = cv2.Rodrigues(rotation_vector)

    # Decompose rotation matrix to Euler angles
    # Using the projection matrix approach
    proj_matrix = np.hstack((rotation_matrix, translation_vector))
    _, _, _, _, _, _, euler_angles = cv2.decomposeProjectionMatrix(proj_matrix)

    pitch = euler_angles[0][0]  # Up/down
    yaw = euler_angles[1][0]    # Left/right
    roll = euler_angles[2][0]   # Tilt

    return yaw, pitch, roll


def calculate_mar(landmarks):
    """
    Calculate Mouth Aspect Ratio (MAR) for yawning detection.

    MAR = vertical_distance / horizontal_distance

    Args:
        landmarks: List of 478 face landmarks from MediaPipe.

    Returns:
        Float — MAR value. ~0.1-0.3 normal, >0.6 when yawning/mouth wide open.
    """
    upper = landmarks[UPPER_LIP]
    lower = landmarks[LOWER_LIP]
    left = landmarks[LEFT_MOUTH]
    right = landmarks[RIGHT_MOUTH]

    # Vertical distance (mouth opening)
    vertical = _euclidean_distance(upper, lower)

    # Horizontal distance (mouth width)
    horizontal = _euclidean_distance(left, right)

    if horizontal == 0:
        return 0.0

    return vertical / horizontal


class AttentionAnalyzer:
    """Classifies attention state per face using temporal tracking and grace periods."""

    # State constants
    ATTENTIVE = "attentive"
    HIGHLY_ENGAGED = "highly_engaged"
    BRIEFLY_DISTRACTED = "briefly_distracted"
    DISTRACTED = "distracted"
    LOOKING_DOWN = "looking_down"
    DROWSY = "drowsy"
    YAWNING = "yawning"

    def __init__(self):
        """Initialize per-face tracking storage."""
        # Dict of face_id → tracking data
        self._faces = {}
        self._discussion_mode = False

    def set_discussion_mode(self, enabled):
        """Toggle discussion mode — looking sideways is not penalized."""
        self._discussion_mode = enabled

    @property
    def is_discussion_mode(self):
        """Check if discussion mode is active."""
        return self._discussion_mode

    def classify(self, ear, yaw, pitch, face_id, mar=0.0):
        """
        Classify attention state for a face based on EAR, yaw, pitch, MAR and duration.

        Args:
            ear: Eye Aspect Ratio (float).
            yaw: Head yaw angle in degrees (float).
            pitch: Head pitch angle in degrees (float).
            face_id: Unique identifier for this face (int).
            mar: Mouth Aspect Ratio (float). >0.6 = yawning.

        Returns:
            Dict with:
                "state": state string
                "duration": seconds in current raw condition (float)
        """
        import time
        now = time.time()

        # Get or create tracking data for this face
        if face_id not in self._faces:
            self._faces[face_id] = {
                "condition": None,
                "condition_start": now,
                "state": self.ATTENTIVE,
                "state_start": now,
            }

        face = self._faces[face_id]

        # Determine raw condition from current measurements
        raw_condition = self._get_raw_condition(ear, yaw, pitch, mar)

        # If condition changed, reset timer
        if raw_condition != face["condition"]:
            face["condition"] = raw_condition
            face["condition_start"] = now

        # Duration in current condition
        duration = now - face["condition_start"]

        # Apply grace periods to determine actual state
        state = self._apply_grace_periods(raw_condition, duration, face)

        # Update state tracking
        if state != face["state"]:
            face["state"] = state
            face["state_start"] = now

        state_duration = now - face["state_start"]

        return {
            "state": state,
            "duration": state_duration,
        }

    def _get_raw_condition(self, ear, yaw, pitch, mar):
        """Determine raw condition from measurements (no grace periods yet)."""
        # Check drowsy first (eyes closed)
        if ear < CONFIG["EAR_THRESHOLD"]:
            return "eyes_closed"

        # Check yawning (mouth wide open)
        if mar > CONFIG["MAR_THRESHOLD"]:
            return "yawning"

        # Check looking away (head turned) — SKIP in discussion mode
        if not self._discussion_mode and abs(yaw) > CONFIG["YAW_THRESHOLD"]:
            return "looking_away"

        # Check looking down
        if pitch < CONFIG["PITCH_DOWN_THRESHOLD"]:
            return "looking_down"

        # Default: facing forward, eyes open
        return "forward"

    def _apply_grace_periods(self, raw_condition, duration, face):
        """Apply time-based grace periods to convert raw condition to state."""

        if raw_condition == "forward":
            # Check if attentive long enough for "highly engaged"
            if duration >= CONFIG["HIGHLY_ENGAGED_TIME"]:
                return self.HIGHLY_ENGAGED
            return self.ATTENTIVE

        elif raw_condition == "eyes_closed":
            # Blink grace: ignore if < BLINK_DURATION_MAX
            if duration < CONFIG["BLINK_DURATION_MAX"]:
                return face["state"]  # Keep previous state (it's just a blink)
            # Drowsy: eyes closed for > DROWSY_DURATION
            if duration >= CONFIG["DROWSY_DURATION"]:
                return self.DROWSY
            # Between blink and drowsy threshold — keep previous state
            return face["state"]

        elif raw_condition == "looking_away":
            # Grace period: ignore brief looks away
            if duration < CONFIG["DISTRACTION_GRACE"]:
                return face["state"]  # Keep previous state
            # Briefly distracted: 3-8 seconds
            if duration < CONFIG["FULL_DISTRACTION_TIME"]:
                return self.BRIEFLY_DISTRACTED
            # Fully distracted: > 8 seconds
            return self.DISTRACTED

        elif raw_condition == "looking_down":
            # Grace period for brief down-looks
            if duration < CONFIG["NOTE_TAKING_GRACE"]:
                return face["state"]  # Keep previous state
            # Looking down (will be refined in Phase 3 with note-taking detection)
            return self.LOOKING_DOWN

        elif raw_condition == "yawning":
            # Yawn must last 2-4 seconds to count
            if duration < CONFIG["YAWN_DURATION_MIN"]:
                return face["state"]  # Keep previous state — might just be talking
            return self.YAWNING

        return self.ATTENTIVE

    def reset_face(self, face_id):
        """Remove tracking data for a face that disappeared."""
        if face_id in self._faces:
            del self._faces[face_id]

    def get_active_face_ids(self):
        """Return list of currently tracked face IDs."""
        return list(self._faces.keys())
