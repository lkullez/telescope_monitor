# Smart Telescope Position Monitor using ArUco Markers
# For Tapo C200 Camera and Observatory Monitoring

import cv2
import numpy as np
import time
import os
from datetime import datetime
import argparse
import logging
import pyhid_usb_relay

class TelescopeMonitor:
    """
    Smart image analysis tool for monitoring telescope position using ArUco markers.
    Compatible with Tapo C200 RTSP stream.
    """
    
    def __init__(self, rtsp_url, username, password, camera_ip, 
                 marker_dict="DICT_6X6_250", target_areas=None, 
                 log_level=logging.INFO, output_dir="snapshots"):
        """
        Initialize the telescope monitor.
        
        Args:
            rtsp_url (str): Complete RTSP URL or just IP if using default format
            username (str): Camera username
            password (str): Camera password
            camera_ip (str): Camera IP address
            marker_dict (str): ArUco dictionary type
            target_areas (list): List of target area coordinates [{x1, y1, x2, y2}, ...]
            log_level: Logging level
            output_dir (str): Directory to save snapshots
        """
        
        # Setup logging
        logging.basicConfig(level=log_level, 
                          format='%(asctime)s - %(levelname)s - %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # Camera configuration
        self.username = username
        self.password = password
        self.camera_ip = camera_ip
        
        # Build RTSP URL if not complete
        if rtsp_url.startswith('rtsp://'):
            self.rtsp_url = rtsp_url
        else:
            # Use standard Tapo C200 RTSP format
            self.rtsp_url = f"rtsp://{username}:{password}@{camera_ip}:554/stream1"
        
        self.logger.info(f"RTSP URL configured: rtsp://{username}:***@{camera_ip}:554/stream1")
        
        # ArUco marker configuration
        self.marker_dict_name = marker_dict
        self.aruco_dict = self._get_aruco_dictionary(marker_dict)
        self.aruco_params = cv2.aruco.DetectorParameters()
        self.detector = cv2.aruco.ArucoDetector(self.aruco_dict, self.aruco_params)
        
        # Target area configuration (regions where markers should be)
        # Default to center area of image if not specified
        self.target_areas = target_areas if target_areas else []
        if not self.target_areas:
            self.logger.info("No target areas defined, will set defaults on connection")
        
        # Output configuration
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Camera capture object
        self.cap = None
        
        self.logger.info("Telescope Monitor initialized successfully")
    
    def _get_aruco_dictionary(self, dict_name):
        """Get ArUco dictionary by name."""
        aruco_dicts = {
            "DICT_4X4_50": cv2.aruco.DICT_4X4_50,
            "DICT_4X4_100": cv2.aruco.DICT_4X4_100,
            "DICT_4X4_250": cv2.aruco.DICT_4X4_250,
            "DICT_4X4_1000": cv2.aruco.DICT_4X4_1000,
            "DICT_5X5_50": cv2.aruco.DICT_5X5_50,
            "DICT_5X5_100": cv2.aruco.DICT_5X5_100,
            "DICT_5X5_250": cv2.aruco.DICT_5X5_250,
            "DICT_5X5_1000": cv2.aruco.DICT_5X5_1000,
            "DICT_6X6_50": cv2.aruco.DICT_6X6_50,
            "DICT_6X6_100": cv2.aruco.DICT_6X6_100,
            "DICT_6X6_250": cv2.aruco.DICT_6X6_250,
            "DICT_6X6_1000": cv2.aruco.DICT_6X6_1000,
            "DICT_7X7_50": cv2.aruco.DICT_7X7_50,
            "DICT_7X7_100": cv2.aruco.DICT_7X7_100,
            "DICT_7X7_250": cv2.aruco.DICT_7X7_250,
            "DICT_7X7_1000": cv2.aruco.DICT_7X7_1000,
            "DICT_ARUCO_ORIGINAL": cv2.aruco.DICT_ARUCO_ORIGINAL
        }
        
        if dict_name not in aruco_dicts:
            self.logger.warning(f"Unknown dictionary {dict_name}, using DICT_6X6_250")
            dict_name = "DICT_6X6_250"
        
        return cv2.aruco.getPredefinedDictionary(aruco_dicts[dict_name])

    def connect_camera(self):
        """Establish connection to camera RTSP stream."""
        try:
            # Set RTSP transport and timeout options
            os.environ['OPENCV_FFMPEG_CAPTURE_OPTIONS'] = 'rtsp_transport;tcp|timeout;5000'
            
            # Configure VideoCapture with additional parameters
            self.cap = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)
            
            # Set buffer size and timeouts
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer size
            self.cap.set(cv2.CAP_PROP_FPS, 30)        # Set target FPS
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            
            if not self.cap.isOpened():
                raise Exception("Cannot open RTSP stream")
            
            # Test frame capture with timeout
            success = False
            start_time = time.time()
            while time.time() - start_time < 10:  # 10 second timeout
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    success = True
                    break
                time.sleep(0.1)
            
            if not success:
                raise Exception("Timeout while reading initial frame")
        
            # Set default target areas if not specified (two zones)
            if not self.target_areas:
                h, w = frame.shape[:2]
                # First zone - center 50%
                self.target_areas.append({
                    'x1': w // 4,
                    'y1': h // 4,
                    'x2': w - (w // 4),
                    'y2': h - (h // 4)
                })
                # Second zone - bottom 30%
                self.target_areas.append({
                    'x1': w // 4,
                    'y1': int(h * 0.7),
                    'x2': w - (w // 4),
                    'y2': h - 20
                })
                self.logger.info(f"Default target areas set: {self.target_areas}")
        
            self.logger.info("Camera connected successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to connect to camera: {str(e)}")
            return False
    
    def disconnect_camera(self):
        """Disconnect from camera."""
        if self.cap:
            self.cap.release()
            self.cap = None
            self.logger.info("Camera disconnected")
    
    def capture_latest_frame(self):
        """Capture the latest frame from camera stream."""
        if not self.cap or not self.cap.isOpened():
            self.logger.error("Camera not connected")
            return None
        
        try:
            # Clear buffer with timeout
            start_time = time.time()
            last_frame = None
            
            while time.time() - start_time < 2:  # 2 second timeout
                ret, frame = self.cap.read()
                if not ret:
                    time.sleep(0.1)
                    continue
                last_frame = frame
            
            if last_frame is not None:
                self.logger.debug("Frame captured successfully")
                return last_frame
            else:
                self.logger.error("Failed to capture frame within timeout")
                # Try to reconnect
                self.disconnect_camera()
                if self.connect_camera():
                    return self.capture_latest_frame()
                return None
                
        except Exception as e:
            self.logger.error(f"Error capturing frame: {str(e)}")
            return None
    
    def detect_aruco_markers(self, frame):
        """
        Detect ArUco markers in the frame.
        
        Args:
            frame: Input image frame
            
        Returns:
            tuple: (corners, ids, rejected_candidates)
        """
        try:
            # Convert to grayscale for better detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect markers using ArucoDetector
            corners, ids, rejected = self.detector.detectMarkers(gray)
            
            self.logger.debug(f"Detected {len(corners) if corners else 0} markers")
            return corners, ids, rejected
            
        except Exception as e:
            self.logger.error(f"Error detecting markers: {str(e)}")
            return None, None, None
    
    def check_markers_in_target_area(self, corners, ids):
        """
        Check if detected markers are within any of the target areas.
        
        Args:
            corners: Marker corner coordinates
            ids: Marker IDs
            
        Returns:
            dict: Analysis results with marker positions and status
        """
        if not corners or ids is None:
            return {
                'markers_detected': False,
                'markers_in_area': False,
                'marker_count': 0,
                'markers_details': []
            }
        
        results = {
            'markers_detected': True,
            'markers_in_area': True,  # Will be set to False if any marker is outside
            'marker_count': len(corners),
            'markers_details': [],
            'all_markers_safe': True
        }
        
        target_areas = self.target_areas
        
        for i, (corner, marker_id) in enumerate(zip(corners, ids.flatten())):
            # Calculate marker center
            center_x = int(np.mean(corner[0][:, 0]))
            center_y = int(np.mean(corner[0][:, 1]))
            
            # Check if marker center is within any target area
            is_inside = False
            for area_idx, target_area in enumerate(target_areas):
                if (target_area['x1'] <= center_x <= target_area['x2'] and 
                    target_area['y1'] <= center_y <= target_area['y2']):
                    is_inside = True
                    break
            
            marker_info = {
                'id': int(marker_id),
                'center': (center_x, center_y),
                'corners': corner[0].tolist(),
                'is_in_target_area': is_inside
            }
            
            results['markers_details'].append(marker_info)
            
            if not is_inside:
                results['markers_in_area'] = False
                results['all_markers_safe'] = False
                self.logger.warning(f"Marker {marker_id} is outside target area at ({center_x}, {center_y})")
            else:
                self.logger.debug(f"Marker {marker_id} is safely inside target area at ({center_x}, {center_y})")
        
        return results
    
    def draw_analysis_overlay(self, frame, analysis_results):
        """Draw analysis overlay on frame showing target areas and marker positions."""
        overlay_frame = frame.copy()
        
        # Draw all target areas
        areas_with_markers = set(analysis_results.get('areas_with_markers', []))
        for idx, target_area in enumerate(self.target_areas):
            # Color based on whether area has markers (green if has markers, red if not)
            color = (0, 255, 0) if idx in areas_with_markers else (0, 0, 255)
            cv2.rectangle(overlay_frame, 
                         (target_area['x1'], target_area['y1']), 
                         (target_area['x2'], target_area['y2']), 
                         color, 2)
            status = "✓" if idx in areas_with_markers else "✗"
            cv2.putText(overlay_frame, f"Safe Zone {idx+1} {status}",
                       (target_area['x1'], target_area['y1'] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Draw detected markers
        if analysis_results['markers_detected']:
            for marker in analysis_results['markers_details']:
                center = marker['center']
                marker_id = marker['id']
                is_safe = marker['is_in_target_area']
                
                # Marker center point
                marker_color = (0, 255, 0) if is_safe else (0, 0, 255)
                cv2.circle(overlay_frame, center, 5, marker_color, -1)
                
                # Marker ID label
                label = f"ID:{marker_id} {'✓' if is_safe else '✗'}"
                cv2.putText(overlay_frame, label, 
                           (center[0] + 10, center[1] - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, marker_color, 2)
                
                # Draw marker boundaries
                corners = np.array(marker['corners'], dtype=np.int32)
                cv2.polylines(overlay_frame, [corners], True, marker_color, 2)
        
        # Status text
        markers_in_area = len(analysis_results.get('markers_outside_target', [])) == 0
        all_areas_covered = analysis_results.get('all_areas_covered', False)
        
        status_lines = [
            "TELESCOPE SAFE" if analysis_results['all_markers_safe'] else "TELESCOPE UNSAFE",
            f"All markers in zones: {'✓' if markers_in_area else '✗'}",
            f"All zones covered: {'✓' if all_areas_covered else '✗'}"
        ]
        
        status_color = (0, 255, 0) if analysis_results['all_markers_safe'] else (0, 0, 255)
        for i, line in enumerate(status_lines):
            y_pos = 70 + (i * 30)
            cv2.putText(overlay_frame, line, (10, y_pos),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        
        return overlay_frame
    
    def save_snapshot(self, frame, analysis_results, prefix="snapshot"):
        """Save snapshot with timestamp and analysis results."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        status = "safe" if analysis_results['all_markers_safe'] else "unsafe"
        filename = f"{prefix}_{timestamp}_{status}.jpg"
        filepath = os.path.join(self.output_dir, filename)
        
        cv2.imwrite(filepath, frame)
        self.logger.info(f"Snapshot saved: {filepath}")
        return filepath
    
    def analyze_current_position(self, save_snapshot=True, show_overlay=True):
        """Analyze current telescope position using ArUco markers."""
        frame = self.capture_latest_frame()
        if frame is None:
            self.logger.error("Could not capture frame for analysis")
            return {'success': False, 'error': 'Could not capture frame', 'all_markers_safe': False}

        corners, ids, rejected = self.detect_aruco_markers(frame)
        
        analysis = {
            'success': True,
            'timestamp': datetime.now(),
            'markers_detected': ids is not None,
            'markers_in_area': False,  # Default to False for safety
            'marker_count': len(ids) if ids is not None else 0,
            'marker_ids': ids.flatten().tolist() if ids is not None else [],
            'markers_details': [],
            'all_markers_safe': False,  # Default to False
            'markers_in_target': [],
            'markers_outside_target': [],
            'areas_with_markers': [],
            'all_areas_covered': False
        }
        
        if ids is not None and len(ids) > 0:
            markers_status = self.check_markers_in_target_area(corners, ids)
            analysis.update(markers_status)
            
            # Update safety conditions - both must be true for telescope to be safe
            analysis['markers_in_area'] = len(analysis['markers_outside_target']) == 0
            analysis['all_areas_covered'] = len(analysis['areas_with_markers']) == len(self.target_areas)
            analysis['all_markers_safe'] = analysis['markers_in_area'] and analysis['all_areas_covered']
        else:
            analysis['success'] = True  # Still successful analysis, just no markers found
            analysis['error'] = 'No markers detected - telescope position cannot be verified'
            analysis['all_markers_safe'] = False  # Explicitly mark as unsafe
    
        if show_overlay:
            overlay_frame = self.draw_analysis_overlay(frame, analysis)
        else:
            overlay_frame = frame
    
        if save_snapshot:
            prefix = "safe" if analysis['all_markers_safe'] else "unsafe"
            self.save_snapshot(overlay_frame, analysis, prefix=prefix)
    
        return analysis

    def check_markers_in_target_area(self, corners, ids):
        """Check which markers are within any of the target areas."""
        markers_in_target = []
        markers_outside_target = []
        markers_details = []
        areas_with_markers = set()  # Track which areas have markers

        for i in range(len(ids)):
            marker_id = ids[i][0]
            corner = corners[i][0]
            
            # Calculate marker center
            center_x = int(np.mean(corner[:, 0]))
            center_y = int(np.mean(corner[:, 1]))
            
            # Check if center is in any target area
            is_inside = False
            for area_idx, target_area in enumerate(self.target_areas):
                if (target_area['x1'] <= center_x <= target_area['x2'] and
                    target_area['y1'] <= center_y <= target_area['y2']):
                    is_inside = True
                    areas_with_markers.add(area_idx)  # Record which area contains marker
                    break
            
            if is_inside:
                markers_in_target.append(marker_id)
            else:
                markers_outside_target.append(marker_id)
            
            markers_details.append({
                'id': int(marker_id),
                'center': (center_x, center_y),
                'corners': corner.tolist(),
                'is_in_target_area': is_inside,
                'area_idx': area_idx if is_inside else None
            })
        
        # Check if all target areas have at least one marker
        all_areas_covered = len(areas_with_markers) == len(self.target_areas)
        
        return {
            'markers_in_target': markers_in_target,
            'markers_outside_target': markers_outside_target,
            'markers_details': markers_details,
            'marker_count': len(ids),
            'areas_with_markers': list(areas_with_markers),
            'all_areas_covered': all_areas_covered,  # New field indicating if all areas have markers
            'all_markers_safe': len(markers_outside_target) == 0 and all_areas_covered  # Updated safety condition
        }
    
    def run_continuous_monitoring(self, interval=5, max_duration=None):
        """
        Run continuous monitoring of telescope position.
        
        Args:
            interval (int): Check interval in seconds
            max_duration (int): Maximum duration in seconds (None for infinite)
        """
        self.logger.info(f"Starting continuous monitoring (interval: {interval}s)")
        
        start_time = time.time()
        
        try:
            while True:
                results = self.analyze_current_position(save_snapshot=True)
                
                if results['success']:
                    status = "SAFE" if results['all_markers_safe'] else "UNSAFE"
                    self.logger.info(
                        f"Status: {status} | Markers: {results['marker_count']} | "
                        f"In area: {results['markers_in_area']}"
                    )
                    
                    # Alert if telescope is in unsafe position
                    if not results['all_markers_safe']:
                        self.logger.warning("⚠️  TELESCOPE IN UNSAFE POSITION!")
                else:
                    self.logger.error(f"Analysis failed: {results.get('error', 'Unknown error')}")
                
                # Check duration limit
                if max_duration and (time.time() - start_time) > max_duration:
                    self.logger.info("Maximum duration reached, stopping monitoring")
                    break
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            self.logger.info("Monitoring stopped by user")
        except Exception as e:
            self.logger.error(f"Monitoring error: {str(e)}")
        finally:
            self.disconnect_camera()

# CLI Interface
def main():
    parser = argparse.ArgumentParser(description="Smart Telescope Position Monitor")
    parser.add_argument("--camera-ip", required=True, help="Camera IP address")
    parser.add_argument("--username", required=True, help="Camera username")
    parser.add_argument("--password", required=True, help="Camera password")
    parser.add_argument("--rtsp-url", help="Complete RTSP URL (optional)")
    parser.add_argument("--marker-dict", default="DICT_6X6_250", 
                       help="ArUco dictionary type")
    parser.add_argument("--target-areas", type=str, nargs='+',
                       help="Target areas in format 'x1,y1,x2,y2'. Multiple areas allowed.")
    parser.add_argument("--single-check", action="store_true", 
                       help="Run single check instead of continuous monitoring")
    parser.add_argument("--interval", type=int, default=5, 
                       help="Monitoring interval in seconds")
    parser.add_argument("--duration", type=int, 
                       help="Maximum monitoring duration in seconds")
    parser.add_argument("--output-dir", default="snapshots", 
                       help="Output directory for snapshots")
    parser.add_argument("--verbose", action="store_true", 
                       help="Enable verbose logging")
    parser.add_argument("--interactive-target", action="store_true",
                       help="Enable interactive target area selection")
    
    args = parser.parse_args()
    
    # Process target areas if provided
    target_areas = []
    if args.target_areas:
        for area in args.target_areas:
            try:
                x1, y1, x2, y2 = map(int, area.split(','))
                target_areas.append({'x1': x1, 'y1': y1, 'x2': x2, 'y2': y2})
            except ValueError:
                print(f"Error: Invalid target area format: {area}")
                print("Expected format: x1,y1,x2,y2")
                return
    
    log_level = logging.DEBUG if args.verbose else logging.INFO
    
    # Initialize monitor
    monitor = TelescopeMonitor(
        rtsp_url=args.rtsp_url or args.camera_ip,
        username=args.username,
        password=args.password,
        camera_ip=args.camera_ip,
        marker_dict=args.marker_dict,
        target_areas=target_areas,
        log_level=log_level,
        output_dir=args.output_dir
    )
    
    # Connect to camera
    if not monitor.connect_camera():
        print("Failed to connect to camera. Exiting.")
        return
    
    # Interactive target area selection if requested
    if args.interactive_target and not args.target_areas:
        if not monitor.set_target_area_interactive():
            print("Target area selection cancelled. Exiting.")
            monitor.disconnect_camera()
            return
    
    try:
        if args.single_check:
            # Single position check
            results = monitor.analyze_current_position()
            
            if results['success']:
                print(f"\n=== Telescope Position Analysis ===")
                print(f"Timestamp: {results['timestamp']}")
                print(f"Telescope Safe: {'✓ YES' if results['all_markers_safe'] else '✗ NO'}")
                print(f"Markers Detected: {results['marker_count']}")
                print(f"All Markers in Target Area: {'✓ YES' if results['markers_in_area'] else '✗ NO'}")
                
                
                if results.get('markers_details'):
                    print(f"\nMarker Details:")
                    for marker in results['markers_details']:
                        status = "✓ SAFE" if marker['is_in_target_area'] else "✗ UNSAFE"
                        print(f"  ID {marker['id']}: {marker['center']} - {status}")
            
                    # ─── Insert roof toggle here ───
                if results['all_markers_safe']:
                    print("All markers are safe: closing roof.")
                    toggle_roof()
                # ───────────────────────────────
        else:
            # Continuous monitoring
            monitor.run_continuous_monitoring(
                interval=args.interval,
                max_duration=args.duration
            )
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user")
    except Exception as e:
        print(f"\nError: {str(e)}")
    finally:
        monitor.disconnect_camera()

if __name__ == "__main__":
    main()

def toggle_roof():
    try:
        relay = pyhid_usb_relay.find()
    except Exception as e:
        sys.exit(f"Error: could not find USB relay board ({e})")

    else:  # toggle
        relay.toggle_state(1)
        time.sleep(3)
        relay.toggle_state(1)