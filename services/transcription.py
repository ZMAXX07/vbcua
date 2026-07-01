import os
import time
from backend.core.config import settings
from backend.core.logging import logger

_model = None

def get_whisper_model():
    """Load Whisper model once and cache it in memory."""
    global _model
    if _model is None:
        logger.info(f"Loading Whisper model '{settings.WHISPER_MODEL_SIZE}' on {settings.TORCH_DEVICE}...")
        try:
            import whisper
            # Suppress FP16 warning on CPU
            import warnings
            warnings.filterwarnings("ignore", category=UserWarning, module="whisper")
            
            _model = whisper.load_model(settings.WHISPER_MODEL_SIZE, device=settings.TORCH_DEVICE)
            logger.info("Whisper model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    return _model

def transcribe_audio(file_path: str) -> dict:
    """
    Transcribes an audio file and returns text, language, confidence, and transcription_time.
    Supports automatic language detection.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")
        
    start_time = time.time()
    try:
        model = get_whisper_model()
        logger.info(f"Transcribing audio file: {file_path}")
        
        # Execute Whisper transcription
        # fp16=False prevents warnings/failures on CPU
        fp16_arg = settings.TORCH_DEVICE != "cpu"
        result = model.transcribe(file_path, fp16=fp16_arg)
        
        transcription_time = time.time() - start_time
        
        text = result.get("text", "").strip()
        language = result.get("language", "en")
        
        # Calculate confidence from segment properties
        segments = result.get("segments", [])
        if segments:
            import numpy as np
            no_speech_probs = [seg.get("no_speech_prob", 0.0) for seg in segments]
            confidence = float(1.0 - np.mean(no_speech_probs))
        else:
            confidence = 1.0
            
        logger.info(f"Transcription complete in {transcription_time:.2f}s. Detected language: {language}")
        return {
            "text": text,
            "language": language,
            "confidence": max(0.0, min(1.0, confidence)),
            "transcription_time": transcription_time
        }
    except Exception as e:
        logger.error(f"Error during audio transcription: {e}")
        raise ValueError(f"Whisper transcription failed: {str(e)}")
