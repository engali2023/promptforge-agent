from app.config import Settings
from app.providers.router import FREE_MODEL_ROUTE, ModelRouter
from app.schemas import ProviderCredentials


def test_browser_credentials_always_use_automatic_free_route():
    credentials = ProviderCredentials(
        openrouter_api_key="or-test-key",
        openrouter_model="some/paid-model",
        groq_api_key="groq-test-key",
        groq_model="some/groq-model",
        nvidia_api_key="nv-test-key",
        nvidia_model="some/nvidia-model",
        provider_order=["groq", "nvidia", "openrouter"],
    )
    router = ModelRouter(Settings(), credentials)

    assert len(router.providers) == 1
    assert router.providers[0].name == "openrouter"
    assert router.providers[0].model == FREE_MODEL_ROUTE == "openrouter/free"
    assert router.providers[0].base_url == "https://openrouter.ai/api/v1"


def test_no_openrouter_key_means_no_paid_or_unverified_fallback():
    credentials = ProviderCredentials(
        groq_api_key="groq-test-key",
        groq_model="groq/model",
        nvidia_api_key="nv-test-key",
        nvidia_model="nvidia/model",
    )
    settings = Settings(
        openrouter_api_key="server-openrouter-secret",
        groq_api_key="server-groq-secret",
        groq_model="groq/server-model",
    )
    router = ModelRouter(settings, credentials)

    assert router.providers == []


def test_self_hosted_server_key_uses_same_free_route():
    settings = Settings(
        openrouter_api_key="server-openrouter-key",
        openrouter_model="some/paid-model",
    )
    router = ModelRouter(settings)

    assert len(router.providers) == 1
    assert router.providers[0].model == "openrouter/free"
