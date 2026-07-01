import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Add project base directory to python path
base_dir = Path(__file__).resolve().parents[2]
sys.path.append(str(base_dir))

def run_ai_checks():
    print("=== VBCUA AI PROCESSING ENGINE INTEGRATION CHECKS ===")
    
    # 1. Test Imports of all AI Services
    try:
        from services.transcription import transcribe_audio
        from services.semantic import calculate_similarity
        from services.audio_features import extract_audio_features
        from services.nlp import analyze_nlp
        from services.scoring import calculate_evaluation_scores
        from services.gemini import generate_gemini_feedback
        from services.pipeline import run_ai_pipeline
        print("[PASS] All AI service modules imported successfully.")
    except Exception as e:
        print(f"[FAIL] AI service imports failed: {e}")
        sys.exit(1)
        
    # 2. Verify Database Schema columns & new tables
    try:
        from backend.database import SessionLocal, init_db, engine
        from sqlalchemy import inspect
        
        # Ensure all tables are created
        init_db()
        
        inspector = inspect(engine)
        
        # Check sentiments table exists
        assert "sentiments" in inspector.get_table_names(), "sentiments table missing"
        # Check gemini_feedbacks table exists
        assert "gemini_feedbacks" in inspector.get_table_names(), "gemini_feedbacks table missing"
        
        # Check new columns in audio_features
        audio_cols = [c["name"] for c in inspector.get_columns("audio_features")]
        assert "rms_energy" in audio_cols, "rms_energy column missing in audio_features"
        assert "speaking_rate" in audio_cols, "speaking_rate column missing in audio_features"
        
        # Check new columns in filler_word_stats
        filler_cols = [c["name"] for c in inspector.get_columns("filler_word_stats")]
        assert "filler_ratio" in filler_cols, "filler_ratio column missing in filler_word_stats"
        assert "fluency_score" in filler_cols, "fluency_score column missing in filler_word_stats"
        
        # Check new columns in evaluation_results
        eval_cols = [c["name"] for c in inspector.get_columns("evaluation_results")]
        assert "overall_score" in eval_cols, "overall_score column missing in evaluation_results"
        assert "understanding_level" in eval_cols, "understanding_level column missing in evaluation_results"
        
        print("[PASS] SQLite database schemas verified successfully (new tables and columns exist).")
    except Exception as e:
        print(f"[FAIL] Database schema validation failed: {e}")
        sys.exit(1)
        
    # 3. Test NLP Analysis & scoring with dry data
    try:
        sample_text = "Um, well, like, actually cloud computing is basically the delivery of computing services over the internet."
        nlp_result = analyze_nlp(sample_text)
        
        # Check filler count
        assert nlp_result["filler_count"] > 0, "Filler word detection failed"
        assert nlp_result["fluency_score"] < 100.0, "Fluency calculation failed"
        assert "sentiment" in nlp_result, "Sentiment result missing"
        
        # Test semantic similarity dry run
        sim_result = calculate_similarity("Cloud computing represents storage, databases, networking, and software.", "Delivery of computing services over the internet.")
        assert sim_result["similarity_percentage"] > 0.0, "Semantic similarity calculation failed"
        
        # Test weighted scoring calculations
        scores = calculate_evaluation_scores(
            semantic_similarity_percentage=sim_result["similarity_percentage"],
            fluency_score=nlp_result["fluency_score"],
            pause_ratio=0.15,
            rms_energy=0.045,
            filler_ratio=nlp_result["filler_ratio"],
            sentiment_compound=nlp_result["sentiment"]["compound"]
        )
        assert scores["overall_score"] > 0, "Overall score calculation failed"
        assert scores["communication_score"] > 0, "Communication score calculation failed"
        assert scores["understanding_level"] in ["Excellent", "Strong", "Moderate", "Basic", "Poor"], "Understanding level mapping failed"
        
        print("[PASS] NLP, semantic similarity, and scoring engine calculations verified.")
    except Exception as e:
        print(f"[FAIL] AI analysis logic validation failed: {e}")
        sys.exit(1)
        
    # 4. Test FastAPI client and route registration
    try:
        from main import app
        client = TestClient(app)
        
        # Verify root endpoint
        response = client.get("/")
        assert response.status_code == 200, "Root endpoint unreachable"
        assert "version" in response.json(), "Root endpoint payload mismatch"
        
        # Verify docs endpoint (shows all routes are valid)
        docs_response = client.get("/openapi.json")
        assert docs_response.status_code == 200, "OpenAPI route compilation failed"
        paths = docs_response.json()["paths"]
        
        # Verify all routes exist
        assert "/api/v1/ai/transcribe" in paths, "STT route missing"
        assert "/api/v1/ai/analyze" in paths, "Analyze route missing"
        assert "/api/v1/ai/evaluate" in paths, "Evaluate route missing"
        assert "/api/v1/ai/feedback" in paths, "Feedback route missing"
        assert "/api/v1/ai/history" in paths, "History route missing"
        
        print("[PASS] FastAPI app initialized and AI routes registered successfully.")
    except Exception as e:
        print(f"[FAIL] FastAPI app test validation failed: {e}")
        sys.exit(1)
        
    print("====================================================")
    print("ALL AI PROCESSING ENGINE INTEGRATIONS PASSED!")
    print("====================================================")

if __name__ == "__main__":
    run_ai_checks()
