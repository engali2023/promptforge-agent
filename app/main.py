from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.agents.orchestrator import CreativePromptPipeline
from app.agents.prompts import PROMPT_REVERSE_ENGINEER
from app.config import get_settings
from app.knowledge.composition_frames import get_frame, list_frames
from app.knowledge.platforms import get_platform_guide, list_platforms
from app.providers.router import AllProvidersFailed, ModelRouter
from app.schemas import (
    PromptRefineRequest,
    PromptRequest,
    ProviderCredentials,
    ProviderTestRequest,
)
from app.services.export import export_json, export_markdown
from app.services.quality import evaluate_prompt

app = FastAPI(
    title="PromptForge Agent",
    description="Autonomous creative prompt engineering. Text outputs only; no media generation.",
    version="0.5.0",
)
STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/app", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")


@app.get("/")
async def root():
    return RedirectResponse(url="/app/")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "promptforge-agent", "mode": "free-only-prompt-engineering"}


@app.get("/api/v1/knowledge/composition-frames")
async def composition_frames(category: str | None = None) -> dict:
    cards = list_frames(category)
    return {"count": len(cards), "items": cards}


@app.get("/api/v1/knowledge/composition-frames/{frame_id}")
async def composition_frame(frame_id: str) -> dict:
    card = get_frame(frame_id)
    if not card:
        raise HTTPException(status_code=404, detail="Composition frame not found")
    return card


@app.get("/api/v1/knowledge/platforms")
async def platforms() -> dict:
    items = list_platforms()
    return {"count": len(items), "items": items}


@app.get("/api/v1/providers")
async def supported_providers() -> dict:
    return {
        "storage": "browser-local",
        "mode": "free-only",
        "selection": "automatic",
        "providers": [
            {"id": "openrouter", "name": "OpenRouter", "model_policy": "openrouter/free dynamic router"},
            {"id": "groq", "name": "Groq", "model_policy": "live catalog intersected with free-plan allowlist"},
            {"id": "nvidia", "name": "NVIDIA NIM", "model_policy": "approved hosted free endpoint allowlist"},
            {"id": "cohere", "name": "Cohere", "model_policy": "Command A+ free endpoint until rate limits"},
        ],
        "note": "Provider order is configurable. The router uses only fixed free-tier model routes and never accepts arbitrary paid model IDs.",
    }


@app.post("/api/v1/providers/test")
async def test_provider(request: ProviderTestRequest) -> dict:
    credentials = ProviderCredentials(
        **{
            f"{request.provider}_api_key": request.api_key,
            "provider_order": [request.provider],
        }
    )
    router = ModelRouter(get_settings(), credentials)
    try:
        result = await router.complete(
            [{"role": "user", "content": "Reply with exactly: connection_ok"}],
            temperature=0,
            max_tokens=20,
        )
    except AllProvidersFailed as exc:
        raise HTTPException(
            status_code=502,
            detail={"message": "Free-tier provider connection failed.", "failures": exc.failures},
        ) from exc
    return {"ok": True, "provider": result.provider, "model": result.model, "mode": "free-only"}


@app.post("/api/v1/prompts/generate")
async def generate_prompt(request: PromptRequest) -> dict:
    settings = get_settings()
    pipeline = CreativePromptPipeline(
        ModelRouter(settings, request.provider_credentials),
        max_refinement_rounds=settings.max_refinement_rounds,
    )
    try:
        result = await pipeline.run(request)
    except AllProvidersFailed as exc:
        raise HTTPException(
            status_code=503,
            detail={"message": "All configured free-tier LLM providers failed.", "failures": exc.failures},
        ) from exc
    return {
        "final_prompt": result.final_prompt,
        "domain": request.domain,
        "target_platform": request.target_platform,
        "language": request.language,
        "quality": result.quality,
        "provider": result.provider,
        "model": result.model,
        "refinement_rounds": result.refinement_rounds,
        "artifacts": result.artifacts,
        "notes": result.notes,
    }


@app.post("/api/v1/prompts/reverse-engineer")
async def reverse_engineer_prompt(request: PromptRefineRequest) -> dict:
    settings = get_settings()
    router = ModelRouter(settings, request.provider_credentials)
    guide = get_platform_guide(request.target_platform)
    message = f"""TARGET PLATFORM: {guide.name}
PLATFORM GUIDANCE: {guide.guidance}
PLATFORM CAUTIONS: {guide.cautions}
OUTPUT LANGUAGE: {request.language}
IMPROVEMENT GOAL: {request.improvement_goal}
CONSTRAINTS: {request.constraints}
EXISTING PROMPT:
{request.existing_prompt}"""
    try:
        result = await router.complete(
            [
                {"role": "system", "content": PROMPT_REVERSE_ENGINEER},
                {"role": "user", "content": message},
            ],
            temperature=0.25,
            max_tokens=6500,
        )
    except AllProvidersFailed as exc:
        raise HTTPException(
            status_code=503,
            detail={"message": "All configured free-tier LLM providers failed.", "failures": exc.failures},
        ) from exc
    return {
        "analysis_and_improved_prompt": result.content,
        "target_platform": guide.name,
        "provider": result.provider,
        "model": result.model,
        "quality": evaluate_prompt(result.content, request.target_platform).model_dump(),
        "note": "Text analysis only. No image, video, or audio is generated.",
    }


@app.post("/api/v1/prompts/export/markdown", response_class=PlainTextResponse)
async def export_prompt_markdown(payload: dict) -> str:
    if not payload.get("final_prompt"):
        raise HTTPException(status_code=422, detail="final_prompt is required")
    return export_markdown(payload)


@app.post("/api/v1/prompts/export/json", response_class=PlainTextResponse)
async def export_prompt_json(payload: dict) -> str:
    if not payload.get("final_prompt"):
        raise HTTPException(status_code=422, detail="final_prompt is required")
    return export_json(payload)


@app.get("/api/v1/models/status")
async def model_status() -> dict:
    return {
        "configured_providers": [],
        "provider_order": ["openrouter", "groq", "nvidia", "cohere"],
        "mode": "free-only",
        "selection": "automatic",
        "note": "Models are selected dynamically from approved free routes during each request.",
    }
