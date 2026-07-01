import os
from pathlib import Path
from dotenv import load_dotenv

# Load standard .env file if it exists
env_path = Path(__file__).resolve().parents[2] / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

class Settings:
    # Project Base Path
    BASE_DIR: Path = Path(__file__).resolve().parents[2]

    # Environment
    ENV_MODE: str = os.getenv("ENV_MODE", "development")

    # API Configuration
    API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
    API_PORT: int = int(os.getenv("API_PORT", 8000))
    API_URL: str = os.getenv("API_URL", "http://localhost:8000")

    # Security Configuration
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "7bdf51a700ee4faab3e66f3661eb78a1cf31ff6fdf396cb88a44b58e723522ba")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))

    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./database/vbcua.db")

    # Storage Directories
    UPLOAD_DIR: Path = BASE_DIR / os.getenv("UPLOAD_DIR", "uploads")
    REPORT_DIR: Path = BASE_DIR / os.getenv("REPORT_DIR", "reports")

    # ML Model Configs
    TORCH_DEVICE: str = os.getenv("TORCH_DEVICE", "cpu")
    WHISPER_MODEL_SIZE: str = os.getenv("WHISPER_MODEL_SIZE", "base")
    SENTENCE_TRANSFORMER_MODEL: str = os.getenv("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")

    # CORS Configuration
    # Safe fallback parsing of comma separated origins
    cors_origins_raw = os.getenv("CORS_ORIGINS", "*")
    CORS_ORIGINS: list[str] = [origin.strip() for origin in cors_origins_raw.split(",")] if cors_origins_raw else ["*"]

    # Ensure local storage directories exist on startup
    def create_required_directories(self) -> None:
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.REPORT_DIR.mkdir(parents=True, exist_ok=True)
        # Ensure SQLite database directory exists
        if self.DATABASE_URL.startswith("sqlite:///"):
            db_path = self.DATABASE_URL.replace("sqlite:///", "")
            # relative path handling
            if db_path.startswith("./") or not os.path.isabs(db_path):
                db_file_path = self.BASE_DIR / db_path
            else:
                db_file_path = Path(db_path)
            db_file_path.parent.mkdir(parents=True, exist_ok=True)

settings = Settings()
settings.create_required_directories()
