<p align="center">
  <img src="../logo.png" alt="VBCUA Logo" width="120" height="120"><br>
  <b>Voice-Based Concept Understanding Analyzer (VBCUA)</b><br>
  <i>IEEE Academic Project Report Document</i>
</p>
<hr>

# SECTION 4: Project Planning and Management Report

## I. Development Methodology
VBCUA was designed, implemented, and tested following the **Agile Scrum framework**, enabling iterative enhancements to both the Streamlit UI and the core FastAPI ML pipeline. The lifecycle was divided into three primary sprints:
1. **Sprint 1 (Architecture & Models)**: Database design, user authorization, and Whisper/SentenceTransformer integrations.
2. **Sprint 2 (Pipeline & Reports)**: Librosa acoustic analytics, PDF ReportLab compiler, and FastAPI router configuration.
3. **Sprint 3 (UI Redesign & Testing)**: Overhaul Streamlit styles, design SaaS layout structures, and write automated integration tests.

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## II. Work Breakdown Structure (WBS)
The project breakdown outlines milestone targets:

| WBS Code | Tasks Description | Duration | Status |
| :--- | :--- | :--- | :--- |
| **WBS-1.0** | **Requirements & Feasibility Analysis** | 3 Days | Completed |
| WBS-1.1 | Complete SRS document drafting | 1 Day | Completed |
| WBS-1.2 | Execute feasibility metrics audits | 2 Days | Completed |
| **WBS-2.0** | **Backend & Database Construction** | 5 Days | Completed |
| WBS-2.1 | Configure SQLite schemas & models | 2 Days | Completed |
| WBS-2.2 | Design FastAPI JWT auth routers | 3 Days | Completed |
| **WBS-3.0** | **AI Pipeline & Digital Signal Processing** | 7 Days | Completed |
| WBS-3.1 | Implement Whisper speech transcription | 2 Days | Completed |
| WBS-3.2 | Configure Librosa pause ratio algorithms | 3 Days | Completed |
| WBS-3.3 | Configure SentenceTransformer cosine matcher | 2 Days | Completed |
| **WBS-4.0** | **UI/UX Design & PDF Compilation** | 6 Days | Completed |
| WBS-4.1 | Redesign Streamlit client to premium SaaS | 3 Days | Completed |
| WBS-4.2 | Configure ReportLab automated templates | 3 Days | Completed |

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## III. Risk Management Matrix

| Risk Identified | Probability | Severity | Mitigation Plan |
| :--- | :--- | :--- | :--- |
| **R-1: ML Model latency** | Moderate | High | Pre-load Whisper and SentenceTransformer models in memory at FastAPI server startup instead of initializing on request. |
| **R-2: DB schema lock issues** | Low | Moderate | Implement SQLAlchemy scoped session contexts to prevent connection leaks during pipeline database commits. |
| **R-3: Gemini API Key expiration** | Moderate | High | Provide a local metric-based fallback report generator to ensure the pipeline continues operating if external API connections drop. |
