# PromptForge Agent

**From Ideas to Production-Ready Prompts.**

An autonomous multi-agent creative prompt-engineering system that turns an idea into a structured, platform-aware prompt for image, video, photography, advertising, and design workflows.

> **Strict scope:** PromptForge creates text only: prompts, creative briefs, visual bibles, shot plans, critiques, quality reports, and exports. It does not generate images, videos, audio, or other media.

## Included
- FastAPI backend with typed request validation.
- Specialist workflow: Creative Director, Art Director, Composition Expert, Cinematographer, Prompt Engineer, Critic, and Refiner.
- OpenAI-compatible gateway for configured OpenRouter, Groq, and NVIDIA endpoints.
- Configurable provider priority and sequential fallback.
- 110-card Composition Frames Atlas with filtering and lookup.
- Platform guidance for Midjourney, FLUX, Stable Diffusion, Google Flow/Veo, Sora, Runway, Adobe Firefly, and generic prompts.
- Deterministic completeness diagnostics plus LLM critique/refinement.
- Prompt reverse-engineering endpoint and web form for auditing and improving existing text prompts.
- JSON and Markdown exports.
- Lightweight browser interface at `/app/`.
- GitHub Actions CI and automated tests.

## Explicit exclusions
No image, video, or audio generation. No direct image upload or visual inspection in this release; reference analysis uses text observations. Persistent project memory and user accounts are not included yet. Free tiers, quotas, and model identifiers can change.

## Quick start
Requires Python 3.12+.

    git clone https://github.com/engali2023/promptforge-agent.git
    cd promptforge-agent
    python -m venv .venv

Activate:
- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install:

    pip install -e ".[dev]"

Copy `.env.example` to `.env` and add at least one provider API key plus its exact currently available model ID. Never commit `.env`.

Run:

    uvicorn app.main:app --reload

Open the browser interface at http://127.0.0.1:8000/app/ and API docs at http://127.0.0.1:8000/docs.

## Example request

    curl -X POST http://127.0.0.1:8000/api/v1/prompts/generate \
      -H "Content-Type: application/json" \
      -d '{
        "idea": "A premium cinematic perfume advertisement",
        "domain": "advertising",
        "target_platform": "google_flow",
        "language": "English",
        "duration_seconds": 15,
        "constraints": ["Preserve exact bottle design", "No added text"]
      }'

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Service information |
| GET | /health | Health check |
| GET | /api/v1/knowledge/composition-frames | List/filter atlas |
| GET | /api/v1/knowledge/composition-frames/{frame_id} | Get atlas card |
| GET | /api/v1/knowledge/platforms | Platform profiles |
| GET | /api/v1/models/status | Configured providers |
| POST | /api/v1/prompts/generate | Run multi-agent workflow |
| POST | /api/v1/prompts/reverse-engineer | Analyze and improve an existing text prompt |
| POST | /api/v1/prompts/export/markdown | Export Markdown |
| POST | /api/v1/prompts/export/json | Export JSON |

## Provider configuration
Configure credentials and model IDs in `.env`:
- `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`
- `GROQ_API_KEY`, `GROQ_MODEL`
- `NVIDIA_API_KEY`, `NVIDIA_MODEL`
- `PROVIDER_ORDER=openrouter,groq,nvidia`

Only providers with both a key and model ID are attempted. A provider's model list does not imply that a model is free or enabled for your account. Verify current terms, quotas, model availability, and rate limits with the provider.

## Workflow and quality
Specialist agents plan, establish visual direction, select composition, define cinematography, write a final prompt, critique it, and refine it for the configured rounds. The numeric score is a deterministic completeness heuristic, not an objective aesthetic judgment or a promise of a particular score. Review the critique and final prompt before use.

## Tests

    pytest -q
    ruff check .

See [Architecture](docs/ARCHITECTURE.md) and [API](docs/API.md).

## Security
Do not commit secrets. Add authentication, request limits, and abuse protection before exposing the API publicly. Treat model output as untrusted; never execute it as code.

## License
No license has been selected. Until one is added, standard copyright applies; do not assume the repository is open-source licensed.
