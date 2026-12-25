# API & Interface Contracts

> Owns: Schema-as-code pointers, breaking-change verification commands, auth boundaries, cross-cutting contract rules, and deprecation policy. Update when: public contracts, error formats, or compatibility rules change.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

## Source of Truth & Tooling

Do **not** hand-maintain endpoint tables in Markdown (they drift from code). Point directly to machine-readable schemas and contract checks:

- **Authoritative spec / router / async event schema path(s):** `TODO` (e.g., `openapi.yaml`, `proto/`, `schema.graphql`, `asyncapi.yaml`, `src/routes/`)
- **Validate / lint contract command:** `TODO`
- **Breaking-change diff command (vs default branch):** `TODO`
- **Contract / smoke test command:** `TODO`

## AuthN, AuthZ & Tenant Boundaries

- **Auth mechanism & middleware path:** `TODO` — document token/session validation, required scopes/claims, and server-side tenant/object authorization (full threat model lives in [docs/SECURITY.md](SECURITY.md)).
- **Webhooks & callbacks:** `TODO` — verify HMAC signatures over the raw request body with constant-time compare and enforce timestamp replay windows.

## Cross-Cutting Contract Rules

- **Error envelope:** `TODO` — standard error schema (e.g., RFC 9457 Problem Details) carrying `request_id` and `error_code` aligned with [docs/OBSERVABILITY.md](OBSERVABILITY.md), plus retryable vs non-retryable status codes.
- **Idempotency & async delivery:** `TODO` — idempotency header and TTL for mutating requests; delivery semantics (at-least-once, ordering, DLQ) and canonical payload terms per [docs/DATA_MODEL.md](DATA_MODEL.md).
- **Pagination, timeouts & rate limits:** `TODO` — cursor/limit conventions, client timeout budgets, rate-limit tiers, and `Retry-After` headers.

## Compatibility & Deprecation Policy

- **Breaking vs additive changes & versioning:** `TODO` (URI / header / schema versioning rules).
- **Deprecation notice:** `TODO` — `Deprecation` / `Sunset` headers and minimum notice window (`TODO` days) before removal.
