from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    OFFLINE_MODE: bool = False
    WHISPER_MODEL_NAME: str = 'base'
    WHISPER_MODEL_DIR: str = './data/models/whisper'
    AUTO_LEARN_ENABLED: bool = False
    AUTO_LEARN_INTERVAL_MIN: int = 360  # every 6 hours by default
    AUTO_LEARN_SOURCES_PATH: str = './data/auto_sources.json'

    REQUIRE_BIOMETRICS: bool = False  # if True, phrase + (voice or face) match required
    BIOMETRIC_WINDOW_SEC: int = 90     # how recent the biometric must be
    ACTIVATION_PHRASE: str = "The King is Here"
    OWNER_NAME: str = "Trendin"
    DEFAULT_TALK_LANGUAGE: str = "en"  # English international

    OPENAI_API_KEY: str | None = None
    ANTHROPIC_API_KEY: str | None = None
    LLM_PROVIDER: str = "openai"
    LLM_MODEL: str = "gpt-4o-mini"

    SERPAPI_KEY: str | None = None
    BING_SEARCH_KEY: str | None = None

    ELEVENLABS_API_KEY: str | None = None
    TTS_ENGINE: str = "pyttsx3"

    ADMIN_APPROVAL_TOKEN: str = "change-me"

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    VECTOR_STORE: str = "faiss"
    SQLITE_PATH: str = "./data/infinity.db"
    FAISS_PATH: str = "./data/index.faiss"

    class Config:
        env_file = ".env"

@lru_cache
def get_settings():
    return Settings()
