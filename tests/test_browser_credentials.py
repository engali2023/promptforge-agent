from app.config import Settings
from app.providers.router import ModelRouter
from app.schemas import ProviderCredentials


def test_browser_credentials_use_fixed_provider_urls_and_priority():
    credentials = ProviderCredentials(
        openrouter_api_key="or-test-key",
        openrouter_model="openrouter/free",
        groq_api_key="groq-test-key",
        groq_model="groq/test-model",
        nvidia_api_key="nv-test-key",
        nvidia_model="nvidia/test-model",
        provider_order=["groq", "openrouter", "nvidia"],
    )
    router = ModelRouter(Settings(), credentials)

    assert [provider.name for provider in router.providers] == [
        "groq", "openrouter", "nvidia"
    ]
    assert router.providers[0].base_url == "https://api.groq.com/openai/v1"
    assert router.providers[1].base_url == "https://openrouter.ai/api/v1"
    assert router.providers[2].base_url == "https://integrate.api.nvidia.com/v1"


def test_browser_credentials_do_not_fall_back_to_server_secrets():
    credentials = ProviderCredentials(provider_order=["openrouter", "groq", "nvidia"])
    settings = Settings(
        openrouter_api_key="server-secret",
        openrouter_model="openrouter/free",
        groq_api_key="server-groq-secret",
        groq_model="groq/model",
    )
    router = ModelRouter(settings, credentials)

    assert router.providers == []


def test_duplicate_provider_priority_is_rejected():
    try:
        ProviderCredentials(provider_order=["groq", "groq"])
    except ValueError:
        return
    raise AssertionError("duplicate provider names should be rejected")
