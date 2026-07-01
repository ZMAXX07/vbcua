from sqlalchemy.orm import Session
from backend.models import AudioFile
from backend.schemas import AudioFileCreate
from backend.core.exceptions import EntityNotFoundError

def get_audio_file(db: Session, audio_id: int) -> AudioFile:
    db_audio = db.query(AudioFile).filter(AudioFile.id == audio_id).first()
    if not db_audio:
        raise EntityNotFoundError(f"Audio file with ID {audio_id} not found")
    return db_audio

def get_user_audio_files(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> list[AudioFile]:
    return db.query(AudioFile).filter(AudioFile.user_id == user_id).offset(skip).limit(limit).all()

def create_audio_file(db: Session, audio: AudioFileCreate) -> AudioFile:
    db_audio = AudioFile(
        user_id=audio.user_id,
        filename=audio.filename,
        file_path=audio.file_path,
        duration=audio.duration,
        file_size=audio.file_size,
        format=audio.format
    )
    db.add(db_audio)
    db.commit()
    db.refresh(db_audio)
    return db_audio

def delete_audio_file(db: Session, audio_id: int) -> AudioFile:
    db_audio = get_audio_file(db, audio_id)
    db.delete(db_audio)
    db.commit()
    return db_audio
