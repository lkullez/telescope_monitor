@echo off
REM Smart Telescope Position Monitor - NINA Post-Session Safety Check
REM This script runs a single safety check of telescope position after imaging
REM 
REM CONFIGURATION REQUIRED:
REM 1. Update the camera IP, username, and password below
REM 2. Ensure Python virtual environment path is correct
REM 3. Test the script before using in production

echo ========================================
echo NINA Post-Session Telescope Safety Check
echo ========================================
echo Starting telescope position verification...
echo.

REM Change to the telescope monitor directory
REM UPDATE THIS PATH to match your installation directory
cd /d "C:\telescope-monitor"

REM Activate the Python virtual environment
REM UPDATE THIS PATH if your venv is in a different location
call venv\Scripts\activate.bat

REM Check if activation was successful
if %ERRORLEVEL% neq 0 (
    echo ERROR: Failed to activate Python virtual environment
    echo Please check the venv path in this script
    pause
    exit /b 1
)

echo Python environment activated successfully
echo.

REM Run single telescope position check
REM UPDATE THESE VALUES with your camera details:
REM --camera-ip: Your Tapo C200 camera IP address
REM --username: Camera username (usually 'admin')
REM --password: Camera password

python telescope_monitor.py ^
  --camera-ip 192.168.1.102 ^
  --username tlocamhigh ^
  --password lkj123 ^
  --single-check

REM Capture the exit code from the Python script
set TELESCOPE_CHECK_RESULT=%ERRORLEVEL%

echo.
echo ========================================

REM Interpret results and provide clear feedback
if %TELESCOPE_CHECK_RESULT% equ 0 (
    echo ✓ TELESCOPE POSITION SAFE
    echo All markers detected in safe zones
    echo Observatory roof can be closed safely
) else (
    echo ✗ TELESCOPE POSITION UNSAFE
    echo WARNING: Telescope may not be in safe position
    echo DO NOT close observatory roof
    echo Please check telescope position manually
)

echo ========================================
echo.

REM Optional: Open the snapshot folder to view the captured image
REM Uncomment the next line if you want to automatically view the results
REM start explorer "snapshots"

REM Keep window open for manual review
echo Press any key to continue...
pause > nul

REM Deactivate virtual environment
deactivate

REM Exit with the same code as the Python script for automation purposes
exit /b %TELESCOPE_CHECK_RESULT%