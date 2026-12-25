# Deployment & Releases

> Owns: Immutable artifact promotion, environment rollout checks, release/versioning rules, hotfix/break-glass policy, and rollback policy. Update when: CI/CD promotion, release model, or rollback rules change.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

## Immutable Artifact Pipeline

- **Build once, promote many:** CI builds, digests/signs, and proves one immutable artifact (container digest or release bundle tied to commit SHA) on green [docs/TESTING.md](TESTING.md) gates. Privileged deploy jobs promote that exact digest and **must not** re-checkout and rebuild.
- **Artifact registry & immutable digest convention:** `TODO`
- **CI / CD workflow path(s):** `TODO`

## Promotion Flow & Preconditions

Use the canonical environment names from [docs/OPERATIONS.md](OPERATIONS.md#environments):

1. `CI Artifact -> staging`: Automated tests, contract/migration checks, and staging smoke pass.
2. `staging -> production`: Staging bake clean, expand-only migrations applied as a pre-deploy job ([docs/DATA_MODEL.md](DATA_MODEL.md); contract/drop only after the rollback window closes), config/secrets ready, and required approval recorded.

## Post-Deploy Verification (Anti-False-Proxy)

A green CI/CD job or bare `/healthz` `200` is **not** proof of a healthy deployment. After every deploy, verify:

- Running version/digest (e.g., `/version` or runtime metadata) matches the promoted artifact digest.
- Synthetic critical-journey smoke probe ([docs/OBSERVABILITY.md](OBSERVABILITY.md)) passes end-to-end.
- Key SLIs (error rate, p95/p99 latency) and worker/DLQ health remain within thresholds over the bake window (`TODO` min); any failure aborts rollout and triggers [docs/runbooks/rollback.md](runbooks/rollback.md).

## Releases & Versioning

- **Versioning model:** Choose one (SemVer for versioned APIs/packages, CalVer or Git-SHA deploy tags for continuous services) and record notable user-visible releases in [CHANGELOG.md](../CHANGELOG.md).
- **Supported versions & security window:** Defined in [SECURITY.md](../SECURITY.md).
- **Rollback window & artifact retention:** Retain at least `TODO` previous releases / `TODO` days of immutable artifacts so N-1 rollback remains available.

## Hotfix & Sev-1 Break-Glass

- **Hotfix path:** Branch/cherry-pick flow with minimum non-skippable checks (build, targeted tests, secret scan); backport/merge hotfix commits into the default branch immediately so the next release cannot regress.
- **Sev-1 break-glass:** One named human Incident Lead may execute immediate rollback or mitigation without waiting for async approval; record the incident ID and open a retroactive review PR within 24 hours. *(Non-Sev-1 N-1 rollback of a failing deploy uses standard on-call authority with no extra async wait.)*

## Rollback Policy

- Default rollback target time-to-mitigate (TTM): `TODO`.
- Step-by-step executable rollback procedure and DB migration safety gate live in [docs/runbooks/rollback.md](runbooks/rollback.md).
