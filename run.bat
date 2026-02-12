@echo off
REM Command Assistant - Windows Startup Script
REM ============================================

echo.
echo ========================================
echo Command Assistant - Startup
echo ========================================
echo.

REM Check Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error creating virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error activating virtual environment
    pause
    exit /b 1
)

REM Install/upgrade requirements
echo.
echo Installing dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    pause
    exit /b 1
)

REM Check Ollama
echo.
echo Checking Ollama...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo.
    echo WARNING: Ollama is not running!
    echo.
    echo Please:
    echo 1. Open Ollama from Start Menu or Application Folder
    echo 2. Wait for it to load (check system tray)
    echo 3. Run this script again
    echo.
    echo Or run in PowerShell as admin:
    echo   ollama serve
    echo.
    pause
    exit /b 1
) else (
    echo ✓ Ollama is running
)

REM Check model
echo.
echo Checking Qwen 2.5 model...
for /f "tokens=*" %%A in ('ollama list ^| find "qwen2.5"') do (
    echo ✓ Qwen 2.5 model found
    goto :model_ok
)

echo.
echo WARNING: Qwen 2.5 model not found!
echo.
echo Downloading model (this will take 5-10 minutes)...
echo.
call ollama pull qwen2.5:14b
if errorlevel 1 (
    echo Error downloading model
    pause
    exit /b 1
)

:model_ok
REM Start the application
echo.
echo ========================================
echo Starting Command Assistant...
echo ========================================
echo.
echo Access the web interface at:
echo   http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py
