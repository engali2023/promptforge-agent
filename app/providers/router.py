from dataclasses import dataclass
from typing import Any

from openai import APIError, AsyncOpenAI

from app.config import Settings
from app.schemas import ProviderCredentials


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
        super().__init__("All configured free-model routes failed: " + "; ".join(failures))


PROVIDER_BASE_URLS = {
    "openrouter": "https://openrouter.ai/api/v1",
}

FREE_MODEL_ROUTE = "openrouter/free"


class ModelRouter:
    """Strict free-only routing. OpenRouter selects an available $0 model per request.

    Groq/NVIDIA credentials and arbitrary model IDs are intentionally ignored until
    their free status can be verified from an authoritative live catalog.
    """

    def __init__(
        self,
        settings: Settings,
        credentials: ProviderCredentials | None = None,
    ):
        self.settings = settings
        self.credentials = credentials
        self.providers = self._build_providers()

    def _build_providers(self) -> list[ProviderConfig]:
        if self.credentials is not None:
            api_key = self.credentials.openrouter_api_key
        else:
            api_key = self.settings.openrouter_api_key

        if not api_key:
            return []

        return [
            ProviderConfig(
                name="openrouter",
                api_key=api_key,
                base_url=PROVIDER_BASE_URLS["openrouter"],
                model=FREE_MODEL_ROUTE,
            )
        ]

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.4,
        max_tokens: int = 5000,
    ) -> ProviderResult:
        failures: list[str] = []
        for provider in self.providers:
            client = AsyncOpenAI(
                api_key=provider.api_key,
                base_url=provider.base_url,
                timeout=self.settings.request_timeout_seconds,
                max_retries=0,
            )
            try:
                response: Any = await client.chat.completions.create(
                    model=FREE_MODEL_ROUTE,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                content = response.choices[0].message.content
                if not content or not content.strip():
                    raise ValueError("empty response")
                actual_model = getattr(response, "model", None) or FREE_MODEL_ROUTE
                return ProviderResult(content.strip(), provider.name, actual_model)
            except (APIError, ValueError, IndexError, AttributeError) as exc:
                failures.append(f"{provider.name}: {type(exc).__name__}")
            finally:
                await client.close()

        if not self.providers:
            failures.append(
                "No OpenRouter API key configured. Add an OpenRouter key to use the automatic free-model router."
            )
        raise AllProvidersFailed(failures)
