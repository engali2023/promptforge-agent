# API Reference

Base URL: your Vercel deployment URL or http://127.0.0.1:8000

## Browser-managed providers
- GET /api/v1/providers — provider list and browser-local storage policy.
- POST /api/v1/providers/test — body fields: provider, api_key, model.

Supported provider IDs: openrouter, groq, nvidia. Server-side base URLs are fixed. Arbitrary URLs are not accepted. Browser-supplied keys are request-scoped and not persisted.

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
      "groq_api_key": "",
      "groq_model": "",
      "nvidia_api_key": "",
      "nvidia_model": "",
      "provider_order": ["openrouter", "groq", "nvidia"]
    }

The web interface builds this object from its local browser settings. If omitted, legacy environment-based credentials remain supported for self-hosted use.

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
Do not log or persist API keys. localStorage is readable by scripts running on the same origin; use HTTPS and protect against XSS. Never send credentials to arbitrary URLs.
