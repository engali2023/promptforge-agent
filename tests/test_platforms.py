from app.knowledge.platforms import get_platform_guide, list_platforms

def test_unknown_platform_falls_back_to_generic():
    assert get_platform_guide("not-a-platform").key == "generic"

def test_google_flow_is_video_and_has_cautions():
    guide = get_platform_guide("google_flow")
    assert guide.media_type == "video"
    assert "Do not invent" in guide.cautions

def test_registry_has_expected_platforms():
    keys = {item["key"] for item in list_platforms()}
    assert {"midjourney", "flux", "stable_diffusion", "google_flow", "sora", "runway"} <= keys
