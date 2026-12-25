# Incident Response Runbook

> Owns: Live linear Sev-1/Sev-2 triage and containment procedure. Update when: escalation flow, mitigation levers, or incident tooling change.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

> **Live Playbook — Zero PII in Git:** Do **not** copy this file into git per incident, and never commit raw incident logs, customer IDs, stack traces with secrets, or war-room transcripts. Keep live incident records and postmortems in your external incident tracker (linked in [docs/OPERATIONS.md](../OPERATIONS.md)).

## 1. Stabilize First (First 5 Minutes)

1. Confirm user-visible impact via [docs/OBSERVABILITY.md](../OBSERVABILITY.md) health probes and SLI queries.
2. Declare severity (`Sev-1` / `Sev-2` / `Sev-3` per [docs/OPERATIONS.md](../OPERATIONS.md)), open an external incident record (UTC timestamps), assign a human **Incident Lead**, and page escalation targets (on-call, security, or infra/DB) if `Sev-1`/`Sev-2`.
3. Check recent deployments, config edits, or feature-flag changes (`TODO: command or link`).

## 2. Mitigation Decision Tree

- **Correlated with a recent deploy or release?** -> Execute [docs/runbooks/rollback.md](rollback.md) immediately (run the DB migration safety gate first; Sev-1 break-glass applies).
- **Correlated with a feature flag or config change?** -> Revert using the toggle/config levers in [docs/OPERATIONS.md](../OPERATIONS.md).
- **Traffic surge, DB/queue saturation, or runaway worker?** -> Shed load, tighten rate limits, or pause workers using kill switches in [docs/OPERATIONS.md](../OPERATIONS.md).
- **Upstream dependency or infrastructure failure?** -> Trigger graceful degradation / circuit breakers per [docs/ARCHITECTURE.md](../ARCHITECTURE.md) and escalate the infra/vendor owner.
- **Active security breach or data corruption?** -> Contain blast radius (freeze affected writes/credentials if safe), escalate security owner per [docs/OPERATIONS.md](../OPERATIONS.md) and [docs/SECURITY.md](../SECURITY.md), and preserve forensic logs.

## 3. Triage, Shift Handoff & Agent Rules

- Query logs, metrics, and traces using the exact read-only queries in [docs/OBSERVABILITY.md](../OBSERVABILITY.md).
- Coding agents may run read-only diagnostics, correlate commits/diffs, and draft timelines and commands for human responders; **humans execute all production mitigations and external status posts**.
- **Shift handoff (long incidents):** Record incoming Incident Lead, severity, confirmed impact, mitigations attempted, active hypotheses, and next status-update UTC timestamp in the external incident tracker.

## 4. Comms & Recovery Verification

- Post UTC status updates on the severity cadence defined in [docs/OPERATIONS.md](../OPERATIONS.md).
- Confirm **behavioral recovery** across critical journeys, synthetic smoke probe, and SLIs in [docs/OBSERVABILITY.md](../OBSERVABILITY.md) over the bake window ([docs/DEPLOYMENT.md](../DEPLOYMENT.md)) before declaring resolved.

## 5. Sanitized Post-Incident Follow-Up

- Complete the blameless postmortem in the external tracker within SLA (`Sev-1`: `TODO` business days); open any break-glass retroactive review PR or default-branch revert PR within 24 hours (per [docs/DEPLOYMENT.md](../DEPLOYMENT.md)).
- Bring **only sanitized durable improvements** back into git: Red/Green regression test ([docs/TESTING.md](../TESTING.md)), alert/SLO gap fixes ([docs/OBSERVABILITY.md](../OBSERVABILITY.md)), runbook updates, ADR ([docs/DECISIONS.md](../DECISIONS.md)), or risk entry ([docs/RISKS.md](../RISKS.md)).
