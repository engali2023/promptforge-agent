from dataclasses import dataclass
from typing import Any

from openai import AsyncOpenAI

from app.config import Settings


@dataclass
class ProviderResult:
    content: str
    provider: str
    model: str


@dataclass
class ProviderConfig:
    name: str
    api_key: str
    base_url: str
    model: str


class AllProvidersFailed(RuntimeError):
    def __init__(self, failures: list[str]):
        self.failures = failures
        super().__init__("All configured LLM providers failed: " + "; ".join(failures))


class ModelRouter:
    """Try configured OpenAI-compatible providers in priority order."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.providers = self._build_providers()

    def _build_providers(self) -> list[ProviderConfig]:
        available = {
            "openrouter": ProviderConfig(
                "openrouter", self.settings.openrouter_api_key,
                self.settings.openrouter_base_url, self.settings.openrouter_model
            ),
            "groq": ProviderConfig(
                "groq", self.settings.groq_api_key,
                self.settings.groq_base_url, self.settings.groq_model
            ),
            "nvidia": ProviderConfig(
                "nvidia", self.settings.nvidia_api_key,
                self.settings.nvidia_base_url, self.settings.nvidia_model
            ),
        }
        return [
            available[name]
            for name in self.settings.ordered_providers()
            if name in available
            and available[name].api_key
            and available[name].model
        ]

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.4,
        max_tokens: int = 5000,
    ) -> ProviderResult:
        failures: list[str] = []
        attempts = 0

        for provider in self.providers:
            if attempts >= self.settings.max_provider_attempts:
                break
            attempts += 1
            try:
                client = AsyncOpenAI(
                    api_key=provider.api_key,
                    base_url=provider.base_url,
                    timeout=self.settings.request_timeout_seconds,
                    max_retries=0,
                )
                response: Any = await client.chat.completions.create(
                    model=provider.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                content = response.choices[0].message.content
                if not content or not content.strip():
                    raise ValueError("Provider returned an empty response")
                return ProviderResult(
                    content=content.strip(),
                    provider=provider.name,
                    model=provider.model,
                )
            except Exception as exc:
                failures.append(f"{provider.name}: {type(exc).__name__}: {exc}")

        if not self.providers:
            failures.append("No provider is configured. Add API keys and model IDs to .env.")
        raise AllProvidersFailed(failures)
