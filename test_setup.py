# Test Script for Telescope Monitor Setup
# Use this script to test individual components of your setup

import cv2
import numpy as np
import os
import sys
from datetime import datetime
import time

def test_opencv_installation():
    """Test if OpenCV is properly installed with ArUco support."""
    print("=== Testing OpenCV Installation ===")
    
    try:
        print(f"OpenCV version: {cv2.__version__}")
        
        # Test ArUco module - Updated API calls
        aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        aruco_params = cv2.aruco.DetectorParameters()
        detector = cv2.aruco.ArucoDetector(aruco_dict, aruco_params)
        print("✓ ArUco module available")
        
        # Test marker generation - Updated API calls
        test_marker = np.zeros((100, 100), dtype=np.uint8)
        test_marker = cv2.aruco.generateImageMarker(aruco_dict, 0, 100, test_marker)
        print("✓ Marker generation working")
        
        return True
        
    except Exception as e:
        print(f"✗ OpenCV installation issue: {e}")
        return False

def test_camera_connection(camera_ip, username, password, stream="stream1"):
    """Test connection to Tapo C200 camera."""
    print("=== Testing Camera Connection ===")
    
    rtsp_url = f"rtsp://{username}:{password}@{camera_ip}:554/{stream}"
    print(f"Testing RTSP URL: rtsp://{username}:***@{camera_ip}:554/{stream}")
    
    try:
        # Set RTSP transport and timeout options
        os.environ['OPENCV_FFMPEG_CAPTURE_OPTIONS'] = 'rtsp_transport;tcp|timeout;5000'
        
        cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
        
        # Configure capture properties
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer size
        cap.set(cv2.CAP_PROP_FPS, 30)        # Set target FPS
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        
        if not cap.isOpened():
            print("✗ Cannot open RTSP stream")
            return False, None
        
        # Try to read frame with timeout
        success = False
        start_time = time.time()
        while time.time() - start_time < 10:  # 5 second timeout
            ret, frame = cap.read()
            if ret and frame is not None:
                success = True
                break
            time.sleep(0.1)
        
        if not success:
            print("✗ Cannot read from RTSP stream (timeout)")
            cap.release()
            return False, None
        
        height, width = frame.shape[:2]
        print(f"✓ Camera connected successfully")
        print(f"  Resolution: {width}x{height}")
        print(f"  Frame shape: {frame.shape}")
        
        # Save test frame
        test_filename = f"test_frame_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(test_filename, frame)
        print(f"  Test frame saved: {test_filename}")
        
        cap.release()
        return True, frame
        
    except Exception as e:
        print(f"✗ Camera connection error: {e}")
        return False, None

def test_marker_detection(frame, marker_dict="DICT_6X6_250"):
    """Test ArUco marker detection on a frame."""
    print("=== Testing Marker Detection ===")
    
    if frame is None:
        print("✗ No frame provided for testing")
        return False
    
    try:
        # Get ArUco dictionary - Updated API calls
        aruco_dicts = {
            "DICT_4X4_50": cv2.aruco.DICT_4X4_50,
            "DICT_6X6_250": cv2.aruco.DICT_6X6_250,
            "DICT_ARUCO_ORIGINAL": cv2.aruco.DICT_ARUCO_ORIGINAL
        }
        
        aruco_dict = cv2.aruco.getPredefinedDictionary(aruco_dicts.get(marker_dict, cv2.aruco.DICT_6X6_250))
        aruco_params = cv2.aruco.DetectorParameters()
        detector = cv2.aruco.ArucoDetector(aruco_dict, aruco_params)
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect markers - Updated API call
        corners, ids, rejected = detector.detectMarkers(gray)
        
        if ids is not None and len(ids) > 0:
            print(f"✓ Detected {len(ids)} markers")
            for i, marker_id in enumerate(ids.flatten()):
                center_x = int(np.mean(corners[i][0][:, 0]))
                center_y = int(np.mean(corners[i][0][:, 1]))
                print(f"  Marker ID {marker_id}: center at ({center_x}, {center_y})")
            
            # Draw markers on frame
            frame_with_markers = frame.copy()
            cv2.aruco.drawDetectedMarkers(frame_with_markers, corners, ids)
            
            # Save detection result
            detection_filename = f"test_detection_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            cv2.imwrite(detection_filename, frame_with_markers)
            print(f"  Detection result saved: {detection_filename}")
            
            return True
        else:
            print("✗ No markers detected")
            print("  Possible causes:")
            print("    - No ArUco markers in camera view")
            print("    - Poor lighting conditions") 
            print("    - Wrong marker dictionary type")
            print("    - Markers too small or too far")
            return False
            
    except Exception as e:
        print(f"✗ Marker detection error: {e}")
        return False

def test_target_area(frame, target_areas=None, interactive=False):
    """Test target area definition and visualization."""
    print("=== Testing Target Areas ===")
    
    if frame is None:
        print("✗ No frame provided for testing")
        return False
    
    height, width = frame.shape[:2]
    
    if interactive:
        selected_areas = select_multiple_target_areas(frame)
        if selected_areas:
            target_areas = selected_areas
            print("✓ Both target areas selected interactively")
        else:
            print("✗ Target area selection cancelled")
            return False
    
    # Default target areas (center 50% and bottom 30% of image)
    if not target_areas:
        margin_w, margin_h = width // 4, height // 4
        target_areas = [
            {   # First zone - center 50%
                'x1': margin_w,
                'y1': margin_h,
                'x2': width - margin_w,
                'y2': height - margin_h
            },
            {   # Second zone - bottom 30%
                'x1': margin_w,
                'y1': int(height * 0.7),
                'x2': width - margin_w,
                'y2': height - 20
            }
        ]
    
    print(f"✓ Target areas defined:")
    for idx, area in enumerate(target_areas, 1):
        print(f"\nSafe Zone {idx}:")
        print(f"  Top-left: ({area['x1']}, {area['y1']})")
        print(f"  Bottom-right: ({area['x2']}, {area['y2']})")
        print(f"  Size: {area['x2'] - area['x1']}x{area['y2'] - area['y1']}")
    
    # Draw target areas on frame
    frame_with_areas = frame.copy()
    for idx, area in enumerate(target_areas, 1):
        cv2.rectangle(frame_with_areas,
                     (area['x1'], area['y1']),
                     (area['x2'], area['y2']),
                     (0, 255, 0), 3)
        
        # Add label
        cv2.putText(frame_with_areas, f"SAFE ZONE {idx}",
                   (area['x1'], area['y1'] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Save target area visualization
    area_filename = f"test_target_areas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    cv2.imwrite(area_filename, frame_with_areas)
    print(f"\n✓ Target areas visualization saved: {area_filename}")
    
    return True

def generate_test_markers():
    """Generate test ArUco markers for setup."""
    print("=== Generating Test Markers ===")
    
    try:
        aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        marker_ids = [0, 1, 2, 3]
        marker_size = 200
        
        os.makedirs("test_markers", exist_ok=True)
        
        for marker_id in marker_ids:
            marker_img = np.zeros((marker_size, marker_size), dtype=np.uint8)
            marker_img = cv2.aruco.generateImageMarker(aruco_dict, marker_id, marker_size, marker_img)
            filename = f"test_markers/test_marker_{marker_id}.png"
            cv2.imwrite(filename, marker_img)
            print(f"✓ Generated marker {marker_id}: {filename}")
        
        # Generate marker sheet
        sheet_width = 2 * marker_size + 150
        sheet_height = 2 * marker_size + 150
        sheet = np.ones((sheet_height, sheet_width), dtype=np.uint8) * 255
        
        positions = [(50, 50), (250, 50), (50, 250), (250, 250)]
        
        for i, marker_id in enumerate(marker_ids):
            marker_img = np.zeros((marker_size, marker_size), dtype=np.uint8)
            marker_img = cv2.aruco.generateImageMarker(aruco_dict, marker_id, marker_size, marker_img)
            x, y = positions[i]
            sheet[y:y+marker_size, x:x+marker_size] = marker_img
            
            # Add label
            label = f"ID: {marker_id}"
            cv2.putText(sheet, label, (x + 50, y + marker_size + 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, 0, 2)
        
        sheet_filename = "test_markers/test_marker_sheet.png"
        cv2.imwrite(sheet_filename, sheet)
        print(f"✓ Generated marker sheet: {sheet_filename}")
        
        return True
        
    except Exception as e:
        print(f"✗ Marker generation error: {e}")
        return False

def run_comprehensive_test(camera_ip, username, password, interactive_target=False):
    """Run comprehensive system test."""
    print("=" * 50)
    print("TELESCOPE MONITOR - COMPREHENSIVE SYSTEM TEST")
    print("=" * 50)
    
    results = {}
    
    # Test 1: OpenCV Installation
    results['opencv'] = test_opencv_installation()
    print()
    
    # Test 2: Generate test markers
    results['markers'] = generate_test_markers()
    print()
    
    # Test 3: Camera connection
    results['camera'], frame = test_camera_connection(camera_ip, username, password)
    print()
    
    if results['camera'] and frame is not None:
        # Test 4: Marker detection
        results['detection'] = test_marker_detection(frame)
        print()
        
        # Test 5: Target area
        results['target_area'] = test_target_area(frame, interactive=interactive_target)
        print()
    else:
        results['detection'] = False
        results['target_area'] = False
    
    # Summary
    print("=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name.upper():<15}: {status}")
    
    all_passed = all(results.values())
    print(f"\nOVERALL: {'✓ ALL TESTS PASSED' if all_passed else '✗ SOME TESTS FAILED'}")
    
    if all_passed:
        print("\n🎉 Your system is ready for telescope monitoring!")
        print("\nNext steps:")
        print("1. Print the test markers from test_markers/ directory")
        print("2. Attach markers to your telescope")
        print("3. Run the main telescope_monitor.py script")
    else:
        print("\n⚠️  Please resolve the failed tests before proceeding.")
    
    return all_passed

def draw_target_area_selector(event, x, y, flags, param):
    """Mouse callback function for target area selection."""
    global selecting_target_area, target_area_start, target_area_end, selection_image
    
    if event == cv2.EVENT_LBUTTONDOWN:
        selecting_target_area = True
        target_area_start = (x, y)
        target_area_end = (x, y)
    
    elif event == cv2.EVENT_MOUSEMOVE and selecting_target_area:
        selection_image = param['original_image'].copy()
        target_area_end = (x, y)
        cv2.rectangle(selection_image, target_area_start, target_area_end, (0, 255, 0), 2)
        cv2.imshow('Select Target Area', selection_image)
    
    elif event == cv2.EVENT_LBUTTONUP:
        selecting_target_area = False
        target_area_end = (x, y)

def interactive_target_area_selection(frame, zone_number=1):
    """Interactive target area selection using mouse."""
    global selecting_target_area, target_area_start, target_area_end, selection_image
    
    if frame is None:
        print("✗ No frame provided for target area selection")
        return None
    
    selecting_target_area = False
    target_area_start = None
    target_area_end = None
    selection_image = frame.copy()
    
    window_name = f'Select Safe Zone {zone_number} - Click and drag, ENTER to confirm, ESC to cancel'
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.setMouseCallback(window_name, draw_target_area_selector, 
                        param={'original_image': frame})
    
    print(f"\nSelecting Safe Zone {zone_number}:")
    print("1. Click and drag to select area")
    print("2. Press ENTER to confirm selection")
    print("3. Press ESC to cancel")
    
    while True:
        cv2.imshow(window_name, selection_image)
        key = cv2.waitKey(1) & 0xFF
        
        if key == 13:  # ENTER key
            if target_area_start and target_area_end:
                cv2.destroyWindow(window_name)
                return {
                    'x1': min(target_area_start[0], target_area_end[0]),
                    'y1': min(target_area_start[1], target_area_end[1]),
                    'x2': max(target_area_start[0], target_area_end[0]),
                    'y2': max(target_area_start[1], target_area_end[1])
                }
        elif key == 27:  # ESC key
            cv2.destroyWindow(window_name)
            return None

def select_multiple_target_areas(frame):
    """Interactive selection of multiple target areas."""
    target_areas = []
    
    # Select first safe zone
    print("\nStarting interactive target area selection...")
    area1 = interactive_target_area_selection(frame, zone_number=1)
    if area1 is None:
        print("✗ First target area selection cancelled")
        return None
    target_areas.append(area1)
    
    # Draw first zone on frame copy for second selection
    frame_with_first = frame.copy()
    cv2.rectangle(frame_with_first,
                 (area1['x1'], area1['y1']),
                 (area1['x2'], area1['y2']),
                 (0, 255, 0), 2)
    cv2.putText(frame_with_first, "SAFE ZONE 1",
               (area1['x1'], area1['y1'] - 10),
               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Select second safe zone
    area2 = interactive_target_area_selection(frame_with_first, zone_number=2)
    if area2 is None:
        print("✗ Second target area selection cancelled")
        return None
    target_areas.append(area2)
    
    return target_areas

def main():
    """Main test function with command line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Telescope Monitor Setup")
    parser.add_argument("--test", choices=['all', 'opencv', 'markers', 'camera', 'detection', 'target_area'],
                       default="all", help="Select test to run")
    parser.add_argument("--camera-ip", type=str, help="IP address of the camera")
    parser.add_argument("--username", type=str, help="Camera username")
    parser.add_argument("--password", type=str, help="Camera password")
    parser.add_argument("--interactive-target", action="store_true",
                       help="Enable interactive target area selection")
    parser.add_argument("--target-areas", type=str, nargs='+',
                       help="Target areas in format 'x1,y1,x2,y2'. Multiple areas allowed.")
    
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
    
    if args.test == 'opencv':
        test_opencv_installation()
    elif args.test == 'markers':
        generate_test_markers()
    elif args.test == 'camera':
        if not all([args.camera_ip, args.username, args.password]):
            print("Camera test requires --camera-ip, --username, and --password")
            sys.exit(1)
        test_camera_connection(args.camera_ip, args.username, args.password)
    elif args.test == 'detection':
        if not all([args.camera_ip, args.username, args.password]):
            print("Detection test requires --camera-ip, --username, and --password")
            sys.exit(1)
        success, frame = test_camera_connection(args.camera_ip, args.username, args.password)
        if success:
            test_marker_detection(frame)
    elif args.test == 'target_area':
        if not all([args.camera_ip, args.username, args.password]):
            print("Target area test requires --camera-ip, --username, and --password")
            sys.exit(1)
        success, frame = test_camera_connection(args.camera_ip, args.username, args.password)
        if success:
            test_target_area(frame, target_areas=target_areas, interactive=args.interactive_target)
    elif args.test == 'all':
        if not all([args.camera_ip, args.username, args.password]):
            print("Comprehensive test requires --camera-ip, --username, and --password")
            print("\nUsage:")
            print("python test_setup.py --camera-ip 192.168.1.100 --username admin " + 
                  "--password your_password [--interactive-target]")
            sys.exit(1)
        run_comprehensive_test(args.camera_ip, args.username, args.password, 
                             interactive_target=args.interactive_target)

if __name__ == "__main__":
    main()