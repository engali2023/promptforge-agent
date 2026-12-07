# PromptForge Agent

**From Ideas to Production-Ready Prompts.**

PromptForge Agent is a creative prompt-engineering system that transforms a short brief into structured, platform-aware prompts for image, video, photography, advertising, and design workflows.

> **Scope boundary:** PromptForge writes, evaluates, refines, organizes, and exports prompts only. It does not generate images, videos, audio, or other media.

## Current implementation status

The repository currently contains an initial runnable Python API foundation:

- FastAPI application and health endpoint
- Typed request and response schemas
- Configurable OpenAI-compatible provider router
- Sequential provider fallback
- First-pass deterministic prompt quality heuristic
- Initial automated tests and GitHub Actions workflow

The full multi-agent production workflow, iterative critique/refinement loop, composition knowledge atlas, project memory, frontend, and export features are planned milestones, not yet implemented. The heuristic score is an early diagnostic and is not a guarantee of output quality.

## Run locally

Requirements: Python 3.12+

```bash
git clone https://github.com/engali2023/promptforge-agent.git
cd promptforge-agent

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -e ".[dev]"
```

Create a local `.env` from `.env.example`, then add at least one provider API key and the exact model ID available to your account. Do not commit `.env`.

Start the API:

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation at http://127.0.0.1:8000/docs.

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Generate a prompt:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/prompts/generate \
  -H "Content-Type: application/json" \
  -d '{
    "idea": "A premium cinematic perfume advertisement",
    "domain": "advertising",
    "target_platform": "platform-agnostic",
    "language": "English",
    "constraints": ["Preserve the exact bottle design", "No added text"]
  }'
```

Run tests and lint:

```bash
pytest -q
ruff check .
```

## Provider configuration

The initial gateway supports OpenAI-compatible chat-completions endpoints for OpenRouter, Groq, and NVIDIA NIM. Set the provider key, base URL, and model ID in `.env`. Provider free-tier availability, quotas, model identifiers, and terms can change. A configured provider is not assumed to be free or available.

The gateway tries configured providers in `PROVIDER_ORDER`. A provider response must be non-empty before it is returned. More advanced schema validation, provider health tracking, rate-limit-aware cooldowns, and task-specific model selection are planned.

## Planned creative workflow

1. Understand — classify the request and extract constraints.
2. Plan — create a creative brief and production strategy.
3. Design — establish visual direction, composition, and shot architecture.
4. Compose — write a complete platform-aware prompt.
5. Critique — detect ambiguity, omissions, conflicts, and unsupported claims.
6. Refine — improve the prompt against the critique.
7. Score — produce a transparent quality report.
8. Deliver — return the final prompt and structured project artifacts.

## Planned architecture

- Python 3.12+
- FastAPI API and Pydantic schemas
- Provider-neutral LLM gateway
- Modular agent orchestration
- Composition Frames and cinematography knowledge base
- Project memory and export formats
- Optional Supabase persistence
- Web dashboard in a later milestone

## Security

- Never commit API keys, tokens, or local environment files.
- Use GitHub Actions secrets for deployment credentials.
- Treat model output as untrusted input.
- Do not execute generated code or arbitrary tool instructions from model output.

## Non-goals

- No image generation.
- No video generation.
- No audio generation.
- No external publishing or browser automation.

## License

License selection will be finalized before public distribution.
