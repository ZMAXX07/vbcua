from backend.core.logging import logger

def calculate_evaluation_scores(
    semantic_similarity_percentage: float,
    fluency_score: float,
    pause_ratio: float,
    rms_energy: float,
    filler_ratio: float,
    sentiment_compound: float
) -> dict:
    """
    Computes weighted evaluation scores for concept understanding and delivery fluency.
    
    Weights configuration:
    - Semantic Similarity: 60%
    - Fluency: 15%
    - Pause Ratio: 10%
    - RMS Energy: 5%
    - Filler Ratio: 5%
    - Sentiment: 5%
    
    Returns overall_score, communication_score, and understanding_level.
    """
    try:
        logger.info("Computing weighted scoring metrics...")
        
        # 1. Normalize individual feature elements to 0 - 100 scale
        
        # Semantic score is already 0 - 100
        semantic_score = semantic_similarity_percentage
        
        # Fluency score from filler word stats is already 0 - 100
        delivery_fluency_score = fluency_score
        
        # Pause ratio (lower is better, ideal pause ratio around 0.1 to 0.2)
        # We compute score as: 100 * (1 - pause_ratio)
        pause_score = max(0.0, 100.0 * (1.0 - pause_ratio))
        
        # RMS Energy (speaker volume). Ideal average RMS energy for clean speech is around 0.03 - 0.08.
        # We score how close they are to an ideal target of 0.05.
        ideal_rms = 0.05
        rms_deviation = abs(ideal_rms - rms_energy) / ideal_rms
        rms_score = max(0.0, min(100.0, 100.0 * (1.0 - rms_deviation)))
        
        # Filler ratio (filler words count / total words).
        # Score is 100 - (ratio * 200). If ratio is 10%, score is 80.
        filler_score = max(0.0, min(100.0, 100.0 - (filler_ratio * 200.0)))
        
        # Sentiment score: map compound [-1.0, 1.0] to [0.0, 100.0]
        sentiment_score = ((sentiment_compound + 1.0) / 2.0) * 100.0
        
        # 2. Compute Overall Score
        overall_score = (
            (semantic_score * 0.60) +
            (delivery_fluency_score * 0.15) +
            (pause_score * 0.10) +
            (rms_score * 0.05) +
            (filler_score * 0.05) +
            (sentiment_score * 0.05)
        )
        
        # 3. Compute Communication Score (focuses entirely on delivery, i.e., non-semantic features)
        # Weights re-normalized out of 40% total delivery:
        # Fluency (15/40 = 37.5%), Pause (10/40 = 25%), RMS (5/40 = 12.5%), Filler (5/40 = 12.5%), Sentiment (5/40 = 12.5%)
        communication_score = (
            (delivery_fluency_score * 0.375) +
            (pause_score * 0.25) +
            (rms_score * 0.125) +
            (filler_score * 0.125) +
            (sentiment_score * 0.125)
        )
        
        # 4. Map Understanding Level
        # Excellent (>= 85), Strong (>= 70), Moderate (>= 55), Basic (>= 40), Poor (< 40)
        if overall_score >= 85.0:
            understanding_level = "Excellent"
        elif overall_score >= 70.0:
            understanding_level = "Strong"
        elif overall_score >= 55.0:
            understanding_level = "Moderate"
        elif overall_score >= 40.0:
            understanding_level = "Basic"
        else:
            understanding_level = "Poor"
            
        logger.info(f"Scoring complete. Overall: {overall_score:.2f}, Communication: {communication_score:.2f}, Level: {understanding_level}")
        return {
            "overall_score": round(overall_score, 2),
            "communication_score": round(communication_score, 2),
            "understanding_level": understanding_level,
            # Sub-scores returned for transparency
            "semantic_score": round(semantic_score, 2),
            "fluency_score": round(delivery_fluency_score, 2),
            "pause_score": round(pause_score, 2),
            "rms_score": round(rms_score, 2),
            "filler_score": round(filler_score, 2),
            "sentiment_score": round(sentiment_score, 2)
        }
        
    except Exception as e:
        logger.error(f"Error computing scores: {e}")
        raise ValueError(f"Intelligent scoring failed: {str(e)}")
