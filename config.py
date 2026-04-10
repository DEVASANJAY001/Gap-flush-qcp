"""
Configuration constants for the Gap and Flush Ispection System.
Adjust these values based on camera setup and production line requirements.
"""

# --- Camera Settings ---
# URL for the IP camera (RTSP or HTTP MJPEG)
# Example: "rtsp://192.168.1.100:8080/video" or "http://192.168.1.100:4747/video"
# For testing with internal webcam, use 0
CAMERA_IP = "http://100.70.133.85:8080/video"
# Capture resolution
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# Display scale for the preview window (0.5 = 50% size)
DISPLAY_SCALE = 0.6

# --- Calibration Settings ---
# Real-world width of the car or a reference object in mm
KNOWN_CAR_WIDTH_MM = 1800.0 

# Camera focal length in pixels (to be calibrated)
# Computed as: (apparent_width_px * actual_distance_mm) / KNOWN_CAR_WIDTH_MM
FOCAL_LENGTH_PX = 1200.0 

# --- Detection Thresholds ---
# Minimum area for a contour to be considered a 'car' (pixels)
CAR_DETECTION_AREA_THRESHOLD = 50000 

# --- Tolerance Settings (mm) ---
# Acceptable gap range: (min, max)
GAP_TOLERANCE_MM = (2.0, 6.0)

# Maximum acceptable flush difference
FLUSH_TOLERANCE_MM = 1.5

# --- Smoothing Settings ---
# Exponential Moving Average factor (0.0 to 1.0)
# Lower = smoother but slower to respond
SMOOTHING_ALPHA = 0.2

# --- Region of Interest (ROI) ---
# List of boxes for specific inspection points
# Coordinates are (x, y, w, h) in original resolution pixels
ROI_BOXES = [
    {"name": "door_fender_gap", "x": 400, "y": 300, "w": 300, "h": 100, "target_gap": 5.5},
    {"name": "hood_fender_gap", "x": 600, "y": 150, "w": 250, "h": 100}
]

# --- Output Settings ---
LOG_FILE = "inspection_results.csv"
SNAPSHOT_DIR = "snapshots"
