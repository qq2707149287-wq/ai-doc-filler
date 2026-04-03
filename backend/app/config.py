from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    AI_MODEL: str = "qwen/qwen3-plus-preview:free"
    DATABASE_URL: str = "sqlite:///./ai_doc_filler.db"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB
    TEMP_FILE_TTL: int = 86400  # 24 hours

    class Config:
        env_file = ".env"


settings = Settings()
