@echo off
echo Installing Chart.js for visualization...
cd /d "%~dp0"
call npm install
echo.
echo Chart.js installed successfully!
echo Restart the frontend to see the charts.
pause
