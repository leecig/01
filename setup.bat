@echo off
REM Setup script for Google History Retrieval Tools (Windows)

echo ==========================================
echo Google History Retrieval - Setup
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version 2>NUL
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.7 or higher from python.org
    pause
    exit /b 1
)

echo [OK] Python detected
echo.

REM Check pip
echo Checking pip...
python -m pip --version 2>NUL
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] pip is not installed
    echo Please install pip
    pause
    exit /b 1
)

echo [OK] pip detected
echo.

REM Install dependencies
echo Installing Python dependencies...
python -m pip install -r requirements.txt

if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Dependencies installed successfully
echo.

echo ==========================================
echo [OK] Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo.
echo 1. Quick start (recommended):
echo    python chrome_history_reader.py
echo.
echo 2. For OAuth approach:
echo    - Follow setup instructions in GOOGLE_HISTORY_README.md
echo    - Download client_secret.json from Google Cloud Console
echo    - Run: python google_history_oauth.py
echo.
echo 3. Analyze your history:
echo    python analyze_history.py report
echo.
echo For detailed instructions, see GOOGLE_HISTORY_README.md
echo.

pause
