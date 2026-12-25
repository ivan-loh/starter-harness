# Rollback Runbook

> Owns: Pre-filled executable rollback procedure, DB migration safety gate, and post-rollback verification. Update when: deploy tooling, artifact registry, or migration strategy changes.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

## 1. Triggers & Rollback vs Roll-Forward

- **Trigger rollback when:** Post-deploy verification fails, critical-journey error rate or p95/p99 breaches SLO ([docs/OBSERVABILITY.md](../OBSERVABILITY.md)), or auth/data integrity regresses.
- **Roll back** when an N-1 compatible immutable artifact exists; **roll forward** only if a schema/data change makes rollback unsafe or a 1-line feature-flag toggle mitigates faster.

## 2. Authorization & Sev-1 Break-Glass

- **Human-only execution:** Coding agents may identify the last-known-good artifact SHA/digest and draft commands, but **must never execute production rollback mutations directly**.
- **Sev-1 break-glass:** One named human Incident Lead may execute immediately without waiting for async review (per [docs/DEPLOYMENT.md](../DEPLOYMENT.md)); log the incident ID and open a retroactive review PR within 24 hours. *(Non-Sev-1 N-1 rollback of a failing deploy uses standard on-call authority with no extra async wait.)*

## 3. Mandatory DB Migration & Compatibility Gate (STOP & CHECK FIRST)

Inspect the git diff of migrations since the last-known-good SHA (`TODO: git diff / migration status command`) and check for in-flight backfills:

- **Case A — App-only OR N-1 expand-only migration ([docs/DATA_MODEL.md](../DATA_MODEL.md)):** Cancel/pause any in-flight backfill if needed, confirm N-1 cache/queue payload compatibility, and proceed to Step 4 (revert app artifact only; leave additive schema intact).
- **Case B — Destructive schema drop, irreversible backfill, or breaking cache/queue payload:** **STOP. Do NOT run blind `down` migrations in production.** Roll forward with a targeted hotfix ([docs/DEPLOYMENT.md](../DEPLOYMENT.md)) or initiate PITR / DB restore per [docs/OPERATIONS.md](../OPERATIONS.md).

## 4. Executable Rollback Steps

Replace `TODO` commands before first production launch and drill quarterly in `staging`:

1. Halt any in-progress rollout and pause auto-deploys / GitOps sync: `TODO`
2. Identify last-known-good immutable artifact SHA/digest (within retention window in [docs/DEPLOYMENT.md](../DEPLOYMENT.md)): `TODO`
3. Announce rollback start + target SHA/digest in incident channel: `TODO`
4. Promote/redeploy the exact immutable artifact digest (do **not** rebuild): `TODO`
5. Revert paired runtime config, feature flags, or secret versions (use dual-valid drain if secrets rotated): `TODO`

## 5. Behavioral Post-Rollback Verification & Handoff

- Confirm running version/digest matches the target last-known-good artifact.
- Run the synthetic critical-journey smoke probe and confirm SLI error rate, latency, and worker/DLQ health recover in [docs/OBSERVABILITY.md](../OBSERVABILITY.md) across the bake window ([docs/DEPLOYMENT.md](../DEPLOYMENT.md)).
- **If rollback fails or SLIs do not recover:** Abort further rollbacks, activate kill switches / degraded mode ([docs/OPERATIONS.md](../OPERATIONS.md)), escalate infra/DB owners, and evaluate roll-forward hotfix or PITR restore.
- Run a read-only data integrity check (`TODO`), keep auto-deploys frozen until the offending commit is reverted on the default branch, and return to [docs/runbooks/incident.md](incident.md) Steps 4–5 (comms, postmortem, and 24h retroactive break-glass PR).
