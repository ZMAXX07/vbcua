import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.dependencies.auth import get_current_user
from backend.schemas import AudioFileResponse, AudioFileCreate
from backend.models import User
from backend.crud import audio as audio_crud
from backend.core.config import settings
from backend.core.exceptions import FileUploadError

router = APIRouter(prefix="/audio", tags=["Audio Upload"])

@router.post("/upload", response_model=AudioFileResponse, status_code=201)
async def upload_audio(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload an audio file (supported formats: .wav, .mp3)."""
    # 1. Validate File Extension
    filename = file.filename or "unknown"
    _, ext = os.path.splitext(filename.lower())
    
    if ext not in [".wav", ".mp3"]:
        raise FileUploadError("Unsupported file format. Only .wav and .mp3 files are allowed.")
    
    # 2. Setup safe, unique filename
    unique_filename = f"{current_user.id}_{uuid.uuid4().hex}{ext}"
    dest_path = settings.UPLOAD_DIR / unique_filename
    
    try:
        # 3. Read and save the file contents
        content = await file.read()
        file_size = len(content)
        
        with open(dest_path, "wb") as f:
            f.write(content)
            
    except Exception as e:
        raise FileUploadError(f"Failed to save file: {str(e)}")
    
    # 4. Save metadata into the database
    # For now, duration is estimated/placeholder (will be computed during service inference in later phases)
    duration = None 
    
    audio_in = AudioFileCreate(
        filename=filename,
        file_path=str(dest_path),
        duration=duration,
        file_size=file_size,
        format=ext.replace(".", ""),
        user_id=current_user.id
    )
    
    return audio_crud.create_audio_file(db, audio_in)

@router.get("/", response_model=list[AudioFileResponse])
def list_my_audio_files(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all audio files uploaded by the current authenticated user."""
    return audio_crud.get_user_audio_files(db, user_id=current_user.id, skip=skip, limit=limit)

@router.get("/{audio_id}", response_model=AudioFileResponse)
def get_audio_file_metadata(
    audio_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve metadata of a specific audio file (if owned by current user)."""
    audio_file = audio_crud.get_audio_file(db, audio_id)
    if audio_file.user_id != current_user.id:
        raise FileUploadError("Not authorized to view metadata of this audio file")
    return audio_file
