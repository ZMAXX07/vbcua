from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.dependencies.auth import get_current_user
from backend.models import User, EvaluationResult, Transcript, AudioFile, ReferenceConcept, GeminiFeedback
from backend.schemas import TranscriptResponse, AudioFeatureResponse, EvaluationResultResponse, GeminiFeedbackResponse
from backend.core.exceptions import EntityNotFoundError, VBCUAException
from services.pipeline import run_ai_pipeline
from services.transcription import transcribe_audio
from services.audio_features import extract_audio_features
from services.nlp import analyze_nlp
from services.gemini import generate_gemini_feedback
from backend import models
import json

router = APIRouter(prefix="/ai", tags=["AI Processing Engine"])

@router.post("/transcribe", response_model=TranscriptResponse, status_code=201)
def transcribe_audio_endpoint(
    audio_file_id: int = Query(..., description="ID of the audio file to transcribe"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """ASR transcription for an uploaded audio file using Whisper."""
    # 1. Fetch file
    audio_file = db.query(AudioFile).filter(AudioFile.id == audio_file_id).first()
    if not audio_file:
        raise EntityNotFoundError(f"Audio file with ID {audio_file_id} not found")
        
    if audio_file.user_id != current_user.id:
        raise VBCUAException("Not authorized to access this audio file", status_code=403)
        
    # Check if already transcribed
    existing_transcript = db.query(Transcript).filter(Transcript.audio_file_id == audio_file_id).first()
    if existing_transcript:
        return existing_transcript
        
    # 2. Transcribe
    result = transcribe_audio(audio_file.file_path)
    
    db_transcript = Transcript(
        audio_file_id=audio_file_id,
        text=result["text"],
        language=result["language"],
        confidence=result["confidence"],
        transcription_time=result["transcription_time"]
    )
    db.add(db_transcript)
    db.commit()
    db.refresh(db_transcript)
    return db_transcript

@router.post("/analyze")
def analyze_audio_endpoint(
    audio_file_id: int = Query(..., description="ID of the audio file to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Extract audio features (pitch, speech rate, pause ratios) and perform NLP/Sentiment Analysis."""
    audio_file = db.query(AudioFile).filter(AudioFile.id == audio_file_id).first()
    if not audio_file:
        raise EntityNotFoundError(f"Audio file with ID {audio_file_id} not found")
    if audio_file.user_id != current_user.id:
        raise VBCUAException("Not authorized to access this audio file", status_code=403)
        
    # Get or trigger transcript
    db_transcript = db.query(Transcript).filter(Transcript.audio_file_id == audio_file_id).first()
    if not db_transcript:
        stt = transcribe_audio(audio_file.file_path)
        db_transcript = Transcript(
            audio_file_id=audio_file_id,
            text=stt["text"],
            language=stt["language"],
            confidence=stt["confidence"],
            transcription_time=stt["transcription_time"]
        )
        db.add(db_transcript)
        db.commit()
        db.refresh(db_transcript)
        
    # Run feature extraction
    features = extract_audio_features(audio_file.file_path, db_transcript.text)
    
    # Run NLP Analysis
    nlp = analyze_nlp(db_transcript.text)
    
    # Save features if not exists
    db_features = db.query(models.AudioFeature).filter(models.AudioFeature.audio_file_id == audio_file_id).first()
    if not db_features:
        db_features = models.AudioFeature(
            audio_file_id=audio_file_id,
            mfcc=features["mfcc"],
            spectral_centroid=features["spectral_centroid"],
            tempo=features["tempo"],
            chroma=features["chroma"],
            duration=features["duration"],
            rms_energy=features["rms_energy"],
            zero_crossing_rate=features["zero_crossing_rate"],
            pause_ratio=features["pause_ratio"],
            silence_duration=features["silence_duration"],
            speaking_rate=features["speaking_rate"]
        )
        db.add(db_features)
        audio_file.duration = features["duration"]
        
    # Save Filler Word Stats
    db_filler = db.query(models.FillerWordStats).filter(models.FillerWordStats.transcript_id == db_transcript.id).first()
    if not db_filler:
        db_filler = models.FillerWordStats(
            transcript_id=db_transcript.id,
            count=nlp["filler_count"],
            words_map_json=str(nlp["words_map"]),
            filler_ratio=nlp["filler_ratio"],
            fluency_score=nlp["fluency_score"]
        )
        db.add(db_filler)
        
    # Save Sentiment
    db_sentiment = db.query(models.Sentiment).filter(models.Sentiment.transcript_id == db_transcript.id).first()
    if not db_sentiment:
        db_sentiment = models.Sentiment(
            transcript_id=db_transcript.id,
            positive=nlp["sentiment"]["positive"],
            neutral=nlp["sentiment"]["neutral"],
            negative=nlp["sentiment"]["negative"],
            compound=nlp["sentiment"]["compound"],
            sentiment_label=nlp["sentiment"]["sentiment_label"]
        )
        db.add(db_sentiment)
        
    db.commit()
    
    return {
        "audio_file_id": audio_file_id,
        "features": {
            "duration": features["duration"],
            "rms_energy": features["rms_energy"],
            "zero_crossing_rate": features["zero_crossing_rate"],
            "pause_ratio": features["pause_ratio"],
            "silence_duration": features["silence_duration"],
            "speaking_rate": features["speaking_rate"]
        },
        "nlp": {
            "filler_count": nlp["filler_count"],
            "filler_ratio": nlp["filler_ratio"],
            "fluency_score": nlp["fluency_score"],
            "words_map": nlp.get("words_map", {}),
            "sentiment": nlp["sentiment"]
        }
    }

@router.post("/evaluate")
def evaluate_audio_endpoint(
    audio_file_id: int = Query(..., description="ID of the audio file to evaluate"),
    reference_concept_id: int = Query(..., description="ID of the target reference concept to compare with"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Runs the complete AI analysis pipeline: transcribes, extracts features, calculates semantic scores, and runs Gemini."""
    audio_file = db.query(AudioFile).filter(AudioFile.id == audio_file_id).first()
    if not audio_file:
        raise EntityNotFoundError(f"Audio file with ID {audio_file_id} not found")
    if audio_file.user_id != current_user.id:
        raise VBCUAException("Not authorized to access this audio file", status_code=403)
        
    concept = db.query(ReferenceConcept).filter(ReferenceConcept.id == reference_concept_id).first()
    if not concept:
        raise EntityNotFoundError(f"Reference concept with ID {reference_concept_id} not found")
        
    # Execute Coordinator Pipeline
    result = run_ai_pipeline(db, audio_file_id, reference_concept_id)
    return result

@router.post("/feedback", response_model=GeminiFeedbackResponse)
def feedback_endpoint(
    evaluation_result_id: int = Query(..., description="ID of the evaluation result to retrieve or generate feedback for"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve or generate Gemini AI feedback report for a specific evaluation result."""
    eval_result = db.query(EvaluationResult).filter(EvaluationResult.id == evaluation_result_id).first()
    if not eval_result:
        raise EntityNotFoundError(f"Evaluation result with ID {evaluation_result_id} not found")
        
    # Auth validation via join
    audio = db.query(AudioFile).join(Transcript).filter(Transcript.id == eval_result.transcript_id).first()
    if not audio or audio.user_id != current_user.id:
        raise VBCUAException("Not authorized to access this evaluation result", status_code=403)
        
    # Check if Gemini feedback already exists
    existing_feedback = db.query(GeminiFeedback).filter(GeminiFeedback.evaluation_result_id == evaluation_result_id).first()
    if existing_feedback:
        return existing_feedback
        
    # Re-run or extract details to generate
    transcript = db.query(Transcript).filter(Transcript.id == eval_result.transcript_id).first()
    concept = db.query(ReferenceConcept).filter(ReferenceConcept.id == eval_result.reference_concept_id).first()
    features = db.query(models.AudioFeature).filter(models.AudioFeature.audio_file_id == audio.id).first()
    filler = db.query(models.FillerWordStats).filter(models.FillerWordStats.transcript_id == transcript.id).first()
    sentiment = db.query(models.Sentiment).filter(models.Sentiment.transcript_id == transcript.id).first()
    
    # Format properties as dictionaries
    scores_dict = {
        "overall_score": eval_result.overall_score,
        "semantic_score": eval_result.completeness_score,
        "fluency_score": eval_result.accuracy_score,
        "pause_score": eval_result.coherence_score,
        "understanding_level": eval_result.understanding_level
    }
    
    audio_features_dict = {
        "duration": features.duration if features else 0.0,
        "speaking_rate": features.speaking_rate if features else 0.0,
        "pause_ratio": features.pause_ratio if features else 0.0,
        "rms_energy": features.rms_energy if features else 0.0
    }
    
    nlp_features_dict = {
        "filler_count": filler.count if filler else 0,
        "words_map": json.loads(filler.words_map_json.replace("'", '"')) if filler and filler.words_map_json else {},
        "sentiment": {
            "sentiment_label": sentiment.sentiment_label if sentiment else "neutral",
            "compound": sentiment.compound if sentiment else 0.0
        }
    }
    
    # Generate Gemini Feedback
    gemini_data = generate_gemini_feedback(
        transcript_text=transcript.text,
        concept_title=concept.title if concept else "Unknown Concept",
        concept_description=concept.description if concept else "",
        scores_dict=scores_dict,
        audio_features=audio_features_dict,
        nlp_features=nlp_features_dict
    )
    
    db_feedback = GeminiFeedback(
        evaluation_result_id=evaluation_result_id,
        strengths=gemini_data["strengths"],
        weaknesses=gemini_data["weaknesses"],
        suggestions=gemini_data["suggestions"],
        learning_recommendations=gemini_data["learning_recommendations"],
        communication_feedback=gemini_data["communication_feedback"],
        executive_summary=gemini_data["executive_summary"],
        motivational_feedback=gemini_data["motivational_feedback"]
    )
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback

@router.get("/history", response_model=list[EvaluationResultResponse])
def get_evaluation_history(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve user's historical evaluation results mapping scores and semantic similarities."""
    history = db.query(EvaluationResult)\
        .join(Transcript, EvaluationResult.transcript_id == Transcript.id)\
        .join(AudioFile, Transcript.audio_file_id == AudioFile.id)\
        .filter(AudioFile.user_id == current_user.id)\
        .order_by(EvaluationResult.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    return history
