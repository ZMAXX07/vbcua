<p align="center">
  <img src="../logo.png" alt="VBCUA Logo" width="120" height="120"><br>
  <b>Voice-Based Concept Understanding Analyzer (VBCUA)</b><br>
  <i>IEEE Academic Project Report Document</i>
</p>
<hr>

# SECTION 5: Project Development & Source Code Structure

## I. Folder and Core Module Layout
The source code layout is separated into functional packages to ensure clean modularity and clean packaging:
* `backend/`: Core FastAPI routers, routes (`ai.py`, `concepts.py`, `users.py`, `reports.py`), models (`models.py`), and configuration variables.
* `services/`: AI implementation modules:
  - `transcription.py`: Manages OpenAI Whisper core models execution.
  - `audio_features.py`: Uses Librosa to track durations, WPM, and silence pause ratios.
  - `nlp.py`: Detects filler words via regex and computes emotional VADER score polarities.
  - `semantic.py`: Executes SentenceTransformer checks to evaluate topic completeness.
  - `gemini.py`: Assembles structured mentorship reports via prompt templates.
  - `reports.py`: Renders visual ReportLab PDF report templates.
* `frontend/`: Streamlit styling resources and api HTTP clients (`api.py`, `plots.py`).
* `app.py`: Main Streamlit page routes.
* `main.py`: Main FastAPI server entry point.

<div style="page-break-after: always;"></div>

<div style="display: flex; justify-content: space-between; align-items: center; font-size: 10px; color: #64748B; border-bottom: 1px solid #E2E8F0; padding-bottom: 5px; margin-bottom: 20px;">
  <span>Voice-Based Concept Understanding Analyzer (VBCUA) - System Documentation</span>
  <img src="../logo.png" alt="VBCUA Logo" width="25" height="25">
</div>

## II. Code Snippet References
### A. In-Memory ML Model Warmup (`main.py`)
To prevent runtime request latency, Whisper and SentenceTransformer objects are warmed up at application startup:
```python
@app.on_event("startup")
def startup_event():
    # Warmup and cache ML pipelines in server memory
    from services.transcription import get_whisper_model
    from services.semantic import get_sentence_transformer
    get_whisper_model()
    get_sentence_transformer()
```

### B. Dynamic Matplotlib Theme Customization (`frontend/plots.py`)
Charts are styled dynamically using standard RGB values for visual premium clean styling:
```python
def plot_score_chart(scores):
    fig, ax = plt.subplots(figsize=(6, 3.5))
    categories = ['Overall', 'Delivery', 'Semantic', 'Fluency', 'Pauses']
    values = [scores[c] for c in ['overall_score', 'communication_score', 'semantic_score', 'fluency_score', 'pause_score']]
    colors = ['#4f46e5', '#3b82f6', '#10b981', '#f59e0b', '#ef4444']
    
    ax.barh(categories, values, color=colors, height=0.55)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    # Renders rounded clean visual borders
    return fig
```
