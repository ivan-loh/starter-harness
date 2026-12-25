# Data Model & Canonical Terms

> Owns: Schema/migration pointers, core entities, canonical domain terms, data lifecycle/retention/deletion, and N-1 migration safety. Update when: core entities, domain vocabulary, retention rules, or migration policy change.
> Template stub: replace with real project facts and delete this line. Only delete this file (and its `docs/INDEX.md` entry) with explicit owner confirmation if permanently inapplicable.

## Schema Source of Truth & Commands

- **Authoritative schema / ORM / DDL path:** `TODO`
- **Migrations directory:** `TODO`
- **Read-only checks (safe for agents):** schema-diff / migration lint (`TODO`), migration status check (`TODO`), read-only local DB inspection (`TODO`)
- **Apply migration (local/ephemeral safe; staging/prod restricted per [docs/DEVELOPMENT.md](DEVELOPMENT.md)):** `TODO`

## Core Entities

| Entity | Store / System of Record | Classification / PII | Key Invariants |
| --- | --- | --- | --- |
| ExampleEntity | Primary DB | Contains PII | Unique per tenant |

## Canonical Terms

Use exact preferred terms across code, schemas, APIs, and docs to prevent synonym drift.

| Preferred Term | Meaning | Avoid / Synonyms |
| --- | --- | --- |
| Example term | Project-specific meaning | Conflicting synonym |

## Lifecycle, Retention & Deletion

- **Retention & archival:** `TODO` — retention windows and archival triggers per data class.
- **Deletion & erasure:** `TODO` — soft-delete vs hard-delete rules, foreign-key cascade behavior, and user-data erasure / anonymization path (see [docs/SECURITY.md](SECURITY.md) for privacy controls).

## Migration & Rollback Safety

- **Expand-and-contract default:** Ship additive schema changes first, deploy dual-read/write code, backfill and verify, then drop obsolete columns/tables only in a later deploy after the rollback window closes.
- **N-1 compatibility rule:** Every migration, cache entry, and async event payload must stay compatible with the previous deployed app version (`N-1`) so [docs/runbooks/rollback.md](runbooks/rollback.md) can revert code safely without destructive down-migrations.
- **Operational checks:** Run migrations as a single pre-deploy job (never from multi-replica app startup); enforce `lock_timeout`, non-blocking index creation, idempotent resumable rate-limited chunked backfills, and staging dry-runs.
