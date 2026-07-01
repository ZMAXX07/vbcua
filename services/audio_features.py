import os
import json
import librosa
import numpy as np
import soundfile as sf
from backend.core.logging import logger

def extract_audio_features(file_path: str, transcript_text: str = "") -> dict:
    """
    Extracts audio features using librosa and soundfile.
    Calculates duration, RMS energy, zero crossing rate, pause ratio, silence duration,
    speaking rate (WPM), and standard feature matrices (MFCC, Spectral Centroid, Tempo, Chroma).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    try:
        logger.info(f"Extracting audio features from: {file_path}")
        
        # 1. Load Audio
        y, sr = librosa.load(file_path, sr=None)
        
        # 2. Duration
        duration = float(librosa.get_duration(y=y, sr=sr))
        
        # 3. RMS Energy
        rms = librosa.feature.rms(y=y)
        rms_energy = float(np.mean(rms))
        
        # 4. Zero Crossing Rate
        zcr = librosa.feature.zero_crossing_rate(y=y)
        zero_crossing_rate = float(np.mean(zcr))
        
        # 5. Silence Duration & Pause Ratio
        # top_db=30 is standard db threshold for active speech detection
        intervals = librosa.effects.split(y, top_db=30)
        active_duration = sum([(end - start) / sr for start, end in intervals]) if len(intervals) > 0 else 0.0
        
        silence_duration = max(0.0, duration - active_duration)
        pause_ratio = (silence_duration / duration) if duration > 0 else 0.0
        
        # 6. Speaking Rate (Words Per Minute)
        words_count = len(transcript_text.split()) if transcript_text else 0
        speaking_rate = (words_count / (duration / 60.0)) if duration > 0 else 0.0
        
        # 7. Standard Features (MFCC, Centroid, Tempo, Chroma)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        mfcc_mean = np.mean(mfccs, axis=1).tolist()
        
        spec_cent = librosa.feature.spectral_centroid(y=y, sr=sr)
        spec_cent_mean = float(np.mean(spec_cent))
        
        # Safe tempo extraction (compatible with librosa 0.10+)
        try:
            tempo_array = librosa.feature.tempo(y=y, sr=sr)
            tempo = float(tempo_array[0])
        except Exception:
            tempo = 120.0
            
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        chroma_mean = np.mean(chroma, axis=1).tolist()
        
        features_dict = {
            "duration": duration,
            "rms_energy": rms_energy,
            "zero_crossing_rate": zero_crossing_rate,
            "pause_ratio": pause_ratio,
            "silence_duration": silence_duration,
            "speaking_rate": speaking_rate,
            "mfcc": json.dumps(mfcc_mean),
            "spectral_centroid": json.dumps([spec_cent_mean]),
            "tempo": tempo,
            "chroma": json.dumps(chroma_mean)
        }
        
        logger.info(f"Audio features successfully extracted. Duration: {duration:.2f}s, WPM: {speaking_rate:.1f}")
        return features_dict
        
    except Exception as e:
        logger.error(f"Error during audio feature extraction: {e}")
        raise ValueError(f"Feature extraction failed: {str(e)}")
