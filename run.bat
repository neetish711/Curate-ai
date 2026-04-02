@echo off
REM CurateAI Launcher Script for Windows

echo.
echo ========================================
echo   CurateAI - AI Shopping Assistant
echo ========================================
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv\" (
    echo [*] Creating virtual environment...
    "C:\Program Files\Python311\python.exe" -m venv venv
)

REM Activate virtual environment
echo [*] Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
echo [*] Installing/verifying dependencies...
python -m pip install -q -r requirements.txt

REM Run the app
echo.
echo [✓] Starting CurateAI...
echo.
echo 🚀 App will open at http://localhost:8501
echo.
streamlit run app.py

pause
