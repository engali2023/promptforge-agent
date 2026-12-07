from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PromptForge Agent"
    app_env: str = "development"
    host: str = "127.0.0.1"
    port: int = 8000
    log_level: str = "INFO"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openrouter/free"
    groq_api_key: str = ""
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_model: str = ""
    nvidia_api_key: str = ""
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_model: str = ""
    cohere_api_key: str = ""
    cohere_base_url: str = "https://api.cohere.com/v2"
    cohere_model: str = "command-a-03-2025"
    provider_order: str = "openrouter,groq,nvidia,cohere"
    request_timeout_seconds: float = 60.0
    max_provider_attempts: int = 4
    min_quality_score: int = 95
    max_refinement_rounds: int = 2

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def ordered_providers(self) -> list[str]:
        allowed = {"openrouter", "groq", "nvidia", "cohere"}
        return [
            item.strip().lower()
            for item in self.provider_order.split(",")
            if item.strip().lower() in allowed
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
