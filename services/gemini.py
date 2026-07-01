import os
import json
from pydantic import BaseModel, Field
import google.generativeai as genai
from backend.core.logging import logger

class GeminiFeedbackSchema(BaseModel):
    strengths: str = Field(..., description="Key strengths identified in the response (content and delivery).")
    weaknesses: str = Field(..., description="Key gaps, incorrect facts, or structural/delivery issues.")
    suggestions: str = Field(..., description="Concrete, actionable improvements for the user.")
    learning_recommendations: str = Field(..., description="Custom learning topics or reading recommendations based on incorrect points.")
    communication_feedback: str = Field(..., description="Analysis of WPM, silence ratio, fillers, and sentiment.")
    executive_summary: str = Field(..., description="A high-level executive summary of the evaluation.")
    motivational_feedback: str = Field(..., description="Encouraging feedback highlighting the learner's potential.")

def generate_gemini_feedback(
    transcript_text: str,
    concept_title: str,
    concept_description: str,
    scores_dict: dict,
    audio_features: dict,
    nlp_features: dict
) -> dict:
    """
    Invokes Google Gemini 1.5 Flash using official SDK to generate qualitative analysis.
    Uses structured output mapping to GeminiFeedbackSchema.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        logger.warning("GEMINI_API_KEY environment variable is not configured. Falling back to metric-based static feedback generator.")
        return generate_fallback_feedback(transcript_text, concept_title, scores_dict, audio_features, nlp_features)
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = f"""
        You are an expert AI Concept Understanding Evaluator.
        Provide a constructive, highly accurate, and motivationally balanced evaluation of a student's verbal explanation of a reference concept.
        
        Strict Rules:
        1. DO NOT HALLUCINATE. Base all feedback strictly on the provided performance metrics, transcript, and concept details.
        2. Keep suggestions actionable.
        
        REFERENCE CONCEPT:
        - Title: {concept_title}
        - Core Definition: {concept_description}
        
        STUDENT EXPLANATION TRANSCRIPT:
        "{transcript_text}"
        
        PERFORMANCE SCORES:
        - Overall Concept Understanding Score: {scores_dict.get('overall_score')}/100
        - Semantic Similarity Score: {scores_dict.get('semantic_score')}/100
        - Fluency Delivery Score: {scores_dict.get('fluency_score')}/100
        - Understanding Classification: {scores_dict.get('understanding_level')}
        
        VOICE DELIVERY METRICS:
        - Duration: {audio_features.get('duration'):.2f} seconds
        - Speaking Rate (WPM): {audio_features.get('speaking_rate'):.1f} words per minute
        - Pause Ratio: {audio_features.get('pause_ratio', 0.0) * 100:.1f}% silence duration
        - Filler Words Map: {json.dumps(nlp_features.get('words_map'))}
        - Sentiment Expressed: {nlp_features.get('sentiment', {}).get('sentiment_label')}
        
        Please format your output strictly as a JSON matching the requested schema.
        """
        
        logger.info("Requesting structured qualitative feedback from Gemini 1.5 Flash...")
        response = model.generate_content(
            prompt,
            generation_config={
                "response_mime_type": "application/json",
                "response_schema": GeminiFeedbackSchema,
                "temperature": 0.2
            }
        )
        
        feedback_json = json.loads(response.text)
        logger.info("Successfully received Gemini feedback response.")
        return feedback_json
        
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}. Falling back to metric-based generator.")
        return generate_fallback_feedback(transcript_text, concept_title, scores_dict, audio_features, nlp_features)

def generate_fallback_feedback(
    transcript_text: str,
    concept_title: str,
    scores_dict: dict,
    audio_features: dict,
    nlp_features: dict
) -> dict:
    """Fallback feedback generator to ensure system robustness when API key is missing or calls fail."""
    understanding = scores_dict.get("understanding_level", "Moderate")
    wpm = audio_features.get("speaking_rate", 0.0)
    filler_count = nlp_features.get("filler_count", 0)
    sentiment = nlp_features.get("sentiment", {}).get("sentiment_label", "neutral")
    
    # Simple static mapping
    strengths = f"You demonstrated a {understanding.lower()} grasp of the '{concept_title}' topic. "
    if wpm >= 100 and wpm <= 150:
        strengths += "Your speaking rate (WPM) is in the optimal range of 100-150 words per minute."
    else:
        strengths += "You attempted to convey your ideas verbally."
        
    weaknesses = ""
    if scores_dict.get("semantic_score", 0.0) < 60:
        weaknesses += f"Your explanation deviated from the standard definition of '{concept_title}'. "
    if filler_count > 5:
        weaknesses += f"You used {filler_count} filler words during your speech, which slightly disrupted the flow. "
    if weaknesses == "":
        weaknesses = "No major gaps were detected in your conceptual summary."
        
    suggestions = "Review the core definition and structure your explanation with bullet points before speaking. "
    if filler_count > 5:
        suggestions += "Focus on minimizing filler expressions by taking small breaths during pauses."
        
    learning_recommendations = f"Read the official reference textbook modules on '{concept_title}' and research its key application domains."
    
    communication_feedback = f"Speaking Speed: {wpm:.1f} WPM. Pause Ratio: {audio_features.get('pause_ratio', 0.0) * 100:.1f}%. Sentiment: {sentiment}."
    
    executive_summary = f"Student explanation evaluation for '{concept_title}'. Overall Score: {scores_dict.get('overall_score')}/100. Classification: {understanding}."
    
    motivational_feedback = "Great effort! Keep practicing your verbal summaries to reinforce your theoretical knowledge."
    
    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "learning_recommendations": learning_recommendations,
        "communication_feedback": communication_feedback,
        "executive_summary": executive_summary,
        "motivational_feedback": motivational_feedback
    }
