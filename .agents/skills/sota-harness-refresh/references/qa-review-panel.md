# Two-Pass Pre-PR QA Panel & Sign-Off Playbook

Use this reference during **Stage 4** of `sota-harness-refresh`. Use parallel read-only subagents (**not** `/swarm`). If subagents are unavailable or concurrency-limited, batch related charters into 2–4 workers or execute sequentially.

- **Mode A (Full SOTA Refresh):** Run all **10 Pass 1 specialists** -> fix & add `validate.py` regression tests -> run all **4 Pass 2 Final Sign-Off Verifiers**.
- **Mode B (Targeted Maintenance / Patch):** Run only the Pass 1 specialist(s) covering touched files -> fix & test -> run the matching Pass 2 Final Verifier(s).

## Coordinator Pre-Review Snapshot (Run Before Pass 1 & Pass 2)

Read-only reviewers cannot execute stateful temp-repo tests or `git` mutations. Before spawning reviewers, the **coordinator** runs and shares the exact outputs of:

1. `python3 scripts/validate.py --require-tools --check-siblings "$SIBLINGS_DIR"`
2. `GITHUB_ACTIONS=true python3 scripts/validate.py --require-tools`
3. `git -C "$R" status --short` and `git -C "$R" diff origin/main` for `HUB_ROOT` and every changed sibling (capturing both modified tracked files and newly added untracked files!).

## Pass 1: 10-Specialist Pre-PR QA Panel (Parallel Read-Only Subagents)

| # | Specialist Role | Audit Charter |
| :-: | :--- | :--- |
| 1 | **Agent Journey Simulation Tester** | Trace Day-0 (`/generate`) -> Phase 1 -> Phase 2 -> Phase 3 -> steady-state PR across all 3 tiers. Catch deadlocks (e.g., `--strict` while `BOOTSTRAP.md` exists), broken prompts, or false CI failures. |
| 2 | **Cross-Agent Compatibility Auditor** | Audit compatibility with Claude Code, Codex, OpenCode, Gemini CLI, Cursor, Windsurf, and Copilot (`AGENTS.md`, `CLAUDE.md` shim, `.gitignore` local agent files, Gemini `context.fileName`). |
| 3 | **Lopopolo & OpenAI Rubric Grader** | Grade `AGENTS.md`, `docs/TESTING.md`, `docs/ARCHITECTURE.md`, and `scripts/check-harness.sh` against executable-only rules (Chakrabarti App. B.5), mechanical-first enforcement, anti-false-proxy proofs, and quiet-success legibility. |
| 4 | **Scripts & CI Edge-Case Auditor** | Audit `check-harness.sh`, `build.py`, `validate.py`, `sync.sh`, `harness.yml`, and `ci.yml` for POSIX `sh`/`awk` portability (`dash`, `mawk`, BSD `awk`), CRLF, worktrees, non-ASCII paths, symlink/path guards, `GITHUB_ACTIONS=true`, and fork-PR concurrency. |
| 5 | **GitHub & Security Deep Auditor** | Audit `.gitignore`, `LICENSE` (exact SPDX `MIT-0`), `SECURITY.md`, `docs/SECURITY.md`, `.github/CODEOWNERS`, `ISSUE_TEMPLATE/*`, `PULL_REQUEST_TEMPLATE.md`, Action SHA pins & current non-EOL/LTS Node runtime, `permissions`, and Free vs paid plan claims. |
| 6 | **Prose & Context-Economy Editor** | Audit line budgets (`AGENTS.md <= 100L`), GFM rendering (no bare `<AngleBrackets>` stripped as raw HTML), link validity, punctuation consistency, and zero stale/tombstone text. |
| 7 | **Full-Tier SRE & Backend Auditor** | Audit `full` docs (`API`, `DATA_MODEL`, `OPERATIONS`, `OBSERVABILITY`, `DEPLOYMENT`, `runbooks/{incident,rollback}.md`) for canonical lowercase envs (`local`/`staging`/`production`), prod mutation/PII boundaries, DB migration safety gate, rollback abort paths, and break-glass SLAs. |
| 8 | **Future-Projects Archetype Auditor** | Stress-test all 3 tiers against diverse archetypes (CLI/lib, Next.js/Vite full-stack app, Python AI/ML service, Go/Rust backend, monorepo, proprietary vs OSS, greenfield vs brownfield). |
| 9 | **Template PR Reviewer** | Inspect coordinator's `git status --short`, `git diff origin/main`, and newly added files/executable bits (`+x`) across `starter-harness-{minimal,balanced,full}` for unexpected deletions, stray files, or subset regressions. |
| 10 | **Hub & SSOT PR Reviewer** | Review `starter-harness` docs (`README.md`, `REFERENCES.md`, `RETROFIT.md`, `UPGRADING.md`, `AGENTS.md`) against built siblings for exact counts, clickable URLs, upgrade diff accuracy, and `docs/INDEX.md` reverse-liveness guidance. |

## Pass 2: 4-Subagent Final Post-Fix Sign-Off Gate

After applying all fixes, expanding `scripts/validate.py` tests, rebuilding, and re-syncing, spawn strict `PASS / FAIL` verifiers (all 4 in Mode A; matching subset in Mode B):

1. **Final Verifier (Minimal & Balanced):** Full Day-0 -> steady-state lifecycle, `AGENTS.md` compliance, GFM & exact `MIT-0`, zero deadlocks.
2. **Final Verifier (Full Tier & SRE):** Canonical env names, prod boundaries, `BOOTSTRAP.md` pre-prod launch gate, runbook cross-consistency.
3. **Final Verifier (Hub Docs):** Exact counts/tokens, safe non-blocking prompts, clickable links, `RETROFIT.md` & `UPGRADING.md` parity.
4. **Final Verifier (Scripts & CI):** Review coordinator's dual-mode `validate.py` output + static audit of `build.py`, `validate.py`, `sync.sh`, `check-harness.sh`, and `.github/workflows/*.yml`.

**Release Gate:** Do not commit or open PRs until every required verifier reports `PASS — zero blockers`.

## Manual Judgment Checklist (Beyond Mechanical `validate.py` Gates)

`scripts/validate.py` already enforces layer subsets, line budgets, token allowlists, links, `SKILL.md` frontmatter, workflow 40-char SHA pins/`persist-credentials: false`/`timeout-minutes`/`github.ref`, `build.py` `--out` guards, `check-harness.sh` POSIX `awk` escaping, CRLF, worktrees, and `set -f`. Reviewers must still verify:

- [ ] No prompt in `BOOTSTRAP.md`, `README.md`, `RETROFIT.md`, or `UPGRADING.md` instructs an agent to run `sh scripts/check-harness.sh --strict` while `BOOTSTRAP.md` still exists.
- [ ] Every pinned GitHub Action targets a current non-EOL/LTS Node runtime verified against live `action.yml` (not a cached assumption from an earlier cycle).
- [ ] No Markdown heading or prose contains bare `<AngleBrackets>` that GFM strips as raw HTML.
- [ ] `AGENTS.md` in all 3 tiers contains strictly executable rules (zero inline rationale bloat per Chakrabarti App. B.5).
- [ ] `UPGRADING.md` warns about pruning missing rows from `docs/INDEX.md` on partial Add-On Packs or proprietary `git rm LICENSE` repos.
- [ ] `docs/DEPLOYMENT.md`, `docs/runbooks/rollback.md`, and `docs/runbooks/incident.md` agree on exact break-glass PR SLA (`open` within 24h) and canonical lowercase environment names (`local`/`staging`/`production`).
