# Starter Harness for AI-Assisted Projects

Lean, stack-agnostic starter harnesses for small product teams building fast with AI — keeping repositories clear, verifiable, and safe for engineers to review, harden, and ship.

Each tier lives in its own GitHub template repository so you can start directly without pruning unused folders.

## Choose a Tier

If you are unsure, start with **`balanced`**.

| Tier | Files (Day-0 / Steady-State) | What's Included (Additive) | Choose When... | Start |
| :--- | :---: | :--- | :--- | :--- |
| **[`minimal`](https://github.com/ivan-loh/starter-harness-minimal)** | 11 / 10 | `AGENTS.md`, 3-line `CLAUDE.md` shim, `BOOTSTRAP.md`, `.gitignore`, `MIT-0` `LICENSE`, `README.md`, `docs/{PRD,ARCHITECTURE,DEVELOPMENT,TESTING}.md`, `docs/plans/TEMPLATE.md` | Prototype, script, internal tool, or small library needing core context and commands with zero CI scripts. | [Use template](https://github.com/ivan-loh/starter-harness-minimal/generate) |
| **[`balanced`](https://github.com/ivan-loh/starter-harness-balanced)** *(default)* | 28 / 27 | Everything in `minimal` + `.gitattributes`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `.github/` (`CODEOWNERS`, PR & issue templates, `harness.yml` CI), `scripts/check-harness.sh`, `docs/{INDEX,SECURITY,DECISIONS,RISKS,ROADMAP}.md`, `docs/adr/` | Most small product teams building a real app that engineers will review, harden, and maintain. | [Use template](https://github.com/ivan-loh/starter-harness-balanced/generate) |
| **[`full`](https://github.com/ivan-loh/starter-harness-full)** | 35 / 34 | Everything in `balanced` + `docs/{API,DATA_MODEL,OPERATIONS,OBSERVABILITY,DEPLOYMENT}.md`, live `docs/runbooks/{incident,rollback}.md` | You ship a service others operate: API consumers, a database with migrations, or production on-call. | [Use template](https://github.com/ivan-loh/starter-harness-full/generate) |

## Quick Start

Use a **Use template** link above, or create via GitHub CLI:

```sh
gh repo create my-project --template ivan-loh/starter-harness-balanced --private --clone
cd my-project
```

*Using a framework scaffolder (`create-next-app`, `create-vite`, etc.) that expects an empty directory?* Scaffold into a temporary directory and move files into the repo, or scaffold first and add the harness via [RETROFIT.md](RETROFIT.md).

1. Follow `BOOTSTRAP.md` (or paste the Day-0 Agent Prompt below into your coding agent).
2. Delete the template banner in `README.md`, replace the 5–6 placeholder tokens, and replace `LICENSE` with your real license (or `git rm LICENSE` for proprietary code).
3. Wire real commands into `AGENTS.md` (`## Commands`) once your stack exists, then run `git rm BOOTSTRAP.md`.

On `balanced` and `full`, `.github/workflows/harness.yml` runs `sh scripts/check-harness.sh` without ambushing PR #1: structural disasters (missing `.gitignore` `.env` rule, tracked `.env`/SSH keys, `AGENTS.md > 150` lines, unindexed or dead `docs/INDEX.md` entries) hard-fail immediately, while unfinished setup markers emit non-blocking warnings until you run `git rm BOOTSTRAP.md`.

## Day-0 Agent Bootstrap Prompt

Paste this into Claude Code, Codex, OpenCode, Cursor/Grok Build, Windsurf/Devin Local, or Copilot immediately after generating your repo:

> Inspect this repository first (manifests, git branch, existing code), then read `BOOTSTRAP.md` and run Phase 1 only. Ask me all missing Phase 1 inputs in one concise batch (project name/description, owner, language or "TBD", default branch, license choice replacing `MIT-0`, security contact if `SECURITY.md` exists, and a 1-paragraph Problem + MVP Scope + Non-Goals for `docs/PRD.md`). Apply confirmed facts only (deleting `SECURITY.md`'s top stub comment if present and never inventing commands, tests, SLAs, or architecture), then run `sh scripts/check-harness.sh` (if present — expect exit 0 with only the `BOOTSTRAP.md still present` warning) and report exact results.

*Optional — Gemini CLI users:* To load `AGENTS.md` natively (alongside `GEMINI.md`), set `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` in `~/.gemini/settings.json` or `.gemini/settings.json`.

## How the Harness Works

- **`AGENTS.md`** is the single canonical, model-neutral agent control plane (`<= 100` lines): daily commands, working rules, 4-tier change-sizing rubric, compact pre-edit table, and Definition of Done.
- **`CLAUDE.md`** is a 3-line `@AGENTS.md` eager import shim (so Claude Code loads `AGENTS.md` reliably even if `CLAUDE.local.md` or `/init` is used).
- **`BOOTSTRAP.md`** is a self-deleting Day-0 checklist (`git rm BOOTSTRAP.md` when done — zero permanent context tax).
- **`docs/INDEX.md`** (`balanced`/`full`) is an on-demand one-entry-per-file catalog, never mandatory on cold start.
- **`docs/plans/TEMPLATE.md`** is a single flat living plan for Medium/Large changes only (skip for Trivial/Small edits).
- **`.gitattributes`** (`balanced`/`full`) enforces LF line endings on `*.sh` so `scripts/check-harness.sh` runs cleanly across Windows, macOS, and Linux.
- **Self-deleting `Template stub:` markers:** Unfilled docs carry `> Template stub: ...` — delete the line once real facts are written (or delete permanently inapplicable optional docs with owner confirmation).

## Periodic Maintenance & Engineer Handoff Prompts

Keep these out of generated repos and paste on demand (monthly or before Day-60 engineering handoff):

**Doc-Gardening Sweep:**
> Audit `AGENTS.md`, `docs/INDEX.md` (if present), `docs/plans/`, `docs/adr/` vs `docs/DECISIONS.md` (if present), and every `docs/*.md` file against live code and manifests. Run safe, non-blocking verification commands from `AGENTS.md` and `docs/DEVELOPMENT.md` (never long-running dev servers), flag broken commands, undocumented env vars, stale `Template stub:` lines, stale shipped plans, obsolete `AGENTS.md` rules, or architecture drift, fix factual drift in the owning docs only (never invent product intent or SLAs), and run `sh scripts/check-harness.sh` (if present).

**Day-60 Engineer Handoff Audit:**
> Inspect this repository as an incoming Staff Engineer preparing for production hardening. Report: (1) cold-start command verification from `AGENTS.md` + `docs/DEVELOPMENT.md`; (2) real test/CI coverage vs `docs/TESTING.md` gaps; (3) auth, secret, dependency, and migration risks vs `docs/SECURITY.md` / `docs/RISKS.md` (if present); (4) hidden human knowledge missing from `docs/`. Update factual gaps and log unresolved hardening work in `docs/RISKS.md` (if present; otherwise `docs/PRD.md` Open Questions).

## Retrofit & Upgrading

- **Existing repository?** See **[RETROFIT.md](RETROFIT.md)** for non-destructive installation and a brownfield agent prompt.
- **Upgrading tiers (`minimal -> balanced -> full`) or `v0.1.0 -> v0.2.0`?** See **[UPGRADING.md](UPGRADING.md)** for the canonical-owner relocation map and modular Add-on Packs.

## Placeholder Tokens

Templates use at most **6** placeholder tokens (`5` in `minimal`, `6` in `balanced`/`full`):

- `{{PROJECT_NAME}}`
- `{{PROJECT_DESCRIPTION}}`
- `{{OWNER_NAME}}`
- `{{PRIMARY_LANGUAGE}}`
- `{{DEFAULT_BRANCH}}`
- `{{SECURITY_CONTACT}}` *(`balanced` and `full` only, in `SECURITY.md`)*

## Licensing

- This hub repository (`starter-harness`) is licensed under the **[MIT License](LICENSE)**.
- The three template repositories (`minimal`, `balanced`, `full`) are licensed under **[MIT-0 (MIT No Attribution)](https://spdx.org/licenses/MIT-0.html)** so teams can freely adopt them into proprietary or open-source projects and replace `LICENSE` with their own terms without carrying upstream copyright notices.

## Maintainers & References

- `templates/{minimal,balanced,full}/` in this repository is the single source of truth for all three template repositories (see [AGENTS.md](AGENTS.md)). Run `python3 scripts/build.py` and `python3 scripts/validate.py --require-tools` before syncing via `sh scripts/sync.sh`.
- To run a full periodic SOTA research, QA panel, and cross-linked PR refresh cycle, use the maintainer skill in [.agents/skills/sota-harness-refresh/SKILL.md](.agents/skills/sota-harness-refresh/SKILL.md).
- Curated primary sources and empirical rationale live in **[REFERENCES.md](REFERENCES.md)**.
