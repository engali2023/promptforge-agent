"""Copy-friendly text exports for prompt projects."""
import json
from datetime import UTC, datetime


def export_markdown(payload: dict) -> str:
    lines = [
        "# PromptForge Agent — Prompt Package",
        "",
        f'**Created:** {datetime.now(UTC).isoformat()}',
        f'**Domain:** {payload.get("domain", "general")}',
        f'**Platform:** {payload.get("target_platform", "generic")}',
        f'**Language:** {payload.get("language", "English")}',
        "",
        "## Final Prompt",
        "",
        payload.get("final_prompt", ""),
        "",
        "## Quality Report",
        "",
        f'**Score:** {payload.get("quality", {}).get("score", "N/A")}/100',
        "",
        "## Creative Artifacts",
        "",
    ]
    for key, value in payload.get("artifacts", {}).items():
        lines.extend([f"### {key.replace('_', ' ').title()}", "", value, ""])
    return "\n".join(lines).strip() + "\n"


def export_json(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)
