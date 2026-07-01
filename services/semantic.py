import numpy as np
from sentence_transformers import SentenceTransformer, util
from backend.core.config import settings
from backend.core.logging import logger

_model = None

def get_semantic_model():
    """Load SentenceTransformer model once and cache it in memory."""
    global _model
    if _model is None:
        logger.info(f"Loading SentenceTransformer model '{settings.SENTENCE_TRANSFORMER_MODEL}' on {settings.TORCH_DEVICE}...")
        try:
            _model = SentenceTransformer(settings.SENTENCE_TRANSFORMER_MODEL, device=settings.TORCH_DEVICE)
            logger.info("SentenceTransformer model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load SentenceTransformer model: {e}")
            raise
    return _model

def calculate_similarity(transcript_text: str, concept_text: str) -> dict:
    """
    Computes cosine similarity between transcript and reference concept description.
    Returns similarity_percentage, confidence, and explanation.
    """
    if not transcript_text.strip() or not concept_text.strip():
        return {
            "similarity_score": 0.0,
            "similarity_percentage": 0.0,
            "confidence": 0.0,
            "explanation": "Missing transcript text or reference concept description for semantic comparison."
        }
        
    try:
        model = get_semantic_model()
        
        # Generate embeddings
        emb_transcript = model.encode(transcript_text, convert_to_tensor=True)
        emb_concept = model.encode(concept_text, convert_to_tensor=True)
        
        # Calculate Cosine Similarity
        cosine_score = float(util.cos_sim(emb_transcript, emb_concept)[0][0])
        
        # Convert to percentage (clip to 0.0 - 100.0)
        similarity_percentage = max(0.0, min(100.0, cosine_score * 100.0))
        
        # Base confidence calculation based on token/word length
        words_count = len(transcript_text.split())
        confidence = float(min(1.0, words_count / 15.0)) * 0.9 + 0.1
        
        # Generate explanation based on similarity thresholds
        if similarity_percentage >= 80:
            explanation = "Excellent alignment. The explanation thoroughly covers the core principles and details of the reference concept."
        elif similarity_percentage >= 60:
            explanation = "Good alignment. The explanation covers the primary aspects of the reference concept with minor details omitted."
        elif similarity_percentage >= 40:
            explanation = "Moderate alignment. The explanation captures some core elements, but lacks depth or misses key attributes of the concept."
        elif similarity_percentage >= 20:
            explanation = "Weak alignment. The explanation contains minor relevant terms, but deviates significantly from the core definition."
        else:
            explanation = "No alignment. The spoken explanation does not reflect understanding of the reference concept."
            
        return {
            "similarity_score": cosine_score,
            "similarity_percentage": similarity_percentage,
            "confidence": confidence,
            "explanation": explanation
        }
    except Exception as e:
        logger.error(f"Error calculating semantic similarity: {e}")
        raise ValueError(f"Semantic similarity calculation failed: {str(e)}")
