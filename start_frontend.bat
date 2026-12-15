@echo off
echo Starting Supply Chain Optimizer Frontend...
echo.
cd /d "%~dp0frontend"
call npm run dev
pause
