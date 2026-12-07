"""Transparent prompt completeness diagnostics; not an aesthetic guarantee."""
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

KEYWORDS = {
    "subject_and_context": ("subject", "product", "character", "scene", "الموضوع", "المنتج", "الشخصية", "المشهد"),
    "composition": ("composition", "framing", "foreground", "background", "shot", "التكوين", "التأطير", "المقدمة", "الخلفية", "اللقطة"),
    "lighting_and_color": ("lighting", "light", "color", "palette", "الإضاءة", "الضوء", "الألوان", "لوحة الألوان"),
    "camera_and_technical_detail": ("camera", "lens", "focal", "angle", "depth of field", "الكاميرا", "العدسة", "الزاوية", "عمق المجال"),
    "style_direction": ("style", "aesthetic", "visual direction", "cinematic", "الأسلوب", "الطابع البصري", "سينمائي"),
    "constraints_and_consistency": ("preserve", "consistent", "avoid", "do not", "حافظ", "ثبات", "تجنب", "لا تضف", "لا تقم"),
}

def evaluate_prompt(prompt: str, target_platform: str) -> QualityReport:
    text = prompt.casefold()
    checks = {
        "goal_clarity": len(prompt.strip()) >= 120,
        "subject_and_context": any(k in text for k in KEYWORDS["subject_and_context"]),
        "composition": any(k in text for k in KEYWORDS["composition"]),
        "lighting_and_color": any(k in text for k in KEYWORDS["lighting_and_color"]),
        "camera_and_technical_detail": any(k in text for k in KEYWORDS["camera_and_technical_detail"]),
        "style_direction": any(k in text for k in KEYWORDS["style_direction"]),
        "specificity": len(prompt.split()) >= 70,
        "platform_alignment": bool(target_platform.strip()),
        "constraints_and_consistency": any(k in text for k in KEYWORDS["constraints_and_consistency"]),
        "clarity_without_conflicts": not any(k in text for k in ("anything you want", "whatever looks good", "أي شيء تريده")),
    }
    scores = {key: CRITERIA[key] if checks[key] else 0 for key in CRITERIA}
    score = sum(scores.values())
    return QualityReport(
        score=score,
        criteria=scores,
        strengths=[key.replace("_", " ") for key, ok in checks.items() if ok],
        issues=[key.replace("_", " ") for key, ok in checks.items() if not ok],
        passed=score >= 95,
    )
