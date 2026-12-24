from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    cors_origins: str = "http://localhost:4200"

    llm_provider: Literal["ollama", "groq"] = "ollama"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3:latest"
    ollama_num_ctx: int = 8192

    groq_api_key: str | None = None
    groq_model: str = "openai/gpt-oss-20b"

    # Centralized operational limits (kept equal to previous module constants).
    max_resume_chars: int = 30_000
    max_file_bytes: int = 5 * 1024 * 1024  # 5 MB
    max_pdf_pages: int = 10
    rate_limit_max_requests: int = 10

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
