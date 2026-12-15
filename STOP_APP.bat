@echo off
title Stop Supply Chain Optimizer
echo ========================================
echo  Stopping Supply Chain Optimizer
echo ========================================
echo.

echo Stopping all Python (Backend) processes...
taskkill /F /IM python.exe /T 2>nul
if %errorlevel% equ 0 (
    echo Backend stopped successfully
) else (
    echo No backend processes found
)

echo.
echo Stopping all Node (Frontend) processes...
taskkill /F /IM node.exe /T 2>nul
if %errorlevel% equ 0 (
    echo Frontend stopped successfully
) else (
    echo No frontend processes found
)

echo.
echo ========================================
echo  All services stopped
echo ========================================
echo.
pause
