"""
AI Viral Clipper - Shared Configuration
Centralized settings using Pydantic Settings for type-safe .env loading.
"""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# Get the src directory (where .env lives)
_SRC_DIR = Path(__file__).parent.parent.parent
_ENV_FILE = _SRC_DIR / ".env"


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # API Keys
    gemini_api_key: str = ""
    
    # Application
    app_name: str = "AI Viral Clipper"
    debug: bool = False
    
    # Processing
    video_quality: int = 1080
    whisper_model: str = "base"
    use_gpu: bool = True
    
    # FFmpeg Settings
    ffmpeg_preset: str = "fast"
    ffmpeg_crf: str = "23"
    ffmpeg_audio_bitrate: str = "128k"
    
    # Paths - These are NOT loaded from .env, always computed relative to src/
    @property
    def src_dir(self) -> Path:
        """Source directory (where app.py lives)."""
        return _SRC_DIR
    
    @property
    def output_dir(self) -> Path:
        """Output directory (always inside src/)."""
        return _SRC_DIR / "output"
    
    @property
    def temp_dir(self) -> Path:
        """Temp directory (always inside src/)."""
        return _SRC_DIR / "temp"
    
    @property
    def logs_dir(self) -> Path:
        """Logs directory (always inside src/)."""
        return _SRC_DIR / "logs"
    
    @property
    def cookies_path(self) -> Path:
        """CONN-005 FIX: Path to YouTube authentication cookies (project root)."""
        return _SRC_DIR.parent / "cookies.txt"
    
    def ensure_dirs(self) -> None:
        """Create output, temp, and logs directories if they don't exist."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


# Global singleton
settings = Settings()
