# PromptForge Agent

**From Ideas to Production-Ready Prompts.**

PromptForge Agent is an autonomous creative prompt-engineering system. It transforms a short creative brief into structured, platform-aware, production-ready prompts for image, video, photography, advertising, and design workflows.

> **Scope boundary:** The system writes, evaluates, refines, organizes, and exports prompts only. It does not generate images, videos, audio, or other media.

## Product goals

- Turn vague ideas into precise creative briefs.
- Build a coherent visual direction and visual bible.
- Select composition, camera, lens, lighting, color, and style guidance appropriate to the task.
- Produce complete prompts tailored to a selected target platform.
- Critique and refine prompts against explicit quality criteria.
- Keep character, product, location, and style continuity across multi-shot projects.
- Route requests across configurable LLM providers, preferring available free models.
- Fall back safely when a provider or model is unavailable.
- Export final prompts and project documents in copy-friendly formats.

## Core workflow

1. Understand — classify the request and extract constraints.
2. Plan — create a creative brief and production strategy.
3. Design — establish visual direction, composition, and shot architecture.
4. Compose — write a complete platform-aware prompt.
5. Critique — detect ambiguity, omissions, conflicts, and unsupported claims.
6. Refine — improve the prompt against the critique.
7. Score — produce a transparent quality report.
8. Deliver — return the final prompt and structured project artifacts.

## Planned architecture

- Python 3.12+
- FastAPI API
- Pydantic schemas
- Provider-neutral LLM gateway
- Modular agent orchestration
- Local-first storage with optional Supabase persistence
- GitHub Actions for automated tests and linting

## Repository status

The repository is being initialized. The first milestone is a reliable Python core: configuration, provider routing, prompt workflow, structured outputs, validation, and tests. A web interface and persistent cloud storage follow after the core passes tests.

## Configuration and security

- Never commit API keys or environment files.
- Use the example environment file as the configuration template.
- Provider free-tier availability, model IDs, quotas, and terms can change. Configure model IDs rather than assuming a permanent free model.
- A fallback is considered successful only after the response passes validation.

## Non-goals

- No image generation.
- No video generation.
- No audio generation.
- No external publishing or browser automation.

## License

License selection will be finalized before public distribution.
