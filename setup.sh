#!/bin/bash

# VBCUA Setup Script for Linux / macOS
echo "=== VOICE-BASED CONCEPT UNDERSTANDING ANALYSER (VBCUA) SETUP ==="

# 1. Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed. Please install Python 3.10+ and try again."
    exit 1
fi

# 2. Check FFmpeg installation (Required by Whisper/Librosa)
if ! command -v ffmpeg &> /dev/null; then
    echo "[WARNING] FFmpeg was not detected on your system PATH."
    echo "          FFmpeg is required for OpenAI Whisper transcription and Librosa feature extraction."
    echo "          Please install FFmpeg using your package manager (e.g., 'brew install ffmpeg' or 'apt-get install ffmpeg')."
fi

# 3. Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment 'venv'..."
    python3 -m venv venv
fi

# 4. Activate virtual environment
source venv/bin/activate

# 5. Upgrade pip and install dependencies
echo "Installing python packages from requirements.txt..."
pip install --upgrade pip
pip install -r requirements.txt

# 6. Copy environment template if .env does not exist
if [ ! -f ".env" ]; then
    echo "Creating .env configuration file from template..."
    cp .env.example .env
    echo "[INFO] Remember to configure your GEMINI_API_KEY inside the .env file!"
fi

# 7. Print launch instructions
echo "--------------------------------------------------------"
echo "Setup Completed Successfully!"
echo "--------------------------------------------------------"
echo "To run the application:"
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo "2. Start the FastAPI backend server (runs on port 8000):"
echo "   python main.py"
echo "3. Start the Streamlit frontend client (runs on port 8501):"
echo "   streamlit run app.py"
echo "--------------------------------------------------------"
