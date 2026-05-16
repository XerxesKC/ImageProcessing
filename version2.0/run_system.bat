@echo off
setlocal

cd /d "%~dp0"

set "APP_URL=http://127.0.0.1:5000"

echo Starting Image Processing System...
echo Project directory: %cd%
echo Python: python
echo URL: %APP_URL%
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python was not found.
  echo Please install Python or add it to PATH.
  echo.
  pause
  exit /b 1
)

if not exist "app.py" (
  echo ERROR: app.py was not found in this directory.
  echo Current directory: %cd%
  echo.
  pause
  exit /b 1
)

start "" "%APP_URL%"

echo Flask is starting. Keep this window open while using the system.
echo Press Ctrl+C in this window to stop the service.
echo.

python app.py

echo.
echo The service has stopped.
pause
