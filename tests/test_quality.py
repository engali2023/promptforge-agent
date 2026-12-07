from app.services.quality import evaluate_prompt


def test_short_prompt_does_not_pass():
    report = evaluate_prompt("A nice photo.", "generic")
    assert report.score < 95
    assert report.passed is False


def test_detailed_prompt_scores_higher():
    prompt = """
    Create a cinematic product photograph of the subject in a refined studio scene.
    Use a balanced composition, clear foreground and background separation, and precise framing.
    Camera: full-frame camera with a 50mm lens and shallow depth of field.
    Lighting: soft directional key light with controlled shadows and warm color palette.
    Visual style: premium editorial aesthetic with realistic materials and coherent atmosphere.
    Preserve the product shape and consistent details. Avoid text, distortion, and visual clutter.
    """
    report = evaluate_prompt(prompt, "generic")
    assert report.score > 50
    assert report.criteria["composition"] == 15
