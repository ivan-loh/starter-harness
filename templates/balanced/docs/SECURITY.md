# Security Model & Controls

> Owns: System threat model, trust boundaries, concrete security baselines, and high-risk human approval gates. Update when: auth, sensitive data flows, trust boundaries, or third-party integrations change.
> Template stub: replace with real project facts and delete this line.

> **Visibility warning:** This file is committed to Git (world-readable in public repositories). Never store secrets, credentials, internal admin URLs, or unpatched vulnerability details here. Keep root [SECURITY.md](../SECURITY.md) in place so GitHub does not promote this file to the Security Policy tab.

## Scope & Assets

- List sensitive assets (user data, credentials, billing, PII, internal APIs) and out-of-scope systems.

## Trust Boundaries & Threat Model

- Identify entry points, privilege boundaries, external dependencies, and top realistic abuse scenarios (unauthorized access, injection, SSRF, forged webhooks, data exfiltration, abuse/DoS).

## Security Baselines

- **Deny-by-default AuthN & AuthZ (Anti-IDOR):** Enforce server-side authentication and object/tenant-level authorization on every protected endpoint/query (plus DB Row-Level Security if using BaaS like Supabase); never trust client-supplied IDs/roles and never leave unauthenticated `/admin`, `/debug`, or `/seed` routes.
- **Secrets & Leak Response:** Keep secrets in env vars or a secret manager — never commit `.env`/keys or expose server secrets via client-bundle prefixes (`NEXT_PUBLIC_*`, `VITE_*`, `EXPO_PUBLIC_*`, `PUBLIC_*`). Enable GitHub Secret Scanning + Push Protection *(public repos or supported plans; otherwise run `gitleaks`/`trufflehog` in CI)*. If a secret enters Git history, **rotate/revoke it immediately**.
- **Dependencies & CI Supply Chain (Anti-Slopsquatting):** Justify new packages vs stdlib/existing deps, human-verify registry legitimacy/maintenance/license, commit lockfiles, enable Dependabot alerts, and pin GitHub Actions to commit SHAs with `persist-credentials: false`.
- **Input, Webhooks, Injection & CORS:** Parse untrusted input at ingress ([docs/ARCHITECTURE.md](ARCHITECTURE.md)), verify HMAC signatures over raw payloads + replay windows on webhooks, use parameterized queries and `argv` arrays (never `shell=True`/`exec` or unsafe `eval`/HTML), canonicalize file paths against traversal, lock down SSRF, use explicit CORS origin allowlists (never `*` or reflected `Origin` with credentials), rate-limit auth/paid endpoints, and never log secrets or sensitive PII.
- **LLM / AI Product Features *(delete after owner confirmation if the shipped product has no LLM/AI components)*:** Treat user input and retrieved context as untrusted data (prompt-injection boundary); enforce least-privilege tool access, output validation, and spend/rate caps.

## High-Risk Change Gate (HITL)

- Changes touching auth/authz, crypto, secrets, schema/data migrations, new dependencies, or governance/guardrail files (`/.github/`, `/scripts/check-harness.sh`, `**/AGENTS.md`, `**/CLAUDE.md`, `/SECURITY.md`, `/docs/SECURITY.md`) require explicit human maintainer review (enforced via `.github/CODEOWNERS` + Rulesets/Branch Protection).

## Review Triggers

- Re-review before first production launch and whenever auth, sensitive data flows, or external integrations change.

## Related Documents

- Public vulnerability reporting policy: [SECURITY.md](../SECURITY.md)
