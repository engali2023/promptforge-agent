from app.config import Settings
from app.providers.router import (
    COHERE_FREE_MODELS,
    FREE_MODEL_ROUTE,
    GROQ_FREE_MODELS,
    NVIDIA_FREE_MODELS,
    ModelRouter,
)
from app.schemas import ProviderCredentials


def test_browser_credentials_configure_all_four_providers_in_priority_order():
    credentials = ProviderCredentials(
        openrouter_api_key="or-test-key",
        openrouter_model="some/paid-model",
        groq_api_key="groq-test-key",
        groq_model="some/paid-model",
        nvidia_api_key="nv-test-key",
        nvidia_model="some/paid-model",
        cohere_api_key="cohere-test-key",
        cohere_model="some/paid-model",
        provider_order=["groq", "nvidia", "cohere", "openrouter"],
    )
    router = ModelRouter(Settings(), credentials)

    assert [p.name for p in router.providers] == [
        "groq", "nvidia", "cohere", "openrouter"
    ]
    assert all(p.base_url.startswith("https://") for p in router.providers)
    assert router.providers[-1].model == FREE_MODEL_ROUTE


def test_free_model_allowlists_are_explicit_and_never_user_selected():
    assert FREE_MODEL_ROUTE == "openrouter/free"
    assert GROQ_FREE_MODELS == (
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
    )
    assert NVIDIA_FREE_MODELS == ("nvidia/nemotron-3.5-super-vl-120b-a12b",)
    assert COHERE_FREE_MODELS == ("command-a-03-2025",)


def test_empty_browser_credentials_do_not_fall_back_to_server_keys():
    credentials = ProviderCredentials(
        groq_api_key="",
        nvidia_api_key="",
        cohere_api_key="",
        openrouter_api_key="",
    )
    settings = Settings(
        openrouter_api_key="server-secret",
        groq_api_key="server-groq-secret",
        nvidia_api_key="server-nvidia-secret",
        cohere_api_key="server-cohere-secret",
    )
    router = ModelRouter(settings, credentials)

    assert router.providers == []


def test_environment_credentials_include_cohere_and_all_providers():
    settings = Settings(
        openrouter_api_key="or-key",
        groq_api_key="groq-key",
        nvidia_api_key="nvidia-key",
        cohere_api_key="cohere-key",
        provider_order="cohere,nvidia,groq,openrouter",
    )
    router = ModelRouter(settings)

    assert [p.name for p in router.providers] == [
        "cohere", "nvidia", "groq", "openrouter"
    ]
