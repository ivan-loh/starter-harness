# Deep Pre-PR QA Swarm & Sign-Off Playbook

Use this reference during **Stage 4** of `sota-harness-refresh`. Never skip the two-stage QA gate (initial 10-angle deep audit -> fix & add regression tests -> 4-angle final sign-off).

## Pass 1: 10-Specialist Pre-PR QA Swarm (Run in Parallel)

Spawn 10 read-only `research` subagents after the first SSOT build + sibling sync:

| # | Specialist Role | Audit Charter |
| :-: | :--- | :--- |
| 1 | **Agent Journey Simulation Tester** | Walk Day-0 (`/generate`) -> Phase 1 -> Phase 2 -> Phase 3 -> steady-state PR on all 3 tiers. Catch deadlocks (e.g., `--strict` while `BOOTSTRAP.md` exists), broken prompts, or false CI failures. |
| 2 | **Cross-Agent Compatibility Auditor** | Check compatibility with Claude Code, Codex, OpenCode, Gemini CLI, Cursor, Windsurf, and Copilot (`AGENTS.md`, `CLAUDE.md` shim, `.gitignore` local agent files, Gemini `context.fileName`). |
| 3 | **Lopopolo & OpenAI Rubric Grader** | Grade `AGENTS.md`, `docs/TESTING.md`, `docs/ARCHITECTURE.md`, and `scripts/check-harness.sh` against executable-only rules (Chakrabarti App. B.5), mechanical-first enforcement, anti-false-proxy proofs, and quiet-success tool legibility. |
| 4 | **Scripts & CI Edge-Case Auditor** | Audit `check-harness.sh`, `build.py`, `validate.py`, `sync.sh`, `harness.yml`, and `ci.yml` for POSIX `sh`/`awk` portability (`dash`, `mawk`, BSD `awk`), CRLF, worktrees, non-ASCII paths, symlink/path-traversal guards, `GITHUB_ACTIONS=true` behavior, and fork-PR concurrency. |
| 5 | **GitHub & Security Deep Auditor** | Audit `.gitignore`, `LICENSE` (exact SPDX `MIT-0`), `SECURITY.md`, `docs/SECURITY.md`, `.github/CODEOWNERS`, `ISSUE_TEMPLATE/*`, `PULL_REQUEST_TEMPLATE.md`, Action SHA pins, `permissions`, and Free vs Pro plan claims. |
| 6 | **Prose & Context-Economy Editor** | Audit line budgets (`AGENTS.md <= 100L`), GFM rendering (no accidental raw `<HTML>` tags), link validity, consistent punctuation, and zero stale/tombstone text. |
| 7 | **Full-Tier SRE & Backend Auditor** | Audit `full` docs (`API`, `DATA_MODEL`, `OPERATIONS`, `OBSERVABILITY`, `DEPLOYMENT`, `runbooks/{incident,rollback}.md`) for canonical env naming, prod mutation boundaries, DB migration safety gates, rollback abort paths, and break-glass SLAs. |
| 8 | **Future-Projects Archetype Auditor** | Stress-test all 3 tiers against diverse project archetypes (CLI/lib, Next.js/Vite full-stack app, Python AI/ML service, Go/Rust backend, monorepo, proprietary vs OSS, greenfield vs brownfield). |
| 9 | **Template PR Reviewer** | Review actual `git diff` of `starter-harness-{minimal,balanced,full}` for unexpected deletions, stray files, mode bits (`+x`), and subset invariants. |
| 10 | **Hub & SSOT PR Reviewer** | Review `starter-harness` docs (`README.md`, `REFERENCES.md`, `RETROFIT.md`, `UPGRADING.md`, `AGENTS.md`) against built siblings for exact counts, clickable URLs, upgrade diff accuracy, and reverse-liveness traps. |

## Pass 2: 4-Subagent Final Post-Fix Sign-Off Gate (Run in Parallel)

After applying every fix, updating `scripts/validate.py` tests, rebuilding, and re-syncing, spawn 4 strict `PASS / FAIL` verifiers:

1. **Final Verifier (Minimal & Balanced):** Full lifecycle, `AGENTS.md` compliance, GFM & `MIT-0`, zero deadlocks.
2. **Final Verifier (Full Tier & SRE):** Canonical env names, prod boundaries, `BOOTSTRAP.md` launch gate, runbook cross-consistency.
3. **Final Verifier (Hub Docs):** Exact counts/tokens, safe non-blocking prompts, clickable links, `RETROFIT.md` & `UPGRADING.md` parity.
4. **Final Verifier (Scripts & CI):** Dual-mode `validate.py`, `build.py` `--out` guards, `sync.sh` atomic preflight, POSIX `check-harness.sh`, SHA-pinned workflows.

**Release Gate:** Do not commit or open PRs until all 4 report `PASS — zero blockers`.

## Historical Bug-Class Regression Checklist

Verify none of these past failure modes have regressed:

- [ ] `validate.py` isolates `GITHUB_ACTIONS=false`, `GIT_CONFIG_GLOBAL=/dev/null`, and explicitly tests `GITHUB_ACTIONS=true` (`::warning::` / `::error::` + `%25`/`%0D`/`%0A` escaping).
- [ ] `check-harness.sh` avoids non-POSIX `awk` extensions (never `RS="\0"`), guards unquoted path loops with `set -f`/`set +f`, checks `[ -e .git ]` (supports worktrees & avoids parent repo leakage), uses `-c core.quotepath=false` and `git grep --untracked`, and keeps `MIT-0` warning bootstrap-only.
- [ ] `harness.yml` and `ci.yml` use `github.ref` (never `github.head_ref`) in `concurrency.group`, pin Node 24+ Actions by full commit SHA with `persist-credentials: false`, and set `timeout-minutes`.
- [ ] `build.py` rejects `--out` targeting `/`, `$HOME`, repo root, ancestors, `templates/`, `scripts/`, `.git/`, or symlinks.
- [ ] No prompt anywhere instructs an agent to run `sh scripts/check-harness.sh --strict` while `BOOTSTRAP.md` still exists.
- [ ] No Markdown heading or prose uses bare `<AngleBrackets>` that GitHub strips as raw HTML.
- [ ] `UPGRADING.md` warns about pruning missing rows from `docs/INDEX.md` (reverse-liveness) on partial packs or proprietary `git rm LICENSE` repos.
- [ ] `docs/DEPLOYMENT.md`, `docs/runbooks/rollback.md`, and `docs/runbooks/incident.md` agree on the exact break-glass PR SLA (`open` within 24h) and canonical lowercase environment names (`local`/`staging`/`production`).
