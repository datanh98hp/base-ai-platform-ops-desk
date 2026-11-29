from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "AI Business Platform - Ops Desk"
    app_env: str = "local"
    database_url: str = "postgresql+psycopg://ops_runtime:change-me@localhost:5432/opsdesk"
    jwt_secret: str = Field(min_length=32)
    jwt_issuer: str = "ai-ops-desk"
    jwt_audience: str = "ai-ops-desk-api"
    jwt_algorithm: str = "HS256"
    enable_ai_features: bool = False
    enable_agent_write_actions: bool = False
    log_level: str = "INFO"

@lru_cache
def get_settings() -> Settings:
    return Settings()
