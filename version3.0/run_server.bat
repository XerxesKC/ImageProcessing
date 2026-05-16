@echo off
setlocal

set "APP_URL=http://127.0.0.1:5000"

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found.
    echo.
    echo Please install Python or add it to PATH.
    pause
    exit /b 1
)

echo Starting Image Processing System...
echo Project directory: %CD%
echo Python: python
echo URL: %APP_URL%
echo.
echo Keep this window open while using the system.
echo Press Ctrl+C in this window to stop the server.
echo.

start "" "%APP_URL%"
python app.py

echo.
echo Server stopped.
pause
