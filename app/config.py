"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_secret_key: str = "dev-secret-key-change-in-production"
    api_rate_limit: str = "30/minute"

    # LLM
    llm_provider: str = Field(default="openai", description="openai or ollama")
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "llama3"

    # Embeddings
    embedding_provider: str = Field(
        default="openai", description="openai or sentence-transformers"
    )
    embedding_model: str = "text-embedding-3-small"

    # Database
    database_url: str = "postgresql://postgres:postgres@db:5432/healthcare_rag"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # RAG
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 5

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
