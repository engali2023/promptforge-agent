"""Sequential multi-agent orchestration for text-only prompt engineering."""
from dataclasses import dataclass

from app.agents import prompts as instructions
from app.knowledge.composition_frames import select_frames
from app.knowledge.platforms import get_platform_guide
from app.providers.router import ModelRouter
from app.schemas import PromptRequest
from app.services.quality import evaluate_prompt


@dataclass
class PipelineResult:
    final_prompt: str
    provider: str
    model: str
    refinement_rounds: int
    quality: dict
    artifacts: dict[str, str]
    notes: list[str]


class CreativePromptPipeline:
    def __init__(self, router: ModelRouter, max_refinement_rounds: int = 2):
        self.router = router
        self.max_refinement_rounds = max(0, min(max_refinement_rounds, 4))

    async def _ask(self, system: str, user: str, max_tokens: int = 4500):
        return await self.router.complete(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.35,
            max_tokens=max_tokens,
        )

    async def run(self, request: PromptRequest) -> PipelineResult:
        guide = get_platform_guide(request.target_platform)
        atlas = select_frames(request.domain, request.idea, limit=18)
        atlas_context = "\n".join(
            f'{card["id"]} | {card["category"]} | {card["name"]}: '
            f'{card["use_when"]} {card["prompt_instruction"]}'
            for card in atlas
        )
        constraints = "\n".join(f"- {item}" for item in request.constraints) or "None"
        brief = f"""IDEA:
{request.idea}
DOMAIN: {request.domain}
TARGET PLATFORM: {guide.name}
OUTPUT LANGUAGE: {request.language}
ASPECT RATIO: {request.aspect_ratio or "Not specified"}
DURATION: {request.duration_seconds or "Not specified"}
USER CONSTRAINTS:
{constraints}
REFERENCE OBSERVATIONS (user-provided text only):
{request.reference_context or "None"}
PLATFORM GUIDANCE:
{guide.guidance}
CAUTIONS:
{guide.cautions}"""
        stages: dict[str, str] = {}
        calls = []

        result = await self._ask(instructions.CREATIVE_DIRECTOR, brief)
        stages["creative_brief"] = result.content
        calls.append(result)

        result = await self._ask(
            instructions.ART_DIRECTOR,
            brief + "\n\nCREATIVE BRIEF:\n" + stages["creative_brief"],
        )
        stages["visual_bible"] = result.content
        calls.append(result)

        result = await self._ask(
            instructions.COMPOSITION_EXPERT,
            brief
            + "\n\nCREATIVE BRIEF:\n"
            + stages["creative_brief"]
            + "\n\nCOMPOSITION ATLAS (choose relevant card IDs):\n"
            + atlas_context,
        )
        stages["composition_plan"] = result.content
        calls.append(result)

        result = await self._ask(
            instructions.CINEMATOGRAPHER,
            brief
            + "\n\nVISUAL BIBLE:\n"
            + stages["visual_bible"]
            + "\n\nCOMPOSITION PLAN:\n"
            + stages["composition_plan"],
        )
        stages["camera_plan"] = result.content
        calls.append(result)

        assembled = (
            brief
            + "\n\nCREATIVE BRIEF:\n"
            + stages["creative_brief"]
            + "\n\nVISUAL BIBLE:\n"
            + stages["visual_bible"]
            + "\n\nCOMPOSITION PLAN:\n"
            + stages["composition_plan"]
            + "\n\nCAMERA PLAN:\n"
            + stages["camera_plan"]
        )
        result = await self._ask(instructions.PROMPT_ENGINEER, assembled, 6500)
        candidate = result.content
        calls.append(result)

        critique_text = ""
        rounds = 0
        report = evaluate_prompt(candidate, request.target_platform)
        while rounds < self.max_refinement_rounds:
            critique = await self._ask(
                instructions.CRITIC,
                brief
                + "\n\nCANDIDATE PROMPT:\n"
                + candidate
                + "\n\nDIAGNOSTIC CHECKS:\n"
                + str(report.model_dump()),
            )
            calls.append(critique)
            critique_text = critique.content
            refined = await self._ask(
                instructions.REFINER,
                brief
                + "\n\nCANDIDATE PROMPT:\n"
                + candidate
                + "\n\nCRITIQUE:\n"
                + critique_text
                + "\n\nPLATFORM GUIDANCE:\n"
                + guide.guidance,
                6500,
            )
            calls.append(refined)
            candidate = refined.content
            rounds += 1
            report = evaluate_prompt(candidate, request.target_platform)

        last = calls[-1]
        return PipelineResult(
            final_prompt=candidate,
            provider=last.provider,
            model=last.model,
            refinement_rounds=rounds,
            quality=report.model_dump(),
            artifacts=stages | {"critique": critique_text},
            notes=[
                f"Completed {len(calls)} specialist LLM calls.",
                f"Composition shortlist selected {len(atlas)} relevant cards from the 110-card atlas.",
                "The numeric score is a deterministic completeness diagnostic, not an objective quality guarantee.",
                "Reference context is text-only in this release; no media is generated or uploaded.",
            ],
        )
