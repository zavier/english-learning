from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    app_name: str = "english-learning"
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    database_url: str = "sqlite+aiosqlite:///./english_learning.db"

    openai_api_key: str = ""
    openai_model: str = "gpt-3.5-turbo"

    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
