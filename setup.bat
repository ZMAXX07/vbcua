@echo off
rem VBCUA Setup Script for Windows
echo ============================================================
echo === VOICE-BASED CONCEPT UNDERSTANDING ANALYSER (VBCUA) ===
echo ============================================================

rem 1. Check Python installation
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not detected on your system. Please install Python 3.10+ and add it to PATH.
    pause
    exit /b 1
)

rem 2. Check FFmpeg installation
where ffmpeg >nul 2>nul
if %errorlevel% neq 0 (
    echo [WARNING] FFmpeg was not detected on your system PATH.
    echo           FFmpeg is required for OpenAI Whisper transcription and Librosa feature extraction.
    echo           Please install FFmpeg and append its bin/ folder to your User Environment Variables.
)

rem 3. Create virtual environment if it doesn't exist
if not exist venv (
    echo Creating virtual environment 'venv'...
    python -m venv venv
)

rem 4. Activate virtual environment and install dependencies
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Upgrading pip and installing packages...
python -m pip install --upgrade pip
pip install -r requirements.txt

rem 5. Copy environment template if .env does not exist
if not exist .env (
    echo Creating .env configuration file from template...
    copy .env.example .env
    echo [INFO] Remember to configure your GEMINI_API_KEY inside the .env file!
)

echo ============================================================
echo Setup Completed Successfully!
echo ============================================================
echo To run the application:
echo 1. Activate the environment:
echo    call venv\Scripts\activate.bat
echo 2. Start the FastAPI backend server (runs on port 8000):
echo    python main.py
echo 3. Start the Streamlit frontend client (runs on port 8501):
echo    streamlit run app.py
echo ============================================================
pause
