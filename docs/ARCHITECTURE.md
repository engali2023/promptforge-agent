# PromptForge Agent Architecture

## Scope
PromptForge produces text only: prompts, creative briefs, visual bibles, shot plans, critiques, quality reports, and exports. It does not generate media.

## Browser-owned credentials
The user enters provider credentials in the browser settings. The UI stores them in localStorage for that browser profile and attaches them to generation and reverse-engineering requests. The API accepts a typed request-scoped credentials object. The router maps provider names to fixed official base URLs and does not accept caller-provided URLs. The service does not persist or return browser-supplied credentials. The connection-test endpoint makes a minimal chat completion and returns provider/model status only.

localStorage is not an encrypted vault: same-origin JavaScript, XSS, browser extensions, or someone with access to the browser profile may read keys. Use HTTPS, keep dependencies updated, avoid unsafe HTML insertion, and never log request bodies or secrets. Clearing site data removes local settings.

Legacy environment credentials remain available for self-hosted deployments. Vercel BYOK mode requires no server-side provider keys.

## Request lifecycle
1. Validate request and preserve user constraints.
2. Resolve platform guidance and relevant composition cards.
3. Creative Director creates the brief.
4. Art Director creates the visual bible.
5. Composition Expert selects from the 110-card atlas.
6. Cinematographer defines shot and lighting language.
7. Prompt Engineer assembles the final prompt.
8. Critic audits the candidate.
9. Refiner applies critique.
10. Return prompt, artifacts, provider metadata, and heuristic diagnostics.

## Provider routing
The gateway supports OpenRouter, Groq, and NVIDIA NIM using OpenAI-compatible chat completions. Providers are attempted in browser-selected priority order. Free-tier status, quotas, model IDs, and terms change; verify availability with each provider.

## Vercel
Vercel's FastAPI entrypoint is app.main:app. Python 3.12 is pinned in .python-version. FastAPI serves the static UI and API routes. vercel.json configures a 300-second maximum duration; actual limits depend on Vercel plan and compute configuration. Sequential model calls can still exceed the available duration.

## Quality and safeguards
The deterministic score checks prompt completeness only. It cannot establish aesthetic quality or guarantee an external model's output. Treat user input and model output as untrusted, never execute model output, use HTTPS, avoid logging secrets, and add rate limiting/abuse protection before public exposure.
