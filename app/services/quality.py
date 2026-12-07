from app.schemas import QualityReport


CRITERIA = {
    "goal_clarity": 15,
    "subject_and_context": 10,
    "composition": 15,
    "lighting_and_color": 10,
    "camera_and_technical_detail": 10,
    "style_direction": 10,
    "specificity": 10,
    "platform_alignment": 10,
    "constraints_and_consistency": 5,
    "clarity_without_conflicts": 5,
}


def evaluate_prompt(prompt: str, target_platform: str) -> QualityReport:
    """A transparent heuristic baseline, not an LLM judge or quality guarantee."""
    text = prompt.lower()
    checks = {
        "goal_clarity": len(prompt.strip()) >= 120,
        "subject_and_context": any(k in text for k in ("subject", "product", "character", "scene")),
        "composition": any(k in text for k in ("composition", "framing", "foreground", "background", "shot")),
        "lighting_and_color": any(k in text for k in ("lighting", "light", "color", "palette")),
        "camera_and_technical_detail": any(k in text for k in ("camera", "lens", "focal", "angle", "depth of field")),
        "style_direction": any(k in text for k in ("style", "aesthetic", "visual direction", "cinematic")),
        "specificity": len(prompt.split()) >= 90,
        "platform_alignment": bool(target_platform.strip()),
        "constraints_and_consistency": any(k in text for k in ("preserve", "consistent", "avoid", "do not")),
        "clarity_without_conflicts": not any(k in text for k in ("anything you want", "whatever looks good")),
    }
    scores = {
        key: (weight if checks[key] else 0)
        for key, weight in CRITERIA.items()
    }
    score = sum(scores.values())
    missing = [key.replace("_", " ") for key, passed in checks.items() if not passed]
    strengths = [key.replace("_", " ") for key, passed in checks.items() if passed]
    return QualityReport(
        score=score,
        criteria=scores,
        strengths=strengths,
        issues=missing,
        passed=score >= 95,
    )
