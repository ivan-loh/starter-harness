# Observability

> Owns: Critical journeys, SLOs/SLIs, agent-legible diagnostic queries, telemetry standards, PII redaction, alerts, and dashboards. Update when: journeys, SLO targets, telemetry schemas, or alert routing change.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

## Critical Journeys & SLOs / SLIs

| Critical Journey | SLI (Availability / Latency / Freshness) | SLO Target | Paging Alert |
| --- | --- | --- | --- |
| Example journey | Error rate & p95 latency | `TODO` | `TODO` |

## Agent-Legible Verification & Queries

Provide exact read-only commands and query templates so engineers and coding agents can diagnose runtime behavior without guessing syntax:

- **Health / readiness / version probes:** `TODO` — liveness (`/healthz`, process-only with zero DB/external calls), readiness (`/readyz`), and running version/digest endpoint or runtime metadata
- **Synthetic critical-journey smoke probe (read-only / safe canary):** `TODO` (reused by [docs/DEPLOYMENT.md](DEPLOYMENT.md) and [docs/runbooks/rollback.md](runbooks/rollback.md))
- **Logs CLI / query (LogQL / CloudWatch / jq):** `TODO` (filter by `service`, `env` [`local` | `staging` | `production`], `version`, `trace_id`, `level=error`)
- **Metrics CLI / query (PromQL / dashboard API):** `TODO` (error rate, p95/p99 latency, DB/queue/worker saturation)
- **Traces lookup:** Trace propagation header (e.g., W3C `traceparent`) + trace query URL/CLI (`TODO`)
- **Local telemetry:** How to inspect structured logs/traces locally during development (`TODO`)

## Telemetry Standards & PII Redaction

- **Required structured log fields:** `timestamp`, `level`, `service`, `env` (`local` | `staging` | `production`), `version`, `trace_id`, `request_id`, `error_code`.
- **Metric cardinality guardrails:** Never place unbounded IDs (user IDs, request IDs, raw URLs) in metric labels.
- **Mandatory redaction:** Never emit secrets, auth tokens, API keys, passwords, or sensitive PII in logs, trace spans, metric labels, or error responses (see [docs/SECURITY.md](SECURITY.md)).

## Alerts & Dashboards

- **Alert rules & routing config:** `TODO` — page only on user-visible SLO burn or imminent data loss; route non-urgent anomalies to tickets.
- **Primary dashboards:** Link service overview, release verification ([docs/DEPLOYMENT.md](DEPLOYMENT.md)), and dependency dashboards (`TODO`).
