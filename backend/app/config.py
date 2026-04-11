from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Ask My Doc API"
    app_env: str = "development"
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    database_url: str = "sqlite:///./backend/app.db"
    chroma_persist_dir: str = "./backend/chroma"
    upload_dir: str = "./backend/uploads"
    top_k_semantic: int = 6
    top_k_bm25: int = 6
    top_k_context: int = 6

    model_config = SettingsConfigDict(
        env_file="backend/.env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
