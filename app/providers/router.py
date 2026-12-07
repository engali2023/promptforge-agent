from dataclasses import dataclass
from typing import Any

from openai import APIError, AsyncOpenAI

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
    """Sequential fallback across configured OpenAI-compatible chat endpoints."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.providers = self._build_providers()

    def _build_providers(self) -> list[ProviderConfig]:
        available = {
            "openrouter": ProviderConfig(
                "openrouter",
                self.settings.openrouter_api_key,
                self.settings.openrouter_base_url,
                self.settings.openrouter_model,
            ),
            "groq": ProviderConfig(
                "groq",
                self.settings.groq_api_key,
                self.settings.groq_base_url,
                self.settings.groq_model,
            ),
            "nvidia": ProviderConfig(
                "nvidia",
                self.settings.nvidia_api_key,
                self.settings.nvidia_base_url,
                self.settings.nvidia_model,
            ),
        }
        seen: set[str] = set()
        ordered: list[ProviderConfig] = []
        for name in self.settings.ordered_providers():
            provider = available.get(name)
            if (
                provider
                and provider.api_key
                and provider.model
                and name not in seen
            ):
                ordered.append(provider)
                seen.add(name)
        return ordered

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.4,
        max_tokens: int = 5000,
    ) -> ProviderResult:
        failures: list[str] = []
        for attempt, provider in enumerate(self.providers, start=1):
            if attempt > max(1, self.settings.max_provider_attempts):
                break
            client = AsyncOpenAI(
                api_key=provider.api_key,
                base_url=provider.base_url,
                timeout=self.settings.request_timeout_seconds,
                max_retries=0,
            )
            try:
                response: Any = await client.chat.completions.create(
                    model=provider.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                content = response.choices[0].message.content
                if not content or not content.strip():
                    raise ValueError("empty response")
                return ProviderResult(content.strip(), provider.name, provider.model)
            except (APIError, ValueError, IndexError, AttributeError) as exc:
                failures.append(f"{provider.name}: {type(exc).__name__}")
            finally:
                await client.close()
        if not self.providers:
            failures.append("No provider configured: add an API key and model ID to .env.")
        raise AllProvidersFailed(failures)
