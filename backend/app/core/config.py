"""
Configuration de l'application
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Configuration principale de l'application"""

    # Application
    APP_NAME: str = "Bible Méditation RAG API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Server
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    LOG_LEVEL: str = "info"

    # Security
    SECRET_KEY: str = Field(..., min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8501"
    ]

    # Database PostgreSQL
    POSTGRES_USER: str = "bible_app_user"
    POSTGRES_PASSWORD: str = "secure_password"
    POSTGRES_DB: str = "bible_meditation_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: Optional[str] = None

    @property
    def database_url(self) -> str:
        """Retourne l'URL de la base de données"""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # LLM Configuration
    LLM_PROVIDER: str = Field(default="openai", pattern="^(openai|gemini|openrouter)$")

    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    # Google Gemini
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-1.5-pro"
    GEMINI_EMBEDDING_MODEL: str = "models/text-embedding-004"

    # OpenRouter
    OPENROUTER_API_KEY: Optional[str] = None
    OPENROUTER_MODEL: str = "openai/gpt-4-turbo"
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    # Vector Database
    VECTOR_DB_TYPE: str = Field(default="chroma", pattern="^(chroma|faiss)$")
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    FAISS_INDEX_PATH: str = "./faiss_index"

    # RAG Configuration
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50
    TOP_K_RESULTS: int = 5
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 1000

    # Upload Configuration
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: List[str] = ["txt", "pdf", "csv", "json", "docx"]
    UPLOAD_DIR: str = "./uploads"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Instance globale des settings
settings = Settings()
