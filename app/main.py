from fastapi import FastAPI, HTTPException

from app.config import get_settings
from app.providers.router import AllProvidersFailed, ModelRouter
from app.schemas import PromptRequest, PromptResponse
from app.services.quality import evaluate_prompt


app = FastAPI(
    title="PromptForge Agent",
    description="Autonomous creative prompt engineering. Prompt generation only; no media generation.",
    version="0.1.0",
)


SYSTEM_PROMPT = """You are PromptForge Agent, a senior creative prompt engineer and production director.
Your only deliverable is text: professional prompts and supporting creative documents.
Never claim to generate, render, create, or export image, video, or audio media.
Turn the user's idea into one complete, precise, production-ready prompt.
Use only relevant technical details. Do not invent platform capabilities or unsupported parameters.
When relevant, specify subject, context, visual hierarchy, composition, framing, camera and lens,
lighting, color palette, materials, atmosphere, style, continuity, constraints, and negative guidance.
Resolve contradictions. Preserve every explicit user constraint.
Write the final prompt in the requested language. Return the prompt itself, not an explanation."""


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "promptforge-agent"}


@app.post("/api/v1/prompts/generate", response_model=PromptResponse)
async def generate_prompt(request: PromptRequest) -> PromptResponse:
    settings = get_settings()
    router = ModelRouter(settings)

    user_message = f"""Create a final professional prompt from this brief.

Domain: {request.domain}
Target platform: {request.target_platform}
Output language: {request.language}
Aspect ratio: {request.aspect_ratio or "Choose only if appropriate"}
Duration: {request.duration_seconds or "Not applicable or unspecified"}
Constraints:
{chr(10).join("- " + item for item in request.constraints) or "- No additional constraints"}

Reference context:
{request.reference_context or "None"}

User idea:
{request.idea}

Return only the complete final prompt. Make it specific, coherent, and directly usable."""

    try:
        result = await router.complete([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ])
    except AllProvidersFailed as exc:
        raise HTTPException(status_code=503, detail={
            "message": "No configured model provider is currently available.",
            "failures": exc.failures,
        }) from exc

    quality = evaluate_prompt(result.content, request.target_platform)
    return PromptResponse(
        final_prompt=result.content,
        domain=request.domain,
        target_platform=request.target_platform,
        language=request.language,
        quality=quality,
        provider=result.provider,
        model=result.model,
        refinement_rounds=0,
        notes=[
            "The current quality score is a deterministic heuristic baseline.",
            "No image, video, or audio generation is performed.",
        ],
    )
