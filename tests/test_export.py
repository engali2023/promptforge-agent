from app.services.export import export_json, export_markdown

def test_markdown_export_contains_final_prompt():
    result = export_markdown({"final_prompt":"A detailed cinematic prompt","domain":"video"})
    assert "A detailed cinematic prompt" in result
    assert "Final Prompt" in result

def test_json_export_preserves_unicode():
    result = export_json({"final_prompt":"مشهد سينمائي"})
    assert "مشهد سينمائي" in result
