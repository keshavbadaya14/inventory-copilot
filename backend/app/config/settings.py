from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    """
    Application settings loaded from the .env file.
    """

    app_name: str = "Inventory Copilot"
    debug: bool = True

    database_url: str

    groq_api_key: str

    groq_model: str = "openai/gpt-oss-120b"

    jwt_secret_key: str

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings object.
    This ensures the .env file is read only once.
    """
    return Settings()


settings = get_settings()