<p align="center">
  <img src="../logo.png" alt="VBCUA Logo" width="120" height="120"><br>
  <b>Voice-Based Concept Understanding Analyzer (VBCUA)</b><br>
  <i>IEEE Academic Project Report Document</i>
</p>
<hr>

# SECTION 2: Software Requirements Specification (SRS)

## I. System Scope
VBCUA provides a complete SaaS dashboard for students and tutors to evaluate voice explanations against standardized definitions. The system processes raw spoken audio to extract transcripts, vocal delivery features (WPM, pause ratios), and conceptual mastery classifications.

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## II. Functional Requirements
The system must satisfy these core functional boundaries:
* **FR-1: User Authorization & Profile Setup**: Secure JWT-based sign-in and user profile workspace caching.
* **FR-2: Target Concept Selection**: Allow users to browse and select reference concept targets seeded inside the SQLite database.
* **FR-3: Audio Recording/File Upload**: Support drag-and-drop uploads of `.wav` and `.mp3` audio explanations.
* **FR-4: Speech-to-Text Transcription**: Run Whisper ASR models on uploaded files to return text transcripts and character-level confidence scores.
* **FR-5: Acoustic Signal Processing**: Use Librosa to calculate Root Mean Square (RMS) energy, Zero Crossing Rates, active duration, and pause ratios (silence threshold).
* **FR-6: NLP and Sentiment Analysis**: Detect filler word patterns and emotional polarity using NLTK VADER sentiment analyzers.
* **FR-7: Cognitive Scoring Engine**: Calculate a weighted performance score (60% semantic similarity + 40% communication clarity) and output mastery levels (Excellent, Strong, Moderate, Basic, Poor).
* **FR-8: Generative AI Feedback**: Invoke Gemini APIs to generate structured qualitative mentorship reports containing strengths, weaknesses, and improvement steps.
* **FR-9: Automated PDF Export**: Compile evaluation results and charts into high-quality PDF reports using ReportLab.

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## III. Non-Functional Requirements
* **NFR-1: Performance**: Core evaluation pipelines must complete execution within 15 seconds for audio recordings up to 3 minutes long.
* **NFR-2: Accuracy**: Whisper transcription confidence must exceed 85% under normal classroom noise thresholds.
* **NFR-3: Security**: Passwords must be hashed using bcrypt before SQL table entry. All routes must require JWT bearer authorization tokens.
* **NFR-4: Interface Portability**: The Streamlit frontend layout must adapt responsively to standard tablet, laptop, and desktop screen sizes.

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## IV. Use Case Model
Below is the system Use Case specification mapping interactions between actors and the platform.

| Use Case ID | Actor | Description | Pre-conditions | Post-conditions |
| :--- | :--- | :--- | :--- | :--- |
| **UC-1** | Student / User | Register & Log In | Database active | User session token generated |
| **UC-2** | Student / User | Select Target & Upload Audio | Authenticated session | Audio file stored in uploads directory |
| **UC-3** | Core AI Pipeline | Process Speech Analysis | Audio uploaded | NLP, acoustic, and semantic scores stored |
| **UC-4** | Student / User | View Analysis Dashboard | Pipeline complete | Metrics graphs, transcript, and Gemini tabs rendered |
| **UC-5** | Student / User | Download PDF Report | Evaluation completed | PDF compiled and downloaded to local filesystem |
