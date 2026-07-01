# Voice-Based Concept Understanding Analyser (VBCUA)

🎙️ **VBCUA** is a production-grade AI-powered web application designed to analyze and evaluate a speaker's conceptual comprehension from vocal responses. The system extracts speech transcripts using Automatic Speech Recognition (ASR), measures semantic alignment against reference target concepts, extracts acoustic parameters, analyzes linguistic delivery characteristics, and generates qualitative feedback reports.

---

## 🛠️ Tech Stack

* **Web UI Frontend**: `Streamlit` with dynamic `Matplotlib` charting.
* **Backend API Gateway**: `FastAPI` powered by `Uvicorn` server and JWT authentication.
* **Speech to Text (ASR)**: `OpenAI Whisper` (configurable size, defaults to `base`).
* **Semantic Embeddings**: `SentenceTransformers` (`all-MiniLM-L6-v2`) for matching and similarity checks.
* **Voice Acoustic Analysis**: `Librosa` and `SoundFile` for features extraction (WPM speaking rate, volume RMS energy, zero-crossing rate, active pauses, silence intervals).
* **NLP & Sentiment Analysis**: `NLTK` and `VADER` polarity parser (for filler words tracking and speaking tones).
* **Scoring Engine**: Customized weighted scoring matrix combining conceptual accuracy with delivery fluency.
* **LLM Qualitative Feedback**: `Google Gemini 1.5 Flash` (via official Python SDK) producing detailed mentorship reports.
* **Report Compiler**: `ReportLab` PDF generator converting visual charts and statistics to offline documents.
* **Database**: `SQLAlchemy` mapping ORM models to an `SQLite` local instance.
* **Security & Crypto**: `bcrypt` password hashing and `PyJWT` access token signing.

---

## 📂 Folder Structure

```text
vbcua/
├── backend/            # Backend FastAPI modules
│   ├── core/           # Configs, logger formats, custom exceptions, and security
│   ├── crud/           # User, audio files metadata, and concept CRUD functions
│   ├── dependencies/   # FastAPI yield database and JWT authentication providers
│   ├── routes/         # Endpoints for auth, concepts, uploads, AI analysis, and reports
│   └── tests/          # Integration verification tests
├── frontend/           # Streamlit UI modules
│   ├── api.py          # Backend HTTP requests wrapper
│   └── plots.py        # Matplotlib visualization generators
├── services/           # AI Pipeline & Business Services
│   ├── audio_features.py # Librosa acoustic parameter processing
│   ├── gemini.py       # Google Gemini LLM mentorship caller
│   ├── nlp.py          # NLTK filler counter and VADER sentiment analyzer
│   ├── pipeline.py     # Master orchestrator coordinator
│   ├── reports.py      # ReportLab PDF compiler
│   ├── scoring.py      # Weighted evaluations score compiler
│   ├── semantic.py     # SentenceTransformers cosine similarity calculator
│   └── transcription.py # OpenAI Whisper speech transcriber
├── uploads/            # Staging folder for audio binary uploads (Git excluded)
├── reports/            # Storage folder for compiled PDF reports (Git excluded)
├── database/           # SQLite databases (Git excluded)
├── .env.example        # Environment configuration template
├── .gitignore          # Git exclusion files mapper
├── app.py              # Streamlit Web App entry point
├── Dockerfile          # Docker image builder config
├── docker-compose.yml  # Multi-service compose launcher
├── LICENSE             # MIT License
├── main.py             # FastAPI backend app entry point
├── requirements.txt    # Application dependencies list
├── setup.sh            # Setup shell script for Linux/macOS
└── setup.bat           # Setup batch script for Windows
```

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have:
- **Python 3.10+**
- **FFmpeg** (Required by Whisper and Librosa for parsing audio files).
  - *macOS*: `brew install ffmpeg`
  - *Ubuntu/Linux*: `sudo apt-get install ffmpeg`
  - *Windows*: Download from ffmpeg.org and add the `bin` folder to your PATH.

### 2. Manual Installation
You can install and run the project manually:
```bash
# 1. Run setup script
# On Windows
setup.bat
# On Linux/macOS
chmod +x setup.sh && ./setup.sh

# 2. Activate virtual environment
# On Windows
call venv\Scripts\activate.bat
# On Linux/macOS
source venv/bin/activate
```

Configure your environment settings:
```bash
# Update the .env file with your Google Gemini Key
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Run Instructions

#### A. Start the FastAPI backend:
```bash
python main.py
```
* Backend interactive documentation loads at: [http://localhost:8000/docs](http://localhost:8000/docs)

#### B. Start the Streamlit UI:
```bash
streamlit run app.py
```
* Streamlit interface opens at: [http://localhost:8501](http://localhost:8501)

---

## 🐳 Docker Deployment

The application is fully containerized and can be launched in one command:
```bash
# Set your Gemini API key in your shell
export GEMINI_API_KEY=your_actual_api_key_here

# Build and start services
docker-compose up --build
```
This automatically boots:
- **VBCUA Backend** on `http://localhost:8000`
- **VBCUA Streamlit UI** on `http://localhost:8501`

---

## 🧪 Integration Verification Tests
To run the full suite audit verification checks:
```bash
# 1. Audit core backend models, auth, and APIs:
python backend/tests/verify_backend.py

# 2. Audit Streamlit visualizations rendering:
python backend/tests/verify_frontend.py

# 3. Audit AI pipeline, scoring, and PDF report compiles:
python backend/tests/verify_reports.py
```
