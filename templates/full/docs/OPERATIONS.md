# Operations

> Owns: Canonical environments, runtime ownership, severity/escalation, backups/RPO/RTO, and agent operational authority boundaries. Update when: environments, topology, ownership, escalation, or backup targets change.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

## Environments

Single source of truth for canonical environment names (referenced by [docs/DEPLOYMENT.md](DEPLOYMENT.md) and [docs/OBSERVABILITY.md](OBSERVABILITY.md)):

| Environment | Purpose | URL / Cluster | Data Class | Deploy Trigger |
| --- | --- | --- | --- | --- |
| `local` | Developer workstation | `localhost` | Synthetic | Manual |
| `staging` | Pre-prod verification | `TODO` | Synthetic / sanitized | Automated on merge |
| `production` | Live customer traffic | `TODO` | Live customer data | Promoted artifact |

## Ownership, Severity & Escalation

- **Service owner, on-call rotation, security & infra/DB escalation, incident channel, external incident tracker:** `TODO` *(link external roster — never commit personal phone numbers or PII to git)*.
- **Severity matrix & comms cadence:**
  - `Sev-1`: Total outage, severe customer impact, or active data/security breach — immediate response; break-glass authorized; status updates every `TODO` min.
  - `Sev-2`: Major feature degraded with workaround — urgent response within on-call SLA (`TODO`); status updates every `TODO`.
  - `Sev-3`: Minor defect or non-urgent anomaly — standard triage.
- **Live runbooks:** [docs/runbooks/incident.md](runbooks/incident.md) and [docs/runbooks/rollback.md](runbooks/rollback.md).

## Agent Operational Boundaries

- **Allowed (read-only inspection):** Local commands, staging read-only inspection, and read-only production health/telemetry queries defined in [docs/OBSERVABILITY.md](OBSERVABILITY.md) (no raw PII queries).
- **Forbidden without human execution (production mutations & sensitive reads):** Triggering production deploys or rollbacks, running production DB migrations or writes, querying raw production customer/PII data, reading/rotating production secrets, modifying IAM/infra/feature flags, or restarting/scaling production instances. Agents may diagnose, identify target SHAs/digests, and draft commands or PRs only.

## Runtime Model, Controls & Backups

- **Runtime topology:** Compute platform, scaling bounds, background workers/queues, and graceful shutdown (`TODO`).
- **Feature flags, kill switches & worker pause levers:** Exact toggle/pause mechanisms and links for fast mitigation (`TODO`).
- **Backups, PITR & recovery:** Per-store backup cadence, PITR window, retention, **RPO**, **RTO**, restore procedure link, and quarterly restore-drill cadence (`TODO`).
