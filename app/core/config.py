import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    # API Keys
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    
    # Model configurations
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "tfidf")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
    
    # Paths
    VECTOR_DB_PATH: str = os.getenv("VECTOR_DB_PATH", "./app/data/index.faiss")
    
    # Other settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    MAX_CONTEXT_LENGTH: int = 4000
    MAX_PLACES_RESULTS: int = 8
    DEFAULT_RADIUS_M: int = 1500

    class Config:
        env_file = ".env"

settings = Settings()

# Validate required settings
if not settings.GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable is required")
if not settings.GOOGLE_MAPS_API_KEY:
    raise ValueError("GOOGLE_MAPS_API_KEY environment variable is required")
