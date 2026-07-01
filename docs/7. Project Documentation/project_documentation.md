<p align="center">
  <img src="../logo.png" alt="VBCUA Logo" width="120" height="120"><br>
  <b>Voice-Based Concept Understanding Analyzer (VBCUA)</b><br>
  <i>IEEE Academic Project Report Document</i>
</p>
<hr>

# SECTION 7: User Manual & Configuration Guide

## I. Deployment Instructions
VBCUA can be deployed locally using standard virtual environments or via Docker containers.

### A. Local Setup
1. Clone the project workspace.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize reference concept seeds and tables:
   ```bash
   python main.py
   ```
4. Start the Streamlit application interface:
   ```bash
   streamlit run app.py
   ```

### B. Docker Compose Deployment
1. To compile backend and frontend images simultaneously, execute:
   ```bash
   docker-compose up --build
   ```
2. The Streamlit client will be available at `http://localhost:8501`.
3. The FastAPI server backend routes will bind to `http://localhost:8000`.

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## II. Operations Walkthrough
1. **Access workspace**: Enter credentials in the sign-in workspace.
2. **Concept Target Selection**: Choose a concepts target (e.g. "Polymorphism", "Recursion") from the dropdown card.
3. **Drag & Drop Recording**: Drop your voice recording WAV/MP3 file.
4. **Trigger Pipeline**: Click **Execute Speech Evaluation Pipeline** and follow the processing checklist.
5. **View Dashboard**: Read the dynamic KPI cards, review transcription confidence, and study your metrics bar charts.
6. **Gemini AI Coaching tabs**: Toggle between Strengths, Weaknesses, Suggestions, and Encourage tabs to understand improvement gaps.
7. **Download PDF Report**: Click the download button at the top right corner to save a local copy of your ReportLab PDF evaluation sheet.

[Insert VBCUA Dashboard Screenshot Here]

[Insert Evaluation Result Screenshot Here]
