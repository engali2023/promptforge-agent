from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.config import get_settings
from app.knowledge.composition_frames import get_frame, list_frames
from app.knowledge.platforms import list_platforms
from app.providers.router import AllProvidersFailed, ModelRouter
from app.schemas import PromptRequest
from app.agents.orchestrator import CreativePromptPipeline
from app.services.export import export_json, export_markdown

app = FastAPI(
    title="PromptForge Agent",
    description="Autonomous creative prompt engineering. Text outputs only; no media generation.",
    version="0.2.0",
)

STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/app", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")


@app.get("/")
async def root():
    return {"service": "PromptForge Agent", "interface": "/app/", "api_docs": "/docs"}


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "promptforge-agent", "mode": "prompt-engineering-only"}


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


@app.post("/api/v1/prompts/generate")
async def generate_prompt(request: PromptRequest) -> dict:
    settings = get_settings()
    pipeline = CreativePromptPipeline(
        ModelRouter(settings),
        max_refinement_rounds=settings.max_refinement_rounds,
    )
    try:
        result = await pipeline.run(request)
    except AllProvidersFailed as exc:
        raise HTTPException(status_code=503, detail={
            "message": "All configured LLM providers failed.",
            "failures": exc.failures,
        }) from exc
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
    settings = get_settings()
    router = ModelRouter(settings)
    return {
        "configured_providers": [
            {"name": p.name, "model": p.model, "configured": True}
            for p in router.providers
        ],
        "provider_order": settings.ordered_providers(),
        "note": "Configuration only; live health is checked during generation.",
    }
