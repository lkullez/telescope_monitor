# Installation and Setup Guide for Telescope Monitor

## Quick Start Guide

### System Requirements
- Python 3.7 or higher
- OpenCV Python package
- Network access to your Tapo C200 camera
- ArUco markers printed and attached to telescope

### Installation

1. **Install Python dependencies:**
```bash
pip install opencv-python opencv-contrib-python numpy
```

2. **Download the telescope monitoring scripts:**
   - `telescope_monitor.py` - Main monitoring application
   - `generate_markers.py` - ArUco marker generator
   - `config_template.py` - Configuration template

### Setup Steps

#### Step 1: Configure Your Tapo C200 Camera
1. Set up your Tapo C200 using the mobile app
2. Create a camera account with username/password (not your TP-Link account)
3. Find your camera's IP address from your router or the Tapo app
4. Test RTSP access using VLC: `rtsp://username:password@CAMERA_IP:554/stream1`

#### Step 2: Generate ArUco Markers
```bash
# Generate individual markers (IDs 0, 1, 2, 3)
python generate_markers.py --ids 0,1,2,3 --individual

# Generate a printable sheet with all markers
python generate_markers.py --ids 0,1,2,3 --sheet --size 200
```

#### Step 3: Print and Install Markers
1. Print the generated markers on white paper
2. Maintain the white border around each marker
3. Attach markers to your telescope at different positions:
   - Marker 0: Telescope tube front
   - Marker 1: Telescope tube rear
   - Marker 2: Mount counterweight
   - Marker 3: Mount base
4. Ensure markers are visible from camera position

#### Step 4: Test the System
```bash
# Single position check
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --single-check \
  --verbose

# Continuous monitoring
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --interval 10
```

### Usage Examples

#### Example 1: Pre-roof-close Safety Check
```bash
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --single-check \
  --target-area 200,150,800,600
```

#### Example 2: Remote Observatory Monitoring
```bash
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --interval 30 \
  --duration 7200 \
  --output-dir remote_monitoring
```

#### Example 3: Custom Target Area
```bash
# Define custom safe area (x1,y1,x2,y2 coordinates)
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --target-area 853,359,977,495 \
  --single-check
```

### Configuration Options

#### Command Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--camera-ip` | Yes | Camera IP address |
| `--username` | Yes | Camera username |
| `--password` | Yes | Camera password |
| `--rtsp-url` | No | Complete RTSP URL (overrides default) |
| `--marker-dict` | No | ArUco dictionary (default: DICT_6X6_250) |
| `--target-area` | No | Target area as 'x1,y1,x2,y2' |
| `--single-check` | No | Run single check instead of continuous |
| `--interval` | No | Monitoring interval in seconds (default: 5) |
| `--duration` | No | Maximum monitoring duration in seconds |
| `--output-dir` | No | Output directory for snapshots |
| `--verbose` | No | Enable verbose logging |

#### ArUco Dictionary Options
- `DICT_4X4_50`, `DICT_4X4_100`, `DICT_4X4_250`, `DICT_4X4_1000`
- `DICT_5X5_50`, `DICT_5X5_100`, `DICT_5X5_250`, `DICT_5X5_1000`
- `DICT_6X6_50`, `DICT_6X6_100`, `DICT_6X6_250`, `DICT_6X6_1000`
- `DICT_7X7_50`, `DICT_7X7_100`, `DICT_7X7_250`, `DICT_7X7_1000`
- `DICT_ARUCO_ORIGINAL`

*Recommendation: Use DICT_6X6_250 for good balance of detection accuracy and marker variety*

### Troubleshooting

#### Camera Connection Issues
1. **"Cannot open RTSP stream"**
   - Verify camera IP address
   - Check username/password
   - Ensure camera account (not TP-Link account) is used
   - Test with VLC player first

2. **"Cannot read from RTSP stream"**
   - Try different stream quality (`stream2` instead of `stream1`)
   - Check network connectivity
   - Restart camera

3. **Connection timeout**
   - Ensure port 554 is not blocked
   - Try UDP transport: Set environment variable `OPENCV_FFMPEG_CAPTURE_OPTIONS=rtsp_transport;udp`

#### Marker Detection Issues
1. **No markers detected**
   - Check marker print quality
   - Ensure adequate lighting
   - Verify correct ArUco dictionary
   - Check if markers are within camera view

2. **Intermittent detection**
   - Improve lighting conditions
   - Ensure markers are flat and unobstructed
   - Reduce camera distance if possible
   - Check for reflections or shadows

3. **False detections**
   - Use larger marker size
   - Improve print quality
   - Remove similar patterns from camera view

#### Performance Issues
1. **Slow detection**
   - Reduce image resolution using `stream2`
   - Decrease monitoring frequency
   - Close other applications

2. **High CPU usage**
   - Increase monitoring interval
   - Use lower resolution stream
   - Optimize detection parameters

### Integration Ideas

#### Integration with Observatory Automation
```python
import subprocess
import json

def check_telescope_safe():
    """Check if telescope is in safe position."""
    result = subprocess.run([
        'python', 'telescope_monitor.py',
        '--camera-ip', '192.168.1.100',
        '--username', 'admin',
        '--password', 'your_password',
        '--single-check'
    ], capture_output=True, text=True)
    
    # Parse results (you'd need to modify script to output JSON)
    # Return True if safe, False if unsafe
    return "TELESCOPE SAFE" in result.stdout

def close_roof_safely():
    """Close observatory roof only if telescope is safe."""
    if check_telescope_safe():
        print("Telescope position verified. Closing roof...")
        # Add your roof control code here
    else:
        print("ERROR: Telescope not in safe position!")
        # Add alert code here
```

#### Web Dashboard Integration
Create a simple web interface to monitor telescope status remotely using Flask or similar frameworks.

#### Email/SMS Alerts
Integrate with email or SMS services to receive alerts when telescope is in unsafe position.

### Maintenance

#### Regular Checks
- Weekly: Test marker detection accuracy
- Monthly: Check marker attachment and print quality
- Seasonally: Verify camera position and focus

#### Marker Replacement
- Replace markers if damaged or faded
- Keep spare printed markers available
- Consider weather-resistant marker protection

### Safety Notes

⚠️ **Important Safety Reminders:**
- This tool is an aid, not a replacement for visual confirmation
- Always verify telescope position manually before roof closure
- Test the system regularly with known safe/unsafe positions
- Have backup procedures if the monitoring system fails
- Consider multiple safety systems for redundancy

### Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all setup steps were completed correctly
3. Test individual components (camera connection, marker detection)
4. Check OpenCV and Python versions compatibility