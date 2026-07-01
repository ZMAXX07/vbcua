import streamlit as st
from frontend import api

def load_history_item_to_state(item, token):
    """Fetches Gemini feedback and compiles the evaluation payload into the workspace session state."""
    with st.spinner("Fetching historical metrics data..."):
        try:
            gemini_data = api.get_gemini_feedback(item["id"], token)
        except Exception:
            gemini_data = {
                "executive_summary": "No feedback generated.",
                "strengths": "N/A", 
                "weaknesses": "N/A", 
                "suggestions": "N/A",
                "learning_recommendations": "N/A", 
                "communication_feedback": "N/A",
                "motivational_feedback": "N/A"
            }
        
        # Build evaluation result structure for the UI dashboard mapping
        res_dict = {
            "transcript_id": item.get("transcript_id"),
            "transcript": item.get("feedback", "Transcript preview loaded from index."),
            "language": "en",
            "confidence": 1.0,
            "transcription_time": 0.0,
            "features": {
                "duration": 0.0,
                "rms_energy": 0.0,
                "zero_crossing_rate": 0.0,
                "pause_ratio": item.get("coherence_score", 0.0) / 100.0,
                "speaking_rate": 0.0
            },
            "nlp": {
                "filler_count": 0,
                "filler_ratio": 0.0,
                "fluency_score": item.get("accuracy_score", 0.0),
                "words_map": {},
                "sentiment_label": "neutral",
                "sentiment_scores": {
                    "positive": 0.0,
                    "neutral": 1.0,
                    "negative": 0.0,
                    "compound": 0.0
                }
            },
            "scoring": {
                "overall_score": item["overall_score"],
                "communication_score": item["communication_score"],
                "understanding_level": item["understanding_level"]
            },
            "feedback": gemini_data,
            "report_id": item["id"]
        }
        st.session_state.eval_result = res_dict
        st.toast("📊 Loaded evaluation details into workspace!", icon="✅")
