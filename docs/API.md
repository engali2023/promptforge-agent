# API Reference

Local base URL: http://127.0.0.1:8000

## Generate a prompt
POST /api/v1/prompts/generate

Example:
```json
{
  "idea": "A cinematic premium fragrance advertisement",
  "domain": "advertising",
  "target_platform": "google_flow",
  "language": "English",
  "aspect_ratio": "9:16",
  "duration_seconds": 15,
  "constraints": ["Preserve exact product design", "No added text"],
  "reference_context": "Dark amber glass bottle with a black cap and warm studio reflections."
}
```

Domains: image, video, advertising, photography, graphic_design, motion_graphics, architecture, general.
Languages: English, Arabic, Bilingual.
The reference_context is text only. Uploaded image inspection is not implemented.

## Reverse-engineer an existing prompt
POST /api/v1/prompts/reverse-engineer

```json
{
  "existing_prompt": "A perfume bottle on a dark reflective surface...",
  "improvement_goal": "Make it a premium cinematic product campaign",
  "target_platform": "midjourney",
  "language": "English",
  "constraints": ["Preserve bottle shape"]
}
```

## Composition Atlas
- GET /api/v1/knowledge/composition-frames
- GET /api/v1/knowledge/composition-frames?category=Product
- GET /api/v1/knowledge/composition-frames/CF-001

## Other endpoints
- GET /api/v1/knowledge/platforms
- GET /api/v1/models/status
- POST /api/v1/prompts/export/markdown
- POST /api/v1/prompts/export/json

Export endpoints accept the JSON object returned by prompt generation.
