"""
Engade Configuration — All adjustable thresholds and settings.
Single source of truth. Never hardcode values elsewhere.
"""

CONFIG = {
    # Eye Aspect Ratio
    "EAR_THRESHOLD": 0.2,              # Below this = eyes considered closed
    "BLINK_DURATION_MAX": 0.5,         # Seconds — normal blink duration

    # Head Pose
    "YAW_THRESHOLD": 20,               # Degrees — beyond this = looking away
    "PITCH_DOWN_THRESHOLD": -12,       # Degrees — below this = looking down

    # Grace Periods (seconds)
    "DISTRACTION_GRACE": 2,            # Brief look-away ignored (was 3, reduced for realism)
    "FULL_DISTRACTION_TIME": 5,        # After this = definitely distracted (was 8)
    "DROWSY_DURATION": 3,              # Eyes closed this long = drowsy
    "NOTE_TAKING_GRACE": 10,           # Brief down-look = probably notes
    "EXTENDED_DOWN_TIME": 30,          # Too long down = not notes
    "HIGHLY_ENGAGED_TIME": 60,         # Continuous attention for "highly engaged"

    # Engagement Weights
    "WEIGHT_ATTENTIVE": 1.0,
    "WEIGHT_HIGHLY_ENGAGED": 1.0,
    "WEIGHT_LOOKING_DOWN_NOTES": 0.7,
    "WEIGHT_BRIEFLY_DISTRACTED": 0.5,
    "WEIGHT_DISTRACTED": 0.2,
    "WEIGHT_YAWNING": 0.1,
    "WEIGHT_DROWSY": 0.0,

    # Scoring
    "ROLLING_AVERAGE_FRAMES": 50,      # ~3 seconds at 15fps
    "CSV_LOG_INTERVAL": 30,            # Seconds between CSV writes

    # Collective Detection
    "COLLECTIVE_THRESHOLD": 0.7,       # 70% of faces for collective event
    "BREAK_TIMEOUT": 30,               # Seconds with 0 faces = break

    # Fatigue
    "FATIGUE_BLINK_RATE": 25,          # Blinks/min threshold
    "CRITICAL_BLINK_RATE": 30,         # Severe fatigue threshold

    # Yawning
    "MAR_THRESHOLD": 0.6,              # Mouth aspect ratio for yawn
    "YAWN_DURATION_MIN": 2,            # Minimum seconds for yawn
    "YAWN_DURATION_MAX": 4,            # Maximum seconds for yawn

    # Camera
    "CAMERA_SOURCE": 0,                # 0=webcam, 1=DroidCam, or URL string
    "MAX_FACES": 5,
    "DETECTION_CONFIDENCE": 0.5,

    # Display
    "TEACHER_DISPLAY_UPDATE": 3,       # Seconds between teacher display refresh
}
