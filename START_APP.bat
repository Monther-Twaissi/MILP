@echo off
title Supply Chain Optimizer
echo ========================================
echo  Supply Chain Optimizer
echo  Starting Backend and Frontend...
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Starting Backend Server...
start "Backend - Port 8000" cmd /k "cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Frontend Server...
start "Frontend - Port 3000" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo  Application Starting!
echo ========================================
echo.
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:3000
echo  API Docs: http://localhost:8000/docs
echo.
echo  Wait a few seconds, then open:
echo  http://localhost:3000
echo.
echo  Press any key to close this window
echo  (Backend and Frontend will keep running)
echo ========================================
pause >nul
