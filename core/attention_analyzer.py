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
