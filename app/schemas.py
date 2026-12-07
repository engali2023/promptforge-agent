from typing import Literal

from pydantic import BaseModel, Field, field_validator

PromptDomain = Literal[
    "image", "video", "advertising", "photography",
    "graphic_design", "motion_graphics", "architecture", "general",
]

class PromptRequest(BaseModel):
    idea: str = Field(min_length=5, max_length=12000)
    domain: PromptDomain = "general"
    target_platform: str = Field(default="generic", min_length=1, max_length=120)
    language: Literal["English", "Arabic", "Bilingual"] = "English"
    aspect_ratio: str | None = Field(default=None, max_length=30)
    duration_seconds: int | None = Field(default=None, ge=1, le=3600)
    constraints: list[str] = Field(default_factory=list, max_length=50)
    reference_context: str | None = Field(default=None, max_length=12000)

    @field_validator("constraints")
    @classmethod
    def clean_constraints(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values if value.strip()]
        if any(len(value) > 1000 for value in cleaned):
            raise ValueError("Each constraint must be 1000 characters or fewer")
        return cleaned

class PromptRefineRequest(BaseModel):
    existing_prompt: str = Field(min_length=20, max_length=20000)
    improvement_goal: str = Field(default="Improve clarity, specificity, composition, and production readiness.", max_length=4000)
    target_platform: str = Field(default="generic", min_length=1, max_length=120)
    language: Literal["English", "Arabic", "Bilingual"] = "English"
    constraints: list[str] = Field(default_factory=list, max_length=50)

class QualityReport(BaseModel):
    score: int = Field(ge=0, le=100)
    criteria: dict[str, int]
    strengths: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    passed: bool

class PromptResponse(BaseModel):
    final_prompt: str
    domain: PromptDomain
    target_platform: str
    language: str
    quality: QualityReport
    provider: str
    model: str
    refinement_rounds: int = 0
    artifacts: dict[str, str] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)
