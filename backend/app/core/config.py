from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Ask My Doc API"
    app_env: str = "development"
    openai_api_key: str | None = None
    openai_chat_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    chroma_persist_directory: str = "./data/chroma"
    upload_directory: str = "./data/uploads"
    max_chunk_size: int = 900
    chunk_overlap: int = 150

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_persist_directory)

    @property
    def upload_path(self) -> Path:
        return Path(self.upload_directory)


@lru_cache
def get_settings() -> Settings:
    return Settings()
