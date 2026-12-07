from types import SimpleNamespace

import pytest

from app.agents.orchestrator import CreativePromptPipeline
from app.schemas import PromptRequest


class FakeRouter:
    def __init__(self):
        self.calls = 0

    async def complete(self, messages, **kwargs):
        self.calls += 1
        system = messages[0]["content"].casefold()
        if "prompt engineer" in system or "final prompt editor" in system:
            text = (
                "Create a premium cinematic product scene featuring the product as the hero subject. "
                "Use balanced composition with clear foreground and background separation. "
                "Camera: 50mm lens, three-quarter angle, shallow depth of field. "
                "Lighting: soft directional key light and warm controlled reflections. "
                "Visual style: refined editorial cinematic aesthetic. "
                "Preserve the exact product shape and consistent details; avoid added text and distortion."
            )
        else:
            text = f"Stage {self.calls}: subject, composition, lighting, camera, style, and constraints."
        return SimpleNamespace(content=text, provider="mock", model="mock-model")


@pytest.mark.asyncio
async def test_pipeline_runs_agents_and_one_refinement_round():
    router = FakeRouter()
    pipeline = CreativePromptPipeline(router, max_refinement_rounds=1)
    request = PromptRequest(
        idea="A premium fragrance campaign",
        domain="advertising",
        target_platform="generic",
        language="English",
        constraints=["Preserve the bottle design"],
    )
    result = await pipeline.run(request)
    assert result.final_prompt
    assert result.refinement_rounds == 1
    assert result.provider == "mock"
    assert "visual_bible" in result.artifacts
    assert router.calls == 7
