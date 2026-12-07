"""Conservative platform prompt guidance; avoid unsupported model-specific claims."""
from dataclasses import dataclass


@dataclass(frozen=True)
class PlatformGuide:
    key: str
    name: str
    media_type: str
    guidance: str
    cautions: str

GUIDES = {
"midjourney": PlatformGuide("midjourney","Midjourney","image","Prioritize concise visual language, subject hierarchy, composition, lighting, materials, and coherent style. Add optional parameters only when requested and verified.","Do not invent version-specific flags or guarantee character consistency."),
"flux": PlatformGuide("flux","FLUX","image","Use natural explicit descriptions with clear subjects, spatial relationships, materials, lighting, and typography instructions where relevant.","Do not assume all interfaces expose the same controls or reference features."),
"stable_diffusion": PlatformGuide("stable_diffusion","Stable Diffusion","image","Write a detailed positive prompt and, when useful, a separate negative prompt. Keep syntax configurable by model and UI.","Do not assume identical behavior across checkpoints, samplers, UIs, or extensions."),
"google_flow": PlatformGuide("google_flow","Google Flow / Veo","video","Describe coherent shots with subject, action, environment, framing, camera movement, lighting, temporal progression, and continuity. Use start/end states when useful.","Do not invent controls, durations, aspect ratios, or model capabilities. Verify selected Veo version and interface."),
"sora": PlatformGuide("sora","Sora","video","Describe scene, visible action, temporal beats, camera behavior, spatial continuity, lighting, and sound only if supported by the selected workflow.","Avoid unsupported parameters; prompt wording cannot guarantee exact motion."),
"runway": PlatformGuide("runway","Runway","video","Separate subject motion, camera motion, environment motion, and shot continuity into unambiguous instructions.","Check the selected model and workflow before using model-specific controls."),
"adobe_firefly": PlatformGuide("adobe_firefly","Adobe Firefly","image","Use clear subject, setting, visual style, composition, lighting, and commercial design intent. Separate layout requirements from visual description.","Do not claim legal clearance or usage rights based solely on a prompt."),
"generic": PlatformGuide("generic","Platform agnostic","any","Use complete natural-language instructions with explicit hierarchy, composition, technical choices, constraints, and quality requirements.","Avoid proprietary flags and syntax unless the destination platform is selected."),
}

def get_platform_guide(key: str) -> PlatformGuide:
    normalized = key.strip().lower().replace("-", "_").replace(" ", "_")
    return GUIDES.get(normalized, GUIDES["generic"])

def list_platforms() -> list[dict[str, str]]:
    return [{"key": g.key, "name": g.name, "media_type": g.media_type} for g in GUIDES.values()]
