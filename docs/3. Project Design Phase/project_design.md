<p align="center">
  <img src="../logo.png" alt="VBCUA Logo" width="120" height="120"><br>
  <b>Voice-Based Concept Understanding Analyzer (VBCUA)</b><br>
  <i>IEEE Academic Project Report Document</i>
</p>
<hr>

# SECTION 3: System Design & Architecture Document (SAD)

## I. High-Level System Architecture
VBCUA adopts a decoupled client-server architecture model to separate interface styling from high-performance AI modeling tasks:
- **Streamlit Frontend Client**: Renders the modern SaaS dark-slate dashboard layouts, handles token state management, draws Matplotlib charts, and manages PDF download links.
- **FastAPI Core Server**: Implements endpoints for authentication, concept seeds, and file uploads, and coordinates the pipeline.
- **SQLite Storage**: Stores database objects for Users, Reference Concepts, Transcripts, Acoustic Features, NLP Results, and Reports.

[Insert System Architecture Diagram Here]

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## II. Database Schema & ER Design
The database structure is normalized into a relational layout:

[Insert ER Diagram Here]

### A. Users Table (`users`)
* `id`: Integer (Primary Key)
* `username`: String (Unique, Indexed)
* `email`: String (Unique)
* `hashed_password`: String

### B. Reference Concepts Table (`reference_concepts`)
* `id`: Integer (Primary Key)
* `title`: String (Unique)
* `description`: Text
* `keywords`: String

### C. Evaluation Results Table (`evaluation_results`)
* `id`: Integer (Primary Key)
* `transcript_id`: Integer (Foreign Key -> `transcripts.id`)
* `reference_concept_id`: Integer (Foreign Key -> `reference_concepts.id`)
* `completeness_score`: Float
* `accuracy_score`: Float
* `coherence_score`: Float
* `overall_score`: Float
* `communication_score`: Float
* `understanding_level`: String
* `feedback`: Text

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## III. Data Flow Diagram (DFD)
### A. Level 0 DFD (Context Diagram)
The user transmits audio files and target concepts to the system boundaries. The VBCUA core processes the inputs and returns visual dashboards and ReportLab PDF documents back to the user.

[Insert Data Flow Diagram Here]

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## IV. API Endpoint Specifications
The FastAPI router exposes standard endpoints:

| Endpoint | HTTP Method | Description | JWT Auth Required |
| :--- | :--- | :--- | :--- |
| `/api/v1/auth/register` | POST | Register new profile account | No |
| `/api/v1/auth/login` | POST | Authenticate credentials & return JWT | No |
| `/api/v1/concepts/` | GET | List reference target concepts | Yes |
| `/api/v1/audio/upload` | POST | Upload audio explanation recording | Yes |
| `/api/v1/ai/evaluate` | POST | Execute core AI pipeline for uploaded audio | Yes |
| `/api/v1/reports/download/{id}` | GET | Download report PDF document bytes | Yes |

[Insert API Flow Diagram Here]

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## V. AI Pipeline Architecture
1. **ASR Stage**: Raw WAV audio signal is processed by OpenAI Whisper, outputting a transcription string and token probabilities.
2. **DSP Stage**: Librosa extracts active signal thresholds, calculating pause ratios and word per minute rates.
3. **NLP Stage**: NLTK VADER performs sentiment token checks. Custom regex counts filler word frequencies.
4. **Semantic Alignment Stage**: SentenceTransformers maps the explanation transcript against reference target fields, generating semantic cosine similarity matrices.
5. **Generative Feedback Stage**: The system queries Gemini with contextual system prompts to receive a formatted qualitative report.

[Insert AI Pipeline Flow Diagram Here]
