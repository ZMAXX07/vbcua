import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add project base directory to python path
base_dir = Path(__file__).resolve().parents[1]
sys.path.append(str(base_dir))

from backend.database import SessionLocal, init_db
from backend import models
from backend.core.security import hash_password

def seed():
    init_db()
    db = SessionLocal()
    try:
        # Check or create testuser
        user = db.query(models.User).filter_by(username="testuser").first()
        if not user:
            user = models.User(
                username="testuser",
                email="testuser@example.com",
                hashed_password=hash_password("password123")
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"Created user: {user.username}")
        else:
            print(f"Found existing user: {user.username}")

        # Check or create reference concept
        concept = db.query(models.ReferenceConcept).filter_by(title="Machine Learning").first()
        if not concept:
            concept = models.ReferenceConcept(
                title="Machine Learning",
                description="Core algorithms that allow computers to learn and make predictions from data.",
                keywords="supervised,unsupervised,regression,classification,algorithms"
            )
            db.add(concept)
            db.commit()
            db.refresh(concept)
            print(f"Created concept: {concept.title}")
        else:
            print(f"Found existing concept: {concept.title}")

        # Check or create session for report compilation (if needed)
        session = db.query(models.Session).filter_by(user_id=user.id).first()
        if not session:
            session = models.Session(
                user_id=user.id,
                title="Default Session"
            )
            db.add(session)
            db.commit()
            db.refresh(session)

        # Create mock audio file
        audio = models.AudioFile(
            user_id=user.id,
            filename="test_speech.wav",
            file_path="uploads/test_speech.wav",
            duration=45.2,
            file_size=723450,
            format="wav"
        )
        db.add(audio)
        db.commit()
        db.refresh(audio)

        # Create mock transcript
        transcript = models.Transcript(
            audio_file_id=audio.id,
            text="Machine learning is basically a method of data analysis that automates analytical model building. Um, like, we use supervised and unsupervised algorithms to train systems, you know? It works on regression or classification problems.",
            language="en",
            confidence=0.92,
            transcription_time=2.4
        )
        db.add(transcript)
        db.commit()
        db.refresh(transcript)

        # Create mock filler stats
        fillers = models.FillerWordStats(
            transcript_id=transcript.id,
            count=3,
            words_map_json='{"um": 1, "like": 1, "you know": 1}',
            filler_ratio=0.08,
            fluency_score=85.0
        )
        db.add(fillers)

        # Create mock sentiment
        sentiment = models.Sentiment(
            transcript_id=transcript.id,
            positive=0.25,
            neutral=0.65,
            negative=0.10,
            compound=0.45,
            sentiment_label="positive"
        )
        db.add(sentiment)

        # Create mock evaluation result
        eval_res = models.EvaluationResult(
            transcript_id=transcript.id,
            reference_concept_id=concept.id,
            completeness_score=80.0,
            accuracy_score=85.0,
            coherence_score=90.0,
            overall_score=83.5,
            communication_score=82.0,
            understanding_level="Strong",
            feedback="The explanation covers supervised and unsupervised techniques and correctly links them to model building.",
            created_at=datetime.now(timezone.utc)
        )
        db.add(eval_res)
        db.commit()
        db.refresh(eval_res)

        # Create mock semantic similarity
        similarity = models.SemanticSimilarity(
            evaluation_result_id=eval_res.id,
            similarity_score=0.78,
            embeddings_model="all-MiniLM-L6-v2"
        )
        db.add(similarity)

        # Create mock gemini feedback
        gemini = models.GeminiFeedback(
            evaluation_result_id=eval_res.id,
            strengths="Clear explanation of supervised/unsupervised categories and mentions regression and classification.",
            weaknesses="Uses some filler words (um, like) and has a slight pause when explaining data analysis.",
            suggestions="Practice speaking without pausing between key terms. Reduce use of fillers like 'like' or 'basically'.",
            learning_recommendations="Review unsupervised clustering algorithms and deep learning applications.",
            communication_feedback="Good pace, but speaking rhythm could be improved by structuring the main definitions beforehand.",
            executive_summary="The candidate demonstrates a strong conceptual grasp of machine learning, covering both supervised and unsupervised methods.",
            motivational_feedback="Keep up the great work! You are very close to mastering this topic."
        )
        db.add(gemini)

        # Create mock report
        report = models.Report(
            session_id=session.id,
            file_path="reports/VBCUA_Report_1.pdf",
            generated_at=datetime.now(timezone.utc)
        )
        db.add(report)
        db.commit()

        print("Successfully seeded all mock database tables with evaluation results!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
