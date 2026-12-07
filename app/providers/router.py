from dataclasses import dataclass
from typing import Any

import httpx
from openai import AsyncOpenAI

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
        super().__init__("All configured free-model providers failed: " + "; ".join(failures))


def _provider_error(exc: Exception) -> str:
    """Return actionable, bounded provider diagnostics without exposing credentials."""
    response = getattr(exc, "response", None)
    status = getattr(response, "status_code", None)
    detail = getattr(exc, "body", None)
    if not detail and response is not None:
        try:
            detail = response.text
        except Exception:
            detail = None
    if isinstance(detail, dict):
        error = detail.get("error", detail)
        if isinstance(error, dict):
            detail = error.get("message") or error.get("code") or str(error)
        else:
            detail = str(error)
    if detail:
        clean = " ".join(str(detail).split())[:280]
        return f"HTTP {status}: {clean}" if status else clean
    return f"HTTP {status}" if status else type(exc).__name__


PROVIDER_BASE_URLS = {
    "openrouter": "https://openrouter.ai/api/v1",
    "groq": "https://api.groq.com/openai/v1",
    "nvidia": "https://integrate.api.nvidia.com/v1",
    "cohere": "https://api.cohere.com/v2",
}

FREE_MODEL_ROUTE = "openrouter/free"
# Groq free-plan models are allowlisted from the provider's published free-plan
# rate-limit table. The live /models catalogue is intersected with this list.
GROQ_FREE_MODELS = (
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
)
# NVIDIA marks this hosted endpoint as a Free Endpoint in its API catalog.
NVIDIA_FREE_MODELS = ("nvidia/nemotron-3.5-super-vl-120b-a12b",)
# Cohere's Command A+ model is listed as free until rate limits are reached.
COHERE_FREE_MODELS = ("command-a-03-2025",)


class ModelRouter:
    """Free-only provider router with live availability checks and fixed model allowlists."""

    def __init__(
        self,
        settings: Settings,
        credentials: ProviderCredentials | None = None,
    ):
        self.settings = settings
        self.credentials = credentials
        self.providers = self._build_providers()

    def _build_providers(self) -> list[ProviderConfig]:
        if self.credentials is None:
            keys = {
                "openrouter": self.settings.openrouter_api_key,
                "groq": self.settings.groq_api_key,
                "nvidia": self.settings.nvidia_api_key,
                "cohere": getattr(self.settings, "cohere_api_key", ""),
            }
            order = self.settings.ordered_providers()
        else:
            keys = {
                "openrouter": self.credentials.openrouter_api_key,
                "groq": self.credentials.groq_api_key,
                "nvidia": self.credentials.nvidia_api_key,
                "cohere": self.credentials.cohere_api_key,
            }
            order = self.credentials.provider_order

        providers = []
        for name in order:
            key = keys.get(name, "")
            if not key:
                continue
            providers.append(
                ProviderConfig(
                    name=name,
                    api_key=key,
                    base_url=PROVIDER_BASE_URLS[name],
                    model=FREE_MODEL_ROUTE if name == "openrouter" else "",
                )
            )
        return providers

    async def _models_for(self, provider: ProviderConfig) -> list[str]:
        if provider.name == "openrouter":
            return [FREE_MODEL_ROUTE]
        if provider.name == "nvidia":
            return list(NVIDIA_FREE_MODELS)
        if provider.name == "cohere":
            return list(COHERE_FREE_MODELS)
        if provider.name == "groq":
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    f"{provider.base_url}/models",
                    headers={"Authorization": f"Bearer {provider.api_key}"},
                )
                response.raise_for_status()
                available = {
                    item.get("id")
                    for item in response.json().get("data", [])
                    if isinstance(item, dict)
                }
            return [model for model in GROQ_FREE_MODELS if model in available]
        return []

    async def _complete_openai_compatible(
        self,
        provider: ProviderConfig,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        client = AsyncOpenAI(
            api_key=provider.api_key,
            base_url=provider.base_url,
            timeout=self.settings.request_timeout_seconds,
            max_retries=0,
        )
        try:
            response: Any = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = response.choices[0].message.content
            if not content or not content.strip():
                raise ValueError("empty response")
            actual_model = getattr(response, "model", None) or model
            return ProviderResult(content.strip(), provider.name, actual_model)
        finally:
            await client.close()

    async def _complete_cohere(
        self,
        provider: ProviderConfig,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> ProviderResult:
        async with httpx.AsyncClient(
            timeout=self.settings.request_timeout_seconds
        ) as client:
            response = await client.post(
                f"{provider.base_url}/chat",
                headers={
                    "Authorization": f"Bearer {provider.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            response.raise_for_status()
            payload = response.json()
        parts = payload.get("message", {}).get("content", [])
        content = "\n".join(
            part.get("text", "") for part in parts if isinstance(part, dict)
        ).strip()
        if not content:
            raise ValueError("empty Cohere response")
        return ProviderResult(content, provider.name, model)

    async def complete(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.4,
        max_tokens: int = 5000,
    ) -> ProviderResult:
        failures: list[str] = []
        for provider in self.providers:
            try:
                models = await self._models_for(provider)
                if not models:
                    failures.append(f"{provider.name}: no approved free model currently available")
                    continue
                for model in models:
                    try:
                        if provider.name == "cohere":
                            return await self._complete_cohere(
                                provider, model, messages, temperature, max_tokens
                            )
                        return await self._complete_openai_compatible(
                            provider, model, messages, temperature, max_tokens
                        )
                    except Exception as exc:
                        failures.append(f"{provider.name}/{model}: {_provider_error(exc)}")
            except Exception as exc:
                failures.append(f"{provider.name}: {_provider_error(exc)}")

        if not self.providers:
            failures.append("No provider API keys configured. Add at least one free-tier key.")
        raise AllProvidersFailed(failures)
