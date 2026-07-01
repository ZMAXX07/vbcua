import re
import nltk
from backend.core.logging import logger

_nltk_initialized = False

def _init_nltk():
    """Lazily initialize NLTK VADER and Tokenizer datasets safely."""
    global _nltk_initialized
    if not _nltk_initialized:
        try:
            nltk.data.find('sentiment/vader_lexicon.zip')
        except (LookupError, AttributeError):
            logger.info("Downloading NLTK VADER lexicon...")
            nltk.download('vader_lexicon', quiet=True)
        
        try:
            nltk.data.find('tokenizers/punkt')
        except (LookupError, AttributeError):
            logger.info("Downloading NLTK punkt tokenizer...")
            nltk.download('punkt', quiet=True)
        _nltk_initialized = True


def analyze_nlp(text: str) -> dict:
    """
    Analyzes spoken text transcripts for filler words and sentiment analysis.
    Detects fillers, calculates filler ratio, fluency scores, and Vader polarity scores.
    """
    if not text.strip():
        return {
            "filler_count": 0,
            "filler_ratio": 0.0,
            "fluency_score": 0.0,
            "words_map": {},
            "sentiment": {
                "positive": 0.0,
                "neutral": 1.0,
                "negative": 0.0,
                "compound": 0.0,
                "sentiment_label": "neutral"
            }
        }
        
    try:
        _init_nltk()
        text_lower = text.lower()
        
        # 1. Filler Word Detection
        single_word_fillers = ["um", "uh", "like", "actually", "basically", "okay", "right", "well", "so"]
        phrase_fillers = ["you know"]
        
        # Extract individual words
        words = re.findall(r'\b\w+\b', text_lower)
        total_words = len(words)
        
        words_map = {}
        filler_count = 0
        
        # Count single words
        for w in words:
            if w in single_word_fillers:
                words_map[w] = words_map.get(w, 0) + 1
                filler_count += 1
                
        # Count phrases
        for pf in phrase_fillers:
            matches = len(re.findall(rf'\b{pf}\b', text_lower))
            if matches > 0:
                words_map[pf] = matches
                filler_count += matches
                
        filler_ratio = (filler_count / total_words) if total_words > 0 else 0.0
        
        # Fluency Score: starting at 100, subtract proportional points based on filler ratio
        # A ratio of 10% (0.10) filler words results in 100 - (0.10 * 300) = 70.0 fluency
        fluency_score = max(0.0, min(100.0, 100.0 - (filler_ratio * 300.0)))
        
        # 2. VADER Sentiment Analysis
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        sia = SentimentIntensityAnalyzer()
        scores = sia.polarity_scores(text)
        
        compound = scores.get("compound", 0.0)
        if compound >= 0.05:
            sentiment_label = "positive"
        elif compound <= -0.05:
            sentiment_label = "negative"
        else:
            sentiment_label = "neutral"
            
        logger.info(f"NLP analysis complete. Filler Count: {filler_count}, Sentiment: {sentiment_label}")
        return {
            "filler_count": filler_count,
            "filler_ratio": filler_ratio,
            "fluency_score": fluency_score,
            "words_map": words_map,
            "sentiment": {
                "positive": scores.get("pos", 0.0),
                "neutral": scores.get("neu", 1.0),
                "negative": scores.get("neg", 0.0),
                "compound": compound,
                "sentiment_label": sentiment_label
            }
        }
        
    except Exception as e:
        logger.error(f"Error during NLP Analysis: {e}")
        raise ValueError(f"NLP analysis failed: {str(e)}")
