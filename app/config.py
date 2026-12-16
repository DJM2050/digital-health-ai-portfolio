from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Project 35 Digital Health AI Assistant"
    app_env: str = "development"
    app_api_key: str = "change-this-development-key"
    min_retrieval_score: float = 0.08
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None
    qdrant_collection: str = "digital_health_knowledge"
    dhis2_base_url: str | None = None
    dhis2_token: str | None = None
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
