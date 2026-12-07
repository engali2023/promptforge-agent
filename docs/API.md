# API Reference

Base URL: your Vercel deployment URL or http://127.0.0.1:8000

## Strict automatic free-model routing
PromptForge uses only the OpenRouter `openrouter/free` router. The server forces this model ID for every LLM request, regardless of any model value supplied by the browser or API caller. OpenRouter dynamically selects a compatible free model for each request. Paid model IDs are not used as fallback.

- GET /api/v1/providers — returns the free-only policy and supported BYOK provider.
- POST /api/v1/providers/test — accepts an OpenRouter API key and tests the automatic free route. The model field is retained for client compatibility but is not used for routing.

## Generate
POST /api/v1/prompts/generate

Usual request fields:
- idea, domain, target_platform, language
- aspect_ratio, duration_seconds
- constraints, reference_context

Optional provider_credentials:

    {
      "openrouter_api_key": "YOUR_KEY",
      "openrouter_model": "openrouter/free",
      "provider_order": ["openrouter"]
    }

The browser interface stores the key locally and attaches it to generation and reverse-engineering requests. The backend uses it only for the current request and does not persist it. Any submitted model ID and provider order are ignored by the strict free-only router.

## Reverse-engineer
POST /api/v1/prompts/reverse-engineer

Fields: existing_prompt, improvement_goal, target_platform, language, constraints, and optional provider_credentials.

## Knowledge and exports
- GET /api/v1/knowledge/composition-frames
- GET /api/v1/knowledge/composition-frames?category=Product
- GET /api/v1/knowledge/composition-frames/CF-001
- GET /api/v1/knowledge/platforms
- POST /api/v1/prompts/export/markdown
- POST /api/v1/prompts/export/json

## Security
Do not log or persist API keys. localStorage is readable by scripts running on the same origin; use HTTPS and protect against XSS. PromptForge does not route to paid models if the free router is unavailable.
