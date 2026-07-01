from sqlalchemy.orm import Session
from backend.core.logging import logger
from backend import models
from backend.crud.audio import get_audio_file
from backend.crud.concept import get_concept

# Import all sub-services
from services.transcription import transcribe_audio
from services.semantic import calculate_similarity
from services.audio_features import extract_audio_features
from services.nlp import analyze_nlp
from services.scoring import calculate_evaluation_scores
from services.gemini import generate_gemini_feedback

def run_ai_pipeline(
    db: Session,
    audio_file_id: int,
    reference_concept_id: int
) -> dict:
    """
    Executes the entire AI analysis pipeline:
    1. Speech to Text (ASR)
    2. Audio Feature Extraction (Librosa)
    3. NLP & Sentiment Analysis (NLTK)
    4. Semantic Similarity (SentenceTransformers)
    5. Scoring Engine
    6. Qualitative Gemini AI Feedback
    
    Saves all intermediate and final outputs into SQLite.
    """
    logger.info(f"Triggering master AI Pipeline for AudioFile ID: {audio_file_id}, Concept ID: {reference_concept_id}")
    
    # 0. Fetch Audio & Concept Records
    audio_file_record = get_audio_file(db, audio_file_id)
    concept_record = get_concept(db, reference_concept_id)
    
    try:
        # 1. Speech to Text
        stt_result = transcribe_audio(audio_file_record.file_path)
        transcript_text = stt_result["text"]
        
        # Save Transcript
        db_transcript = models.Transcript(
            audio_file_id=audio_file_id,
            text=transcript_text,
            language=stt_result["language"],
            confidence=stt_result["confidence"],
            transcription_time=stt_result["transcription_time"]
        )
        db.add(db_transcript)
        db.commit()
        db.refresh(db_transcript)
        
        # Update AudioFile duration (retrieved dynamically from Whisper or librosa)
        # We will extract the actual duration in step 2.
        
        # 2. Audio Feature Extraction
        features_result = extract_audio_features(audio_file_record.file_path, transcript_text)
        
        # Save Audio Features
        db_features = models.AudioFeature(
            audio_file_id=audio_file_id,
            mfcc=features_result["mfcc"],
            spectral_centroid=features_result["spectral_centroid"],
            tempo=features_result["tempo"],
            chroma=features_result["chroma"],
            duration=features_result["duration"],
            rms_energy=features_result["rms_energy"],
            zero_crossing_rate=features_result["zero_crossing_rate"],
            pause_ratio=features_result["pause_ratio"],
            silence_duration=features_result["silence_duration"],
            speaking_rate=features_result["speaking_rate"]
        )
        db.add(db_features)
        
        # Sync duration back to the AudioFile record
        audio_file_record.duration = features_result["duration"]
        db.commit()
        
        # 3. NLP Analysis (Filler Words + Sentiment)
        nlp_result = analyze_nlp(transcript_text)
        
        # Save Filler Word Stats
        db_filler = models.FillerWordStats(
            transcript_id=db_transcript.id,
            count=nlp_result["filler_count"],
            words_map_json=str(nlp_result["words_map"]),
            filler_ratio=nlp_result["filler_ratio"],
            fluency_score=nlp_result["fluency_score"]
        )
        db.add(db_filler)
        
        # Save Sentiment
        db_sentiment = models.Sentiment(
            transcript_id=db_transcript.id,
            positive=nlp_result["sentiment"]["positive"],
            neutral=nlp_result["sentiment"]["neutral"],
            negative=nlp_result["sentiment"]["negative"],
            compound=nlp_result["sentiment"]["compound"],
            sentiment_label=nlp_result["sentiment"]["sentiment_label"]
        )
        db.add(db_sentiment)
        db.commit()
        
        # 4. Semantic Similarity
        semantic_result = calculate_similarity(transcript_text, concept_record.description or "")
        
        # 5. Scoring Engine
        scoring_result = calculate_evaluation_scores(
            semantic_similarity_percentage=semantic_result["similarity_percentage"],
            fluency_score=nlp_result["fluency_score"],
            pause_ratio=features_result["pause_ratio"],
            rms_energy=features_result["rms_energy"],
            filler_ratio=nlp_result["filler_ratio"],
            sentiment_compound=nlp_result["sentiment"]["compound"]
        )
        
        # Save Evaluation Result
        db_eval = models.EvaluationResult(
            transcript_id=db_transcript.id,
            reference_concept_id=reference_concept_id,
            completeness_score=scoring_result["semantic_score"], # Completeness mapped to semantic alignment
            accuracy_score=scoring_result["fluency_score"],       # Accuracy mapped to fluency
            coherence_score=scoring_result["pause_score"],        # Coherence mapped to pause ratio score
            overall_score=scoring_result["overall_score"],
            communication_score=scoring_result["communication_score"],
            understanding_level=scoring_result["understanding_level"],
            feedback=semantic_result["explanation"] # Standard similarity explanation
        )
        db.add(db_eval)
        db.commit()
        db.refresh(db_eval)
        
        # Save Semantic Similarity record
        db_similarity = models.SemanticSimilarity(
            evaluation_result_id=db_eval.id,
            similarity_score=semantic_result["similarity_score"],
            embeddings_model=semantic_result["embeddings_model"] if "embeddings_model" in semantic_result else "all-MiniLM-L6-v2"
        )
        db.add(db_similarity)
        db.commit()
        
        # 6. Google Gemini AI Feedback
        gemini_result = generate_gemini_feedback(
            transcript_text=transcript_text,
            concept_title=concept_record.title,
            concept_description=concept_record.description or "",
            scores_dict=scoring_result,
            audio_features=features_result,
            nlp_features=nlp_result
        )
        
        # Save Gemini Feedback record
        db_gemini = models.GeminiFeedback(
            evaluation_result_id=db_eval.id,
            strengths=gemini_result["strengths"],
            weaknesses=gemini_result["weaknesses"],
            suggestions=gemini_result["suggestions"],
            learning_recommendations=gemini_result["learning_recommendations"],
            communication_feedback=gemini_result["communication_feedback"],
            executive_summary=gemini_result["executive_summary"],
            motivational_feedback=gemini_result["motivational_feedback"]
        )
        db.add(db_gemini)
        db.commit()
        
        # 7. Generate PDF Report automatically
        report_id = None
        try:
            from services.reports import generate_pdf_report
            db_report = generate_pdf_report(db, db_eval.id)
            report_id = db_report.id
            logger.info(f"Automated PDF Report successfully compiled. ID: {report_id}")
        except Exception as e:
            logger.error(f"Failed to generate automated PDF report during evaluation pipeline: {e}")
            
        logger.info(f"Master AI Pipeline successfully completed for AudioFile ID: {audio_file_id}!")
        
        # 8. Assemble and return full payload
        return {
            "transcript_id": db_transcript.id,
            "transcript": transcript_text,
            "language": db_transcript.language,
            "confidence": db_transcript.confidence,
            "transcription_time": db_transcript.transcription_time,
            "features": {
                "duration": features_result["duration"],
                "rms_energy": features_result["rms_energy"],
                "zero_crossing_rate": features_result["zero_crossing_rate"],
                "pause_ratio": features_result["pause_ratio"],
                "speaking_rate": features_result["speaking_rate"]
            },
            "nlp": {
                "filler_count": nlp_result["filler_count"],
                "filler_ratio": nlp_result["filler_ratio"],
                "fluency_score": nlp_result["fluency_score"],
                "words_map": nlp_result.get("words_map", {}),
                "sentiment_label": db_sentiment.sentiment_label,
                "sentiment_scores": {
                    "positive": db_sentiment.positive,
                    "neutral": db_sentiment.neutral,
                    "negative": db_sentiment.negative,
                    "compound": db_sentiment.compound
                }
            },
            "scoring": {
                "overall_score": scoring_result["overall_score"],
                "communication_score": scoring_result["communication_score"],
                "understanding_level": scoring_result["understanding_level"]
            },
            "feedback": gemini_result,
            "report_id": report_id
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"AI Pipeline Execution aborted: {e}")
        raise ValueError(f"Pipeline processing failed: {str(e)}")
