@echo off
setlocal
title GATE CSE Tracker
cd /d "%~dp0"

where npm >nul 2>&1
if errorlevel 1 (
    echo npm was not found. Install Node.js 18 or newer, then try again.
    pause
    exit /b 1
)

echo Starting the GATE CSE Tracker frontend and backend...
echo Leave this window open while using the app.
echo Press Ctrl+C to stop both services.
echo.
npm run dev

if errorlevel 1 (
    echo.
    echo The app stopped with an error. Check the messages above.
)
pause
