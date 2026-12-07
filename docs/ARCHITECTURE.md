# PromptForge Agent Architecture

## Product boundary
PromptForge produces text only: prompts, creative briefs, visual bibles, shot plans, critiques, quality reports, and exports. It does not generate or render images, videos, or audio. Reference observations are text supplied by the user; image upload and visual inspection are not included in this release.

## Request lifecycle
1. Validate the request and preserve user constraints.
2. Resolve conservative platform guidance.
3. Creative Director builds the brief.
4. Art Director builds the visual bible.
5. Composition Expert selects from the 110-card atlas.
6. Cinematographer defines shot and lighting language.
7. Prompt Engineer assembles the final prompt.
8. Critic audits the candidate.
9. Refiner applies critique for configured rounds.
10. Return the prompt, intermediate artifacts, provider metadata, and heuristic diagnostics.

## Model routing
The gateway supports configured OpenAI-compatible chat-completions endpoints. Providers are attempted in configured priority order. Free-tier status, quotas, model IDs, and terms change; users must verify availability. A configured API key is not proof that a provider is currently healthy or free.

## Quality scoring
The deterministic score checks prompt completeness only. It cannot establish aesthetic quality or guarantee an external model's output. The LLM critic is a separate qualitative signal. A 95/100 score is not guaranteed and should not be used as an objective acceptance gate without human evaluation.

## Security and operations
- Keep credentials in environment variables or a secret manager.
- Do not execute model output as code.
- Treat user input and model output as untrusted.
- Add authentication, quotas, and abuse controls before public deployment.
- Avoid logging API keys or sensitive full prompts.
- The public API should be deployed behind rate limiting and HTTPS.

## Not included in this release
Persistent project memory, multimodal reference-image analysis, live platform capability verification, provider cooldown/health telemetry, authenticated workspaces, and a production web dashboard with accounts.
