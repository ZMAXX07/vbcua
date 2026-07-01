import os
import sys
import wave
import struct
import shutil
import json
from datetime import datetime, timezone
from pathlib import Path
from fastapi.testclient import TestClient

# Add project base directory to python path
base_dir = Path(__file__).resolve().parents[2]
sys.path.append(str(base_dir))

def create_dummy_wav(path: str, duration: float = 1.5):
    """Generates a real, 1.5-second silent mono WAV file for acoustic testing."""
    sample_rate = 16000
    num_samples = int(duration * sample_rate)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        # Write silence frames (zeros)
        for _ in range(num_samples):
            w.writeframes(struct.pack('<h', 0))

def run_end_to_end_audit():
    print("====================================================")
    print("=== VBCUA MASTER END-TO-END PIPELINE AUDIT ===")
    print("====================================================")
    
    # Setup directories
    temp_wav_path = str(base_dir / "verify_temp_speech.wav")
    create_dummy_wav(temp_wav_path)
    
    # 1. Verification of module imports
    try:
        from main import app
        from backend.database import SessionLocal, init_db, engine
        from backend import models, schemas
        from services.transcription import transcribe_audio
        from services.semantic import calculate_similarity
        from services.audio_features import extract_audio_features
        from services.nlp import analyze_nlp
        from services.scoring import calculate_evaluation_scores
        from services.gemini import generate_gemini_feedback
        from services.reports import generate_pdf_report
        from services.pipeline import run_ai_pipeline
        print("[PASS] 1. All service and architecture modules imported successfully.")
    except Exception as e:
        print(f"[FAIL] 1. Import check failed: {e}")
        if os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
        sys.exit(1)

    # 2. Database schemas setup and tables mapping verification
    try:
        from sqlalchemy import inspect
        init_db()
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        required_tables = [
            "users", "sessions", "audio_files", "reference_concepts", 
            "transcripts", "audio_features", "filler_word_stats", 
            "sentiments", "evaluation_results", "semantic_similarities", 
            "gemini_feedbacks", "reports"
        ]
        
        for table in required_tables:
            assert table in tables, f"Required table '{table}' is missing in SQLite schema"
            
        print(f"[PASS] 2. SQLite Database schemas checked. All {len(required_tables)} tables exist.")
    except Exception as e:
        print(f"[FAIL] 2. Schema check failed: {e}")
        if os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
        sys.exit(1)

    # 3. Running automated mock pipeline execution
    db = SessionLocal()
    try:
        from backend.core.security import hash_password
        
        # A. Create User and Concept
        test_uid = f"audit_{os.urandom(3).hex()}"
        user = models.User(username=test_uid, email=f"{test_uid}@test.com", hashed_password=hash_password("testpwd"))
        db.add(user)
        db.commit()
        db.refresh(user)
        
        concept = models.ReferenceConcept(
            title=f"Audit Concept {test_uid}", 
            description="Supervised learning focuses on input-output mapping using labeled dataset.",
            keywords="labeled,supervised,target,predict"
        )
        db.add(concept)
        db.commit()
        db.refresh(concept)
        
        # B. Save Audio Metadata
        audio = models.AudioFile(
            user_id=user.id,
            filename="verify_temp_speech.wav",
            file_path=temp_wav_path,
            duration=1.5,
            file_size=os.path.getsize(temp_wav_path),
            format="wav"
        )
        db.add(audio)
        db.commit()
        db.refresh(audio)
        
        print("[PASS] 3a. Mock database records initialized.")
        
        # C. Run STT Transcription on the actual dummy WAV file
        stt = transcribe_audio(audio.file_path)
        assert "text" in stt, "Whisper return text missing"
        # Since it's silence, text is likely empty, which is a valid transcription result!
        
        # D. Run Audio Feature Extraction
        # Pass a dummy text to simulate speaking WPM
        features = extract_audio_features(audio.file_path, "Supervised machine learning model makes predictions.")
        assert features["rms_energy"] >= 0.0, "RMS extraction failed"
        assert features["speaking_rate"] >= 0.0, "WPM extraction failed"
        
        # E. Run NLP analysis
        nlp = analyze_nlp("Supervised machine learning model makes predictions. Like, actually.")
        assert nlp["filler_count"] == 2, "Filler words count mismatch"
        assert "sentiment" in nlp, "Sentiment score missing"
        
        # F. Run Semantic similarity
        sim = calculate_similarity("Supervised machine learning matches training data.", concept.description)
        assert sim["similarity_percentage"] >= 0.0, "Semantic match failed"
        
        # G. Scoring engine
        scores = calculate_evaluation_scores(
            semantic_similarity_percentage=sim["similarity_percentage"],
            fluency_score=nlp["fluency_score"],
            pause_ratio=features["pause_ratio"],
            rms_energy=features["rms_energy"],
            filler_ratio=nlp["filler_ratio"],
            sentiment_compound=nlp["sentiment"]["compound"]
        )
        assert "overall_score" in scores, "Overall score missing"
        
        # H. Gemini Feedback Fallback
        gemini = generate_gemini_feedback(
            transcript_text="Supervised machine learning matches training data.",
            concept_title=concept.title,
            concept_description=concept.description,
            scores_dict=scores,
            audio_features=features,
            nlp_features=nlp
        )
        assert "executive_summary" in gemini, "Feedback summary missing"
        
        print("[PASS] 3b. AI Pipeline processing (ASR, features, similarity, scoring, Gemini feedback) validated successfully.")
        
        # I. Build database evaluations results to test PDF Report compiler
        db_transcript = models.Transcript(audio_file_id=audio.id, text="Supervised machine learning.", language="en", confidence=0.95, transcription_time=1.0)
        db.add(db_transcript)
        db.commit()
        
        db_features = models.AudioFeature(audio_file_id=audio.id, duration=1.5, rms_energy=0.01, zero_crossing_rate=0.05, pause_ratio=0.1, silence_duration=0.15, speaking_rate=120.0)
        db.add(db_features)
        
        db_filler = models.FillerWordStats(transcript_id=db_transcript.id, count=0, filler_ratio=0.0, fluency_score=100.0)
        db.add(db_filler)
        
        db_sentiment = models.Sentiment(transcript_id=db_transcript.id, positive=1.0, neutral=0.0, negative=0.0, compound=0.8, sentiment_label="positive")
        db.add(db_sentiment)
        
        db_eval = models.EvaluationResult(
            transcript_id=db_transcript.id, reference_concept_id=concept.id, completeness_score=80.0, accuracy_score=90.0, coherence_score=85.0,
            overall_score=83.5, communication_score=88.0, understanding_level="Strong", feedback="Excellent explanation details."
        )
        db.add(db_eval)
        db.commit()
        db.refresh(db_eval)
        
        db_gemini = models.GeminiFeedback(
            evaluation_result_id=db_eval.id,
            strengths=gemini["strengths"], weaknesses=gemini["weaknesses"], suggestions=gemini["suggestions"],
            learning_recommendations=gemini["learning_recommendations"], communication_feedback=gemini["communication_feedback"],
            executive_summary=gemini["executive_summary"], motivational_feedback=gemini["motivational_feedback"]
        )
        db.add(db_gemini)
        
        db_similarity = models.SemanticSimilarity(evaluation_result_id=db_eval.id, similarity_score=sim["similarity_score"], embeddings_model="all-MiniLM-L6-v2")
        db.add(db_similarity)
        db.commit()
        
        # Compile ReportLab PDF Report
        report = generate_pdf_report(db, db_eval.id)
        assert os.path.exists(report.file_path), "PDF report file does not exist on disk"
        print(f"[PASS] 3c. ReportLab PDF compiled automatically. Path: {report.file_path}")
        
        # Cleanup mock records
        db.delete(report)
        db.delete(db_similarity)
        db.delete(db_gemini)
        db.delete(db_eval)
        db.delete(db_sentiment)
        db.delete(db_filler)
        db.delete(db_features)
        db.delete(db_transcript)
        db.delete(audio)
        db.delete(concept)
        # Session cleanup
        session = db.query(models.Session).filter(models.Session.id == report.session_id).first()
        if session:
            db.delete(session)
        db.delete(user)
        db.commit()
        
        # Delete generated PDF report
        if os.path.exists(report.file_path):
            os.remove(report.file_path)
            
        print("[PASS] 3d. Automated pipeline and test records cleanup successful.")
    except Exception as e:
        db.rollback()
        print(f"[FAIL] 3. Mock pipeline workflow execution failed: {e}")
        if os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
        db.close()
        sys.exit(1)
    finally:
        db.close()

    # 4. FastAPI client and routes registration checks
    try:
        client = TestClient(app)
        openapi_resp = client.get("/openapi.json")
        assert openapi_resp.status_code == 200, "FastAPI OpenAPI specs unreachable"
        paths = openapi_resp.json()["paths"]
        
        route_endpoints = [
            "/api/v1/auth/register",
            "/api/v1/auth/login",
            "/api/v1/auth/current-user",
            "/api/v1/users/",
            "/api/v1/concepts/",
            "/api/v1/audio/upload",
            "/api/v1/ai/transcribe",
            "/api/v1/ai/analyze",
            "/api/v1/ai/evaluate",
            "/api/v1/ai/feedback",
            "/api/v1/ai/history",
            "/api/v1/reports/",
            "/api/v1/reports/generate",
            "/api/v1/reports/download/{report_id}"
        ]
        
        for route in route_endpoints:
            assert route in paths, f"FastAPI route endpoint missing: {route}"
            
        print(f"[PASS] 4. FastAPI routers verified. All {len(route_endpoints)} endpoints registered successfully.")
    except Exception as e:
        print(f"[FAIL] 4. FastAPI routing verification failed: {e}")
        if os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
        sys.exit(1)
        
    # Delete temporary wav file
    if os.path.exists(temp_wav_path):
        os.remove(temp_wav_path)
        
    print("\n====================================================")
    print("MASTER END-TO-END PIPELINE AUDIT COMPLETED SUCCESSFULLY!")
    print("====================================================")

if __name__ == "__main__":
    run_end_to_end_audit()
