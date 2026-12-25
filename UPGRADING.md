# Upgrading Tiers & Harness Versions

Generated repositories own their docs independently — **never merge upstream template Git history** into a live project. Copy only the additive files you need, relocate overlapping prose using the map below, and update `docs/INDEX.md` (if present).

---

## 1. Upgrading `minimal` -> `balanced`

1. Copy the additive files from `starter-harness-balanced` (without clobbering customized `minimal` docs):
   - Governance & GitHub: `.gitattributes`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `.github/CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/*`, `.github/workflows/harness.yml`
   - Docs & Sensor: `docs/INDEX.md`, `docs/SECURITY.md`, `docs/DECISIONS.md`, `docs/adr/0000-template.md`, `docs/RISKS.md`, `docs/ROADMAP.md`, `scripts/check-harness.sh`
2. Sync existing files cleanly:
   - Update `AGENTS.md`: add the governance/security HITL guardrail rule and `Large` ADR check under `## Working Rules`, add the `docs/SECURITY.md` and `docs/DECISIONS.md` / `CONTRIBUTING.md` rows, link `docs/INDEX.md`, and add `sh scripts/check-harness.sh`, `docs/INDEX.md` sync, ADR, and `docs/RISKS.md` bullets to `## Definition of Done`.
   - Update `docs/DEVELOPMENT.md` (add `sh scripts/check-harness.sh` to `## Commands`, `## Inner-Loop & Tool Legibility`, and `## Agent Command Safety`) and `docs/plans/TEMPLATE.md` (add `docs/DECISIONS.md` / `docs/RISKS.md` closeout checks).
   - Link `docs/INDEX.md`, `CONTRIBUTING.md`, and `SECURITY.md` from `README.md`.
   - Replace tokens in newly copied `CONTRIBUTING.md` and `SECURITY.md` (and delete `SECURITY.md`'s top stub comment); prune `docs/INDEX.md` rows for any files not present in your repo (e.g., deleted `BOOTSTRAP.md` or removed `LICENSE`) and update its `LICENSE` row to match your license.
3. **Relocate overlapping prose (leave a 1-line link behind):**

| Topic | Previous Home (`minimal`) | New Canonical Owner (`balanced`) |
| --- | --- | --- |
| Delivery risks, hardening gaps, follow-ups | `docs/PRD.md` (`## Open Questions`) | `docs/RISKS.md` |
| Threat model, auth/secrets/supply-chain rules | `docs/ARCHITECTURE.md` / `docs/DEVELOPMENT.md` | `docs/SECURITY.md` + root `SECURITY.md` |
| Durable architectural tradeoffs | Inline notes in `docs/ARCHITECTURE.md` | `docs/DECISIONS.md` + `docs/adr/0001-*.md` |
| PR, branch, and review workflow | `AGENTS.md` / `docs/DEVELOPMENT.md` | `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md` |
| Coarse priorities & decision gates | Informal notes in `docs/PRD.md` | `docs/ROADMAP.md` |

4. Configure `SECURITY.md` (enable GitHub PVR where supported), optionally uncomment `.github/CODEOWNERS`, and verify with `sh scripts/check-harness.sh`.

---

## 2. Upgrading `balanced` -> `full`

1. Copy the 7 additive files from `starter-harness-full`:
   - `docs/API.md`, `docs/DATA_MODEL.md`, `docs/OPERATIONS.md`, `docs/OBSERVABILITY.md`, `docs/DEPLOYMENT.md`, `docs/runbooks/incident.md`, `docs/runbooks/rollback.md`
2. Sync existing files cleanly:
   - Update `AGENTS.md`: add the top `**Production incident?** Start in \`docs/runbooks/incident.md\`.` banner, the production human-only execution rule (`docs/OPERATIONS.md`), and the 3 full-tier routing rows (`docs/API.md` + `docs/DATA_MODEL.md`, `docs/OBSERVABILITY.md`, `docs/OPERATIONS.md` + `docs/DEPLOYMENT.md` + `docs/runbooks/*`).
   - Update `docs/INDEX.md` (register the 7 files + incident fast-path), `README.md` (link `docs/runbooks/incident.md`), and `docs/ARCHITECTURE.md` (`## Failure Posture` rollback pointers).
3. **Relocate overlapping prose:**

| Topic | Previous Home (`balanced`) | New Canonical Owner (`full`) |
| --- | --- | --- |
| Deploy pipeline, versioning & release rules | `docs/DEVELOPMENT.md` / `CHANGELOG.md` | `docs/DEPLOYMENT.md` |
| Emergency rollback steps | `docs/ARCHITECTURE.md` (`## Failure Posture`) | `docs/runbooks/rollback.md` + `docs/DEPLOYMENT.md` |
| Environments, on-call, escalation & backups | `README.md` / `docs/DEVELOPMENT.md` | `docs/OPERATIONS.md` + `docs/runbooks/incident.md` |
| API contracts, entities, canonical terms, migrations | Inline notes in `docs/ARCHITECTURE.md` / `docs/PRD.md` | `docs/API.md`, `docs/DATA_MODEL.md` |
| Logs, metrics, traces, alerts, SLOs | Inline notes in `docs/TESTING.md` / `docs/ARCHITECTURE.md` | `docs/OBSERVABILITY.md` |

---

## 3. Migrating From `v0.1.0` -> `v0.2.0` (SOTA Refresh)

| Old Path / Pattern (`v0.1.0`) | New Path / Pattern (`v0.2.0`) | Action |
| --- | --- | --- |
| `CLAUDE.md` (51–73L) + `AGENTS.md` (28L stub) | Canonical `AGENTS.md` (`<= 100L`) + 3-line `@AGENTS.md` `CLAUDE.md` | Move rules into `AGENTS.md`; replace `CLAUDE.md` with `@AGENTS.md`. |
| `TODO.md` | Self-deleting `BOOTSTRAP.md` | Move ongoing tasks to Issues/`docs/RISKS.md`, then `git rm TODO.md`. |
| `CODEOWNERS` (root) | `.github/CODEOWNERS` (commented default) | `git mv CODEOWNERS .github/CODEOWNERS` and update `docs/INDEX.md`. |
| `docs/specs/{FEATURE_SPEC,IMPLEMENTATION_PLAN,TASK_BREAKDOWN}_TEMPLATE.md` | Single flat `docs/plans/TEMPLATE.md` | Replace the 3 templates with `docs/plans/TEMPLATE.md`; keep shipped packets archived or move to `docs/plans/`. |
| `docs/HARNESS_GUIDE.md`, `docs/DESIGN.md`, `docs/GLOSSARY.md`, `docs/RELEASE.md`, `.github/ISSUE_TEMPLATE/docs_update.md`, `docs/INDEX.md` (`minimal` only) | Folded / retired | Fold unique rules into `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/DATA_MODEL.md`, `docs/DEPLOYMENT.md`, flip `config.yml` `blank_issues_enabled: true`, delete retired files. |
| `docs/runbooks/{incident,rollback}-template.md` | Live `docs/runbooks/{incident,rollback}.md` | Rename to live runbooks; keep per-incident logs out of git. |
| `> Owner: {{OWNER_NAME}}.` + `{{CURRENT_YEAR}}` / `{{CURRENT_DATE}}` / `{{PROJECT_SLUG}}` | 1-line `> Owns:` + self-deleting `> Template stub:` | Strip owner headers and retired tokens; add `.gitignore`, `.gitattributes`, `scripts/check-harness.sh`, and `.github/workflows/harness.yml` (`balanced`/`full`). |

---

## 4. Modular Cherry-Picking (5 Add-On Packs)

You do not need to adopt a whole tier — cherry-pick any single pack:

1. **Mechanical Sensor Pack:** `docs/INDEX.md`, `.gitattributes`, `scripts/check-harness.sh`, `.github/workflows/harness.yml`
2. **Review & Governance Pack:** `CONTRIBUTING.md`, `.github/CODEOWNERS`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/*`, `CHANGELOG.md`
3. **Security Pack:** `SECURITY.md`, `docs/SECURITY.md`
4. **Decisions & Risk Pack:** `docs/DECISIONS.md`, `docs/adr/0000-template.md`, `docs/RISKS.md`, `docs/ROADMAP.md`
5. **Service Operations Pack:** `docs/API.md`, `docs/DATA_MODEL.md`, `docs/OPERATIONS.md`, `docs/OBSERVABILITY.md`, `docs/DEPLOYMENT.md`, `docs/runbooks/{incident,rollback}.md`

*Pack dependencies:* Pack 1 requires `docs/INDEX.md` — prune rows for unadopted packs, deleted `BOOTSTRAP.md`, or removed `LICENSE` so reverse-liveness passes cleanly. Packs 2–5 can be adopted standalone; if you also use Pack 1, register every added doc in `docs/INDEX.md` and verify with `sh scripts/check-harness.sh`.

---

## 5. Upgrade Agent Prompt (Copy & Paste)

> Follow `UPGRADING.md` section [1 / 2 / 3 / 4] for this repository on a new branch. Never overwrite existing project facts, `LICENSE`, or real commands. Copy only the missing additive files, replace placeholder tokens in newly copied files using existing repo facts, relocate overlapping prose using the ownership table (leaving a 1-line link behind), update `AGENTS.md`, `README.md`, and `docs/INDEX.md` (pruning rows for any files not present, such as unadopted packs, deleted `BOOTSTRAP.md`, or removed `LICENSE`, and updating the `LICENSE` row), and verify with `sh scripts/check-harness.sh` (if present).
