# PromptForge Agent

**From Ideas to Production-Ready Prompts.**

An autonomous multi-agent creative prompt-engineering system that creates production-ready text prompts for image, video, photography, advertising, and design workflows.

> PromptForge generates text only. It does not generate images, videos, or audio.

## Features
- FastAPI backend and browser UI.
- Specialist agents: Creative Director, Art Director, Composition Expert, Cinematographer, Prompt Engineer, Critic, and Refiner.
- 110-card Composition Frames Atlas.
- Platform guidance for Midjourney, FLUX, Stable Diffusion, Google Flow/Veo, Sora, Runway, Adobe Firefly, and generic prompts.
- Reverse-engineering and refinement of existing prompts.
- **Strict free-only AI routing:** OpenRouter `openrouter/free` automatically selects a free model for every LLM call.
- Browser-local OpenRouter API key storage; no user accounts and no server-side key vault.
- Provider connection test and Markdown/JSON exports.
- Vercel deployment configuration.

## Automatic free-only model selection
PromptForge always sends `openrouter/free` to OpenRouter. The model is selected dynamically by OpenRouter for each request from its free-model pool. Users do not need to choose or maintain model IDs. The server ignores any submitted model ID and does not fall back to paid model IDs.

Groq and NVIDIA keys/model IDs are not used in this strict free-only release because the free status of arbitrary model IDs cannot be safely assumed. This avoids accidental paid inference. A valid OpenRouter API key is required. OpenRouter may impose rate limits or have no compatible free model available for a particular request; in that case PromptForge reports the failure rather than switching to a paid model. Free model availability and quotas can change.

## Browser-local API key (no accounts)
Open Provider Settings in the web app, enter your OpenRouter API key, and save on this device. The key is stored in this browser profile's localStorage and sent to the backend only with requests. The backend does not persist or return the key.

**Security:** localStorage is not an encrypted vault. Same-origin JavaScript, XSS, malicious extensions, or anyone with access to this browser profile may be able to read keys. Use HTTPS, do not use shared devices, and clear local settings when finished. Never share screenshots containing keys. This application does not currently provide per-user quotas or abuse protection.

## Run locally
Requires Python 3.12+.

    git clone https://github.com/engali2023/promptforge-agent.git
    cd promptforge-agent
    python -m venv .venv

Activate:
- Windows PowerShell: .venv\Scripts\Activate.ps1
- macOS/Linux: source .venv/bin/activate

Install and run:

    pip install -e ".[dev]"
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000/ and API docs at http://127.0.0.1:8000/docs.

## Deploy to Vercel
The repository contains vercel.json, .python-version (3.12), and a FastAPI entrypoint declaration in pyproject.toml.

1. Push the repository to GitHub.
2. In Vercel choose Add New → Project and import engali2023/promptforge-agent.
3. Keep the project root at the repository root.
4. Do not set a custom build command or output directory.
5. Deploy, then verify /health and open the root URL.
6. Enter your OpenRouter key in Provider Settings. No provider API key is required as a Vercel environment variable for browser BYOK operation.

The Vercel function requests up to 300 seconds. Actual maximum duration depends on your Vercel plan and current compute settings. The pipeline makes multiple sequential model calls and may time out when free providers are slow or rate-limited.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Browser interface |
| GET | /health | Health check |
| GET | /api/v1/providers | Free-only routing policy |
| POST | /api/v1/providers/test | Test OpenRouter free-model route |
| GET | /api/v1/knowledge/composition-frames | List composition atlas |
| GET | /api/v1/knowledge/platforms | Platform profiles |
| POST | /api/v1/prompts/generate | Generate final prompt |
| POST | /api/v1/prompts/reverse-engineer | Analyze and improve a prompt |
| POST | /api/v1/prompts/export/markdown | Export Markdown |
| POST | /api/v1/prompts/export/json | Export JSON |

## Tests

    pytest -q
    ruff check .

## Notes
- Free model availability, rate limits, and provider terms change.
- The quality score is a completeness heuristic, not an objective aesthetic guarantee.
- No image upload or visual inspection is implemented; reference observations are text-only.
- Treat model output as untrusted and never execute it as code.
- No license has been selected; standard copyright applies.
