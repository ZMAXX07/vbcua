import os
import sys
from pathlib import Path

# Add project base directory to python path
base_dir = Path(__file__).resolve().parents[2]
sys.path.append(str(base_dir))

def run_report_checks():
    print("=== VBCUA PDF REPORT ENGINE INTEGRATION CHECKS ===")
    
    # 1. Test Service Imports
    try:
        from services.reports import generate_pdf_report
        print("[PASS] PDF Report generation service imported successfully.")
    except Exception as e:
        print(f"[FAIL] PDF Report service import failed: {e}")
        sys.exit(1)
        
    # 2. Test Report Routes registration in FastAPI
    try:
        from main import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        openapi_resp = client.get("/openapi.json")
        assert openapi_resp.status_code == 200, "Failed to load openapi.json"
        
        paths = openapi_resp.json()["paths"]
        assert "/api/v1/reports/" in paths, "List reports route missing"
        assert "/api/v1/reports/generate" in paths, "Generate report route missing"
        assert "/api/v1/reports/download/{report_id}" in paths, "Download report route missing"
        print("[PASS] PDF Report API routes registered correctly in FastAPI.")
    except Exception as e:
        print(f"[FAIL] FastAPI report routing check failed: {e}")
        sys.exit(1)

    # 3. Dry run of PDF creation using dummy objects if DB exists
    try:
        from backend.database import SessionLocal, init_db
        from backend import models
        from backend.core.security import hash_password
        
        init_db()
        db = SessionLocal()
        
        # We need to see if there is any evaluation result to generate a report for.
        # We can construct mock database entries to safely run a complete PDF compilation test!
        # Create a mock user
        test_uname = f"test_pdf_user_{os.urandom(4).hex()}"
        user = models.User(username=test_uname, email=f"{test_uname}@example.com", hashed_password=hash_password("password"))
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Session
        session = models.Session(user_id=user.id, title="Test Session")
        db.add(session)
        
        # Audio file
        audio = models.AudioFile(user_id=user.id, filename="test.mp3", file_path="nonexistent.mp3", duration=10.5, file_size=1024, format="mp3")
        db.add(audio)
        db.commit()
        db.refresh(audio)
        
        # Transcript
        transcript = models.Transcript(audio_file_id=audio.id, text="This is a test speech explanation.", language="en", confidence=0.95, transcription_time=1.2)
        db.add(transcript)
        db.commit()
        db.refresh(transcript)
        
        # Concept
        concept = models.ReferenceConcept(title=f"Test Concept {test_uname}", description="Core description of test concept.", keywords="test,dryrun")
        db.add(concept)
        db.commit()
        db.refresh(concept)
        
        # Features
        features = models.AudioFeature(
            audio_file_id=audio.id, duration=10.5, rms_energy=0.045, zero_crossing_rate=0.08, pause_ratio=0.15, silence_duration=1.5, speaking_rate=120.0,
            mfcc="[1,2,3]", chroma="[4,5,6]"
        )
        db.add(features)
        
        # Filler Word stats
        filler = models.FillerWordStats(transcript_id=transcript.id, count=2, words_map_json="{'like': 2}", filler_ratio=0.05, fluency_score=85.0)
        db.add(filler)
        
        # Sentiment
        sentiment = models.Sentiment(transcript_id=transcript.id, positive=0.8, neutral=0.2, negative=0.0, compound=0.7, sentiment_label="positive")
        db.add(sentiment)
        
        # Evaluation Result
        eval_res = models.EvaluationResult(
            transcript_id=transcript.id, reference_concept_id=concept.id, completeness_score=85.0, accuracy_score=80.0, coherence_score=75.0,
            overall_score=82.0, communication_score=78.0, understanding_level="Strong", feedback="Concept alignment is high."
        )
        db.add(eval_res)
        db.commit()
        db.refresh(eval_res)
        
        # Gemini Feedback
        gemini = models.GeminiFeedback(
            evaluation_result_id=eval_res.id,
            strengths="Clear explanation", weaknesses="None", suggestions="Keep it up", learning_recommendations="Reference materials",
            communication_feedback="Good pace", executive_summary="High score summary", motivational_feedback="Keep going"
        )
        db.add(gemini)
        db.commit()
        
        # Now run PDF builder
        report = generate_pdf_report(db, eval_res.id)
        assert report is not None, "Failed to compile report"
        assert os.path.exists(report.file_path), "PDF report file not found on disk after build"
        
        print(f"[PASS] Report compiled successfully. Path: {report.file_path}")
        
        # Cleanup mock records
        db.delete(report)
        db.delete(gemini)
        db.delete(eval_res)
        db.delete(sentiment)
        db.delete(filler)
        db.delete(features)
        db.delete(concept)
        db.delete(transcript)
        db.delete(audio)
        db.delete(session)
        db.delete(user)
        db.commit()
        db.close()
        
        # Delete generated PDF file
        if os.path.exists(report.file_path):
            os.remove(report.file_path)
            
        print("[PASS] Mock PDF generation dry-run and cleanup completed.")
    except Exception as e:
        print(f"[FAIL] PDF generation dry-run failed: {e}")
        sys.exit(1)
        
    print("==========================================")
    print("ALL PDF GENERATION INTEGRATIONS PASSED!")
    print("==========================================")

if __name__ == "__main__":
    run_report_checks()
