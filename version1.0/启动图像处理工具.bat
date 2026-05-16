@echo off
chcp 65001 >nul
title Image Processing Tool
cd /d "%~dp0"

set "PORT=8765"

echo Starting Image Processing Tool...
echo Project directory: %CD%
echo URL: http://localhost:%PORT%
echo.
echo Keep this window open while using the tool.
echo Close this window or press Ctrl+C to stop the server.
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Please install Python or add it to PATH.
  pause
  exit /b 1
)

start "" "http://localhost:%PORT%/"
python -m http.server %PORT%

echo.
echo Server stopped.
pause
