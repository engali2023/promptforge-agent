# PromptForge Agent

**From Ideas to Production-Ready Prompts.**

An autonomous multi-agent creative prompt-engineering system that creates production-ready text prompts for image, video, photography, advertising, and design workflows.

> PromptForge creates text prompts and creative production documents only. It does not generate images, video, or audio.

## Features
- FastAPI backend and responsive bilingual Arabic/English UI with RTL/LTR.
- Fullscreen mode and persistent text-size controls.
- Specialist workflow: Creative Director, Art Director, Composition Expert, Cinematographer, Prompt Engineer, Critic, Refiner.
- 110-card Composition Frames Atlas.
- Browser-local API keys for OpenRouter, Groq, NVIDIA NIM, and Cohere. No user accounts.
- Provider priority and sequential fallback.
- Fixed provider endpoints and fixed free-tier model routes; no user-supplied model IDs.
- Connection tests and Markdown/JSON exports.

## Free-only model routing
The router uses fixed model routes and never accepts an arbitrary model ID from the browser:
- OpenRouter: `openrouter/free` automatic free-model router.
- Groq: checks the live `/models` catalogue, then intersects it with the configured free-plan model allowlist.
- NVIDIA NIM: one explicitly configured free hosted endpoint allowlist entry.
- Cohere: Cohere Chat v2 with the configured trial/free-tier model.

**Important:** free access is account- and plan-dependent. A published model price of $0 does not necessarily mean that a user's API key has free quota. Providers can change rate limits, free model eligibility, trial allowances, or hosted endpoint access. PromptForge tests each credential and falls back to the next configured provider on errors, but it cannot guarantee that a provider will not bill an account if that account has enabled paid usage. Review each provider's current dashboard and billing settings and set spend limits/disable paid overages before using the key. The application never silently selects a paid model ID.

## Browser-local keys
Enter the keys in Provider Settings. Keys are saved in this browser profile's localStorage and sent with each request over HTTPS; the server does not persist them. localStorage is not an encrypted vault and can be read by same-origin JavaScript, browser extensions, or anyone with access to the browser profile. Use a trusted device and HTTPS. Do not use shared browsers. Clearing local keys removes the browser copy.

## Run locally
Requires Python 3.12+.

    git clone https://github.com/engali2023/promptforge-agent.git
    cd promptforge-agent
    python -m venv .venv
    pip install -e ".[dev]"
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000/ and API docs at http://127.0.0.1:8000/docs.

## Vercel
The repository includes `vercel.json`, `.python-version` (3.12), and a FastAPI entrypoint declaration in `pyproject.toml`.
1. Import `engali2023/promptforge-agent` into Vercel.
2. Keep project root at repository root.
3. Do not set a custom build command or output directory.
4. Deploy and verify `/health`.
5. Add provider keys through the browser UI. No provider API key is required as a Vercel environment variable in browser BYOK mode.

The Vercel function is configured for up to 300 seconds, subject to plan and current runtime limits. Multi-agent generation makes sequential LLM calls and may exceed function duration on slow or rate-limited free providers.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Browser interface |
| GET | /health | Health check |
| GET | /api/v1/providers | Supported providers and free-only policy |
| POST | /api/v1/providers/test | Test one provider credential |
| POST | /api/v1/prompts/generate | Generate final prompt |
| POST | /api/v1/prompts/reverse-engineer | Analyze and improve existing prompt |
| GET | /api/v1/knowledge/composition-frames | List composition atlas |
| GET | /api/v1/knowledge/platforms | Platform profiles |
| POST | /api/v1/prompts/export/markdown | Export Markdown |
| POST | /api/v1/prompts/export/json | Export JSON |

## Tests

    pytest -q
    ruff check .

## Credit
**Idea by Engineer Ali Moojid Abbas.**

No license has been selected; standard copyright applies.
