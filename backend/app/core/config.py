from pathlib import Path

from pydantic_settings import BaseSettings

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    cors_origins: str = "http://localhost:5173"
    hackernews_base_url: str = "https://hacker-news.firebaseio.com/v0"
    hackernews_timeout_seconds: float = 10.0
    hackernews_max_concurrency: int = 10
    openai_classification_max_concurrency: int = 4
    openai_api_key: str | None = None
    openai_model: str | None = None

    class Config:
        env_file = ENV_FILE


settings = Settings()
