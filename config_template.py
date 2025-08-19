# Configuration Template for Telescope Monitor
# Copy this file as 'config.py' and customize for your setup

class Config:
    """Configuration settings for telescope monitoring system."""
    
    # Camera Configuration
    CAMERA_IP = "192.168.50.20"  # Replace with your Tapo C200 IP
    CAMERA_USERNAME = ""     # Your camera username
    CAMERA_PASSWORD = ""  # Your camera password
    
    # RTSP Stream Configuration  
    # Option 1: Use default format (recommended)
    USE_DEFAULT_RTSP = True
    
    # Option 2: Custom RTSP URL (if default doesn't work)
    CUSTOM_RTSP_URL = ""
    
    # Stream quality: "stream1" for 1080p, "stream2" for 360p
    STREAM_QUALITY = "stream1"
    
    # ArUco Marker Configuration
    MARKER_DICTIONARY = "DICT_6X6_250"  # ArUco dictionary type
    
    # Marker IDs that should be detected on telescope
    EXPECTED_MARKER_IDS = [0, 1, 2, 3]  # Add your marker IDs here
    
    # Target Area Configuration (where markers should be located)
    # Define as percentage of image dimensions or absolute pixels
    TARGET_AREA_MODE = "percentage"  # "percentage" or "absolute"
    
    # Percentage mode: values from 0.0 to 1.0
    TARGET_AREA_PERCENTAGE = {
        'x1': 0.25,  # Left boundary (25% from left)
        'y1': 0.25,  # Top boundary (25% from top)
        'x2': 0.75,  # Right boundary (75% from left)
        'y2': 0.75   # Bottom boundary (75% from top)
    }
    
    # Absolute mode: pixel coordinates
    TARGET_AREA_ABSOLUTE = {
        'x1': 320,   # Left boundary
        'y1': 240,   # Top boundary  
        'x2': 960,   # Right boundary
        'y2': 720    # Bottom boundary
    }
    
    # Monitoring Configuration
    DEFAULT_CHECK_INTERVAL = 5  # Seconds between checks
    SAVE_SNAPSHOTS = True
    SNAPSHOT_DIRECTORY = "snapshots"
    
    # Safety Configuration
    REQUIRE_ALL_MARKERS = False  # True: all expected markers must be detected
                               # False: any detected marker must be in safe area
    
    # Alert Configuration
    ENABLE_AUDIO_ALERTS = False  # Enable system beep on unsafe position
    ENABLE_EMAIL_ALERTS = False  # Enable email notifications
    
    # Email Configuration (if ENABLE_EMAIL_ALERTS = True)
    EMAIL_CONFIG = {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'sender_email': 'your_email@gmail.com',
        'sender_password': 'your_app_password',
        'recipient_email': 'alert_recipient@gmail.com',
        'subject': 'Telescope Position Alert'
    }
    
    # Logging Configuration
    LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
    LOG_FILE = "telescope_monitor.log"
    
    # Advanced Detection Parameters
    DETECTION_PARAMS = {
        'adaptiveThreshWinSizeMin': 3,
        'adaptiveThreshWinSizeMax': 23,
        'adaptiveThreshWinSizeStep': 10,
        'adaptiveThreshConstant': 7,
        'minMarkerPerimeterRate': 0.03,
        'maxMarkerPerimeterRate': 4.0,
        'polygonalApproxAccuracyRate': 0.03,
        'minCornerDistanceRate': 0.05,
        'minMarkerDistanceRate': 0.05,
        'cornerRefinementMethod': 0,  # 0: CORNER_REFINE_NONE
        'cornerRefinementWinSize': 5,
        'cornerRefinementMaxIterations': 30,
        'cornerRefinementMinAccuracy': 0.1
    }

# Observatory-specific configurations
# Customize these based on your telescope and setup

class ObservatoryConfig:
    """Observatory-specific settings."""
    
    # Telescope Information
    TELESCOPE_NAME = "My Observatory Telescope"
    TELESCOPE_TYPE = "Refractor"  # Refractor, Reflector, SCT, etc.
    
    # Safe Position Description
    SAFE_POSITION_DESCRIPTION = "Telescope pointed at zenith with covers closed"
    
    # Camera Position
    CAMERA_POSITION = "Observatory wall, 2m from telescope"
    CAMERA_HEIGHT = "1.5m above ground"
    CAMERA_ANGLE = "45° downward angle"
    
    # Marker Placement
    MARKER_PLACEMENT = {
        0: "Telescope tube - front",
        1: "Telescope tube - rear", 
        2: "Mount - counterweight bar",
        3: "Mount - base"
    }
    
    # Operating Procedures
    ROOF_CLOSE_CHECKLIST = [
        "1. Check telescope is in safe position using this tool",
        "2. Verify all markers are visible and in target area",
        "3. Ensure telescope covers are installed",
        "4. Check counterweight is secured",
        "5. Power down telescope electronics",
        "6. Close observatory roof"
    ]

# Example usage configurations for different scenarios

class UsageExamples:
    """Example configurations for different use cases."""
    
    # Quick single check before closing roof
    QUICK_CHECK = {
        'single_check': True,
        'save_snapshot': True,
        'show_overlay': True
    }
    
    # Continuous monitoring during remote session
    REMOTE_MONITORING = {
        'continuous': True,
        'interval': 10,  # Check every 10 seconds
        'save_snapshots': True,
        'max_duration': 3600  # 1 hour maximum
    }
    
    # Long-term monitoring with minimal storage
    LONG_TERM_MONITORING = {
        'continuous': True,
        'interval': 300,  # Check every 5 minutes
        'save_snapshots': False,  # Don't save images
        'log_only': True
    }

# Marker generation settings
class MarkerGenerationConfig:
    """Settings for generating ArUco markers."""
    
    # Marker generation
    MARKER_SIZE_PIXELS = 200
    MARKERS_PER_SHEET = 4
    MARKERS_PER_ROW = 2
    MARKER_SPACING = 50
    
    # Print settings
    RECOMMENDED_PRINT_SIZE = "5cm x 5cm"  # Physical size when printed
    PRINT_RESOLUTION = "300 DPI"
    PAPER_SIZE = "A4"