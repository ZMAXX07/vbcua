from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Dict

# ==========================================
# AUTHENTICATION SCHEMAS
# ==========================================
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None

# ==========================================
# USER SCHEMAS
# ==========================================
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# REFERENCE CONCEPT SCHEMAS
# ==========================================
class ReferenceConceptBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    keywords: Optional[str] = None  # Comma-separated list of keywords

class ReferenceConceptCreate(ReferenceConceptBase):
    pass

class ReferenceConceptUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = None
    keywords: Optional[str] = None

class ReferenceConceptResponse(ReferenceConceptBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# AUDIO FILE SCHEMAS
# ==========================================
class AudioFileBase(BaseModel):
    filename: str
    duration: Optional[float] = None
    file_size: Optional[int] = None
    format: Optional[str] = None

class AudioFileCreate(AudioFileBase):
    user_id: int
    file_path: str

class AudioFileResponse(AudioFileBase):
    id: int
    user_id: int
    file_path: str
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# TRANSCRIPT SCHEMAS
# ==========================================
class TranscriptBase(BaseModel):
    text: str
    language: str = "en"
    confidence: Optional[float] = None
    transcription_time: Optional[float] = None

class TranscriptCreate(TranscriptBase):
    audio_file_id: int

class TranscriptResponse(TranscriptBase):
    id: int
    audio_file_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# AUDIO FEATURE SCHEMAS
# ==========================================
class AudioFeatureBase(BaseModel):
    mfcc: Optional[str] = None             # JSON array representation
    spectral_centroid: Optional[str] = None # JSON array representation
    tempo: Optional[float] = None
    chroma: Optional[str] = None            # JSON array representation
    duration: Optional[float] = None
    rms_energy: Optional[float] = None
    zero_crossing_rate: Optional[float] = None
    pause_ratio: Optional[float] = None
    silence_duration: Optional[float] = None
    speaking_rate: Optional[float] = None

class AudioFeatureCreate(AudioFeatureBase):
    audio_file_id: int

class AudioFeatureResponse(AudioFeatureBase):
    id: int
    audio_file_id: int

    class Config:
        from_attributes = True

# ==========================================
# FILLER WORD STATS SCHEMAS
# ==========================================
class FillerWordStatsBase(BaseModel):
    count: int = 0
    words_map_json: Optional[str] = None   # JSON string mapping words to counts
    filler_ratio: Optional[float] = None
    fluency_score: Optional[float] = None

class FillerWordStatsCreate(FillerWordStatsBase):
    transcript_id: int

class FillerWordStatsResponse(FillerWordStatsBase):
    id: int
    transcript_id: int

    class Config:
        from_attributes = True

# ==========================================
# SENTIMENT SCHEMAS
# ==========================================
class SentimentBase(BaseModel):
    positive: float
    neutral: float
    negative: float
    compound: float
    sentiment_label: str

class SentimentCreate(SentimentBase):
    transcript_id: int

class SentimentResponse(SentimentBase):
    id: int
    transcript_id: int

    class Config:
        from_attributes = True

# ==========================================
# SEMANTIC SIMILARITY SCHEMAS
# ==========================================
class SemanticSimilarityBase(BaseModel):
    similarity_score: float
    embeddings_model: str

class SemanticSimilarityCreate(SemanticSimilarityBase):
    evaluation_result_id: int

class SemanticSimilarityResponse(SemanticSimilarityBase):
    id: int
    evaluation_result_id: int

    class Config:
        from_attributes = True

# ==========================================
# GEMINI FEEDBACK SCHEMAS
# ==========================================
class GeminiFeedbackBase(BaseModel):
    strengths: str
    weaknesses: str
    suggestions: str
    learning_recommendations: str
    communication_feedback: str
    executive_summary: str
    motivational_feedback: str

class GeminiFeedbackCreate(GeminiFeedbackBase):
    evaluation_result_id: int

class GeminiFeedbackResponse(GeminiFeedbackBase):
    id: int
    evaluation_result_id: int

    class Config:
        from_attributes = True

# ==========================================
# EVALUATION RESULT SCHEMAS
# ==========================================
class EvaluationResultBase(BaseModel):
    completeness_score: Optional[float] = None
    accuracy_score: Optional[float] = None
    coherence_score: Optional[float] = None
    overall_score: Optional[float] = None
    communication_score: Optional[float] = None
    understanding_level: Optional[str] = None
    feedback: Optional[str] = None

class EvaluationResultCreate(EvaluationResultBase):
    transcript_id: int
    reference_concept_id: Optional[int] = None

class EvaluationResultResponse(EvaluationResultBase):
    id: int
    transcript_id: int
    reference_concept_id: Optional[int] = None
    created_at: datetime
    semantic_similarity: Optional[SemanticSimilarityResponse] = None
    gemini_feedback: Optional[GeminiFeedbackResponse] = None

    class Config:
        from_attributes = True

# ==========================================
# SESSION SCHEMAS
# ==========================================
class SessionBase(BaseModel):
    title: str

class SessionCreate(SessionBase):
    user_id: int

class SessionResponse(SessionBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# ==========================================
# REPORT SCHEMAS
# ==========================================
class ReportBase(BaseModel):
    file_path: str

class ReportCreate(ReportBase):
    session_id: int

class ReportResponse(ReportBase):
    id: int
    session_id: int
    generated_at: datetime

    class Config:
        from_attributes = True
