from pydantic_settings import BaseSettings
from typing import Literal
from functools import lru_cache


class Settings(BaseSettings):
    """应用程序配置类"""

    app_name: str = "english-learning"

    secret_key: str = "your-secret-key-change-in-production"
    algorithm: Literal["HS256", "HS384", "HS512", "RS256", "RS384", "RS512"] = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    database_url: str = "sqlite+aiosqlite:///./english_learning.db"

    openai_api_key: str = ""
    openai_model: str = "gpt-3.5-turbo"
    openai_timeout: int = 60
    openai_max_retries: int = 3

    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def cors_origin_list(self) -> list[str]:
        """获取 CORS 允许的域名列表"""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        """判断是否为生产环境"""
        return self.secret_key != "your-secret-key-change-in-production"

    @property
    def has_openai_key(self) -> bool:
        """判断是否配置了 OpenAI API Key"""
        return bool(self.openai_api_key and self.openai_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


settings = get_settings()
