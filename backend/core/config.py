import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "RAG Speech-to-Speech Assistant"
    VERSION: str = "1.0.0"
    
    # OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-large"
    OPENAI_CHAT_MODEL: str = "gpt-4o"
    OPENAI_TTS_MODEL: str = "tts-1"
    OPENAI_TTS_VOICE: str = "alloy"
    OPENAI_WHISPER_MODEL: str = "whisper-1"
    
    # Vector Store Configuration
    EMBEDDING_DIM: int = 3072  # text-embedding-3-large dimension
    VECTOR_STORE_TOP_K: int = 4
    
    # Knowledge Base Configuration
    KNOWLEDGE_BASE_DIR: str = os.path.join(
        os.path.dirname(__file__), "..", "..", "knowledge-base"
    )
    
    # Data Directory
    DATA_DIR: str = os.path.join(
        os.path.dirname(__file__), "..", "..", "data"
    )
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 25 * 1024 * 1024  # 25MB
    ALLOWED_AUDIO_EXTENSIONS: list = [".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm"]
    
    # Text Chunking Configuration
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True
    }


settings = Settings()
