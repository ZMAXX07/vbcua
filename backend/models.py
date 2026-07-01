from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    audio_files = relationship("AudioFile", back_populates="user", cascade="all, delete-orphan")

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="sessions")
    reports = relationship("Report", back_populates="session", cascade="all, delete-orphan")

class AudioFile(Base):
    __tablename__ = "audio_files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    duration = Column(Float, nullable=True)
    file_size = Column(Integer, nullable=True)
    format = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="audio_files")
    transcript = relationship("Transcript", back_populates="audio_file", uselist=False, cascade="all, delete-orphan")
    audio_feature = relationship("AudioFeature", back_populates="audio_file", uselist=False, cascade="all, delete-orphan")

class ReferenceConcept(Base):
    __tablename__ = "reference_concepts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    keywords = Column(String, nullable=True)  # Comma-separated keywords
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    evaluation_results = relationship("EvaluationResult", back_populates="reference_concept")

class Transcript(Base):
    __tablename__ = "transcripts"

    id = Column(Integer, primary_key=True, index=True)
    audio_file_id = Column(Integer, ForeignKey("audio_files.id", ondelete="CASCADE"), nullable=False, unique=True)
    text = Column(Text, nullable=False)
    language = Column(String, default="en")
    confidence = Column(Float, nullable=True)
    transcription_time = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    audio_file = relationship("AudioFile", back_populates="transcript")
    filler_word_stats = relationship("FillerWordStats", back_populates="transcript", uselist=False, cascade="all, delete-orphan")
    evaluation_results = relationship("EvaluationResult", back_populates="transcript", cascade="all, delete-orphan")
    sentiment = relationship("Sentiment", back_populates="transcript", uselist=False, cascade="all, delete-orphan")

class AudioFeature(Base):
    __tablename__ = "audio_features"

    id = Column(Integer, primary_key=True, index=True)
    audio_file_id = Column(Integer, ForeignKey("audio_files.id", ondelete="CASCADE"), nullable=False, unique=True)
    mfcc = Column(Text, nullable=True)               # JSON string representation
    spectral_centroid = Column(Text, nullable=True)  # JSON string representation
    tempo = Column(Float, nullable=True)
    chroma = Column(Text, nullable=True)             # JSON string representation
    
    # Properties added in Phase 2B
    duration = Column(Float, nullable=True)
    rms_energy = Column(Float, nullable=True)
    zero_crossing_rate = Column(Float, nullable=True)
    pause_ratio = Column(Float, nullable=True)
    silence_duration = Column(Float, nullable=True)
    speaking_rate = Column(Float, nullable=True)

    # Relationships
    audio_file = relationship("AudioFile", back_populates="audio_feature")

class FillerWordStats(Base):
    __tablename__ = "filler_word_stats"

    id = Column(Integer, primary_key=True, index=True)
    transcript_id = Column(Integer, ForeignKey("transcripts.id", ondelete="CASCADE"), nullable=False, unique=True)
    count = Column(Integer, default=0)
    words_map_json = Column(Text, nullable=True)     # JSON string representation
    
    # Added in Phase 2B
    filler_ratio = Column(Float, nullable=True)
    fluency_score = Column(Float, nullable=True)

    # Relationships
    transcript = relationship("Transcript", back_populates="filler_word_stats")

class Sentiment(Base):
    __tablename__ = "sentiments"

    id = Column(Integer, primary_key=True, index=True)
    transcript_id = Column(Integer, ForeignKey("transcripts.id", ondelete="CASCADE"), nullable=False, unique=True)
    positive = Column(Float, nullable=False)
    neutral = Column(Float, nullable=False)
    negative = Column(Float, nullable=False)
    compound = Column(Float, nullable=False)
    sentiment_label = Column(String, nullable=False)

    # Relationships
    transcript = relationship("Transcript", back_populates="sentiment")

class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    transcript_id = Column(Integer, ForeignKey("transcripts.id", ondelete="CASCADE"), nullable=False)
    reference_concept_id = Column(Integer, ForeignKey("reference_concepts.id", ondelete="SET NULL"), nullable=True)
    completeness_score = Column(Float, nullable=True)
    accuracy_score = Column(Float, nullable=True)
    coherence_score = Column(Float, nullable=True)
    
    # Added in Phase 2B
    overall_score = Column(Float, nullable=True)
    communication_score = Column(Float, nullable=True)
    understanding_level = Column(String, nullable=True) # Excellent, Strong, Moderate, Basic, Poor
    
    feedback = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    transcript = relationship("Transcript", back_populates="evaluation_results")
    reference_concept = relationship("ReferenceConcept", back_populates="evaluation_results")
    semantic_similarity = relationship("SemanticSimilarity", back_populates="evaluation_result", uselist=False, cascade="all, delete-orphan")
    gemini_feedback = relationship("GeminiFeedback", back_populates="evaluation_result", uselist=False, cascade="all, delete-orphan")

class SemanticSimilarity(Base):
    __tablename__ = "semantic_similarities"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_result_id = Column(Integer, ForeignKey("evaluation_results.id", ondelete="CASCADE"), nullable=False, unique=True)
    similarity_score = Column(Float, nullable=False)
    embeddings_model = Column(String, nullable=False)

    # Relationships
    evaluation_result = relationship("EvaluationResult", back_populates="semantic_similarity")

class GeminiFeedback(Base):
    __tablename__ = "gemini_feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    evaluation_result_id = Column(Integer, ForeignKey("evaluation_results.id", ondelete="CASCADE"), nullable=False, unique=True)
    strengths = Column(Text, nullable=False)
    weaknesses = Column(Text, nullable=False)
    suggestions = Column(Text, nullable=False)
    learning_recommendations = Column(Text, nullable=False)
    communication_feedback = Column(Text, nullable=False)
    executive_summary = Column(Text, nullable=False)
    motivational_feedback = Column(Text, nullable=False)

    # Relationships
    evaluation_result = relationship("EvaluationResult", back_populates="gemini_feedback")

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String, nullable=False)
    generated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    session = relationship("Session", back_populates="reports")
