# Smart Telescope Position Monitor

A Python-based image analysis tool for monitoring telescope position using ArUco markers and a Tapo C200 security camera. This system helps ensure your telescope is in a safe position before closing your observatory roof.

## Features

- **Real-time RTSP stream capture** from Tapo C200 camera
- **ArUco marker detection** for precise telescope positioning
- **Configurable target areas** to define safe telescope positions
- **Single-check and continuous monitoring** modes
- **Automatic snapshot saving** with analysis overlays
- **Comprehensive logging** for troubleshooting
- **Command-line interface** for easy automation integration

## Quick Start

### 1. Create Virtual Environment
```bash
# Create a new virtual environment
python -m venv venv

# Activate the virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Verify Python installation
python --version
```

### 2. Install Dependencies
```bash
# Upgrade pip
pip install --upgrade pip

# Install required packages
pip install -r requirements.txt
```

### 3. Generate ArUco Markers
```bash
# Generate printable markers
python generate_markers.py --ids 0,1,2,3 --sheet --size 200
```

### 4. Configure Safe Zones
You can configure safe zones in three ways:

```bash
# 1. Interactive selection (recommended)
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --interactive-target

# 2. Manual coordinate specification
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --target-areas "100,100,300,300" "400,500,600,700"

# 3. Default zones (if no zones specified)
# - Zone 1: Center 50% of image
# - Zone 2: Bottom 30% of image
```

For safe operation, both zones must contain at least one marker:
- Zone 1: Primary telescope position (usually zenith)
- Zone 2: Secondary position (usually park position)

### 5. Test Your Setup
```bash
# Run comprehensive system test with interactive zone selection
python test_setup.py --camera-ip YOUR_CAMERA_IP --username YOUR_USERNAME --password YOUR_PASSWORD --interactive-target
```

### 6. Monitor Telescope Position
```bash
# Single safety check
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --single-check

# Continuous monitoring
python telescope_monitor.py \
  --camera-ip 192.168.1.100 \
  --username admin \
  --password your_password \
  --interval 30
```

## How It Works

1. **Camera Setup**: Connects to your Tapo C200 via RTSP stream
2. **Marker Detection**: Detects ArUco markers attached to your telescope
3. **Position Analysis**: Checks if markers are within defined safe areas
4. **Safety Assessment**: Reports whether telescope is safe for roof closure

### Safety Zone System
The monitor uses a dual-zone safety system:
- **Two Mandatory Zones**: Each zone represents a valid telescope position
- **Marker Requirements**: At least one marker must be present in each zone
- **Safety Logic**: Telescope is only considered safe when:
  1. All detected markers are within defined zones
  2. Both zones contain at least one marker

## File Structure

- `telescope_monitor.py` - Main monitoring application
- `generate_markers.py` - ArUco marker generator
- `test_setup.py` - System testing and validation
- `config_template.py` - Configuration template
- `setup_guide.md` - Detailed setup instructions
- `README.md` - This file

## Safety Features

- ✅ Real-time position verification
- ✅ Visual confirmation with overlay images
- ✅ Configurable safety zones
- ✅ Comprehensive logging
- ✅ Snapshot history for verification

## Use Cases

- **Pre-roof-close safety checks**
- **Remote observatory monitoring** 
- **Automated observatory systems integration**
- **Long-term position tracking**
- **Equipment safety verification**

## Requirements

- Python 3.7+
- OpenCV with ArUco support
- Tapo C200 camera with RTSP enabled
- Network connectivity to camera
- Printed ArUco markers

## Support

⚠️ **Important**: This tool is a safety aid, not a replacement for visual confirmation. Always verify telescope position manually before closing your observatory roof.

For detailed setup instructions, see `setup_guide.md`.

## Contributing

Contributions welcome! Please feel free to submit issues, feature requests, or pull requests.

## License

This project is provided as-is for educational and safety purposes. Use at your own discretion.