# Project Bootstrap

> Temporary setup checklist for a newly generated repository. Complete Phases 1–3, then delete this file (`git rm BOOTSTRAP.md`). Never use `BOOTSTRAP.md` as an ongoing backlog.

## Day-0 Agent Prompt (Copy & Paste)

```text
Inspect this repository first (manifests, git branch, existing code), then read BOOTSTRAP.md and run Phase 1 only.
Ask me all missing Phase 1 inputs in ONE concise batch:
1. Project name and 1-sentence description
2. Primary owner or team name
3. Primary language/stack (or "TBD" if undecided) and default branch
4. License choice to replace the MIT-0 template license (e.g., Proprietary / delete LICENSE, MIT + year/holder, or Apache-2.0)
5. Security fallback contact (email or private channel) for SECURITY.md alongside GitHub Private Vulnerability Reporting
6. A 1-paragraph Problem statement, MVP In-Scope summary, and 2–4 Non-Goals for docs/PRD.md

After I reply: apply confirmed facts only — delete the README banner, replace tokens across README.md, docs/DEVELOPMENT.md, docs/TESTING.md, CONTRIBUTING.md, and SECURITY.md (deleting SECURITY.md's top stub comment), apply my confirmed LICENSE choice and update README.md + docs/INDEX.md, fill Problem/Scope/Non-Goals in docs/PRD.md (replacing untouched example rows with TBD before deleting its `Template stub:` line), extend `.gitignore` if a stack already exists, then run `sh scripts/check-harness.sh` (expect exit 0 with only the `BOOTSTRAP.md still present` warning — do NOT delete BOOTSTRAP.md in Phase 1). Never invent commands, tests, SLAs, or architecture; leave untouched docs with their `Template stub:` line.
```

## Phase 1: Day-0 Setup (< 2 Minutes)

- [ ] Delete the template banner block at the top of `README.md`.
- [ ] Replace the 6 template tokens (`{{PROJECT_NAME}}`, `{{PROJECT_DESCRIPTION}}`, `{{OWNER_NAME}}`, `{{PRIMARY_LANGUAGE}}`, `{{DEFAULT_BRANCH}}`, `{{SECURITY_CONTACT}}`) and delete the top HTML comment in `SECURITY.md` (use `TBD` if primary language is undecided).
- [ ] **License decision:** `LICENSE` ships as `MIT-0` so you can freely adopt the template. Replace `LICENSE` with your real license (e.g., MIT/Apache-2.0 with your copyright) or `git rm LICENSE` for proprietary code, then update the `LICENSE` line in `README.md` and `docs/INDEX.md`.
- [ ] In repo Settings -> Advanced Security, enable **Dependabot alerts**, plus **Private Vulnerability Reporting** *(public repos)* and **Secret Scanning + Push Protection** *(public repos or supported plans; otherwise add `gitleaks`/`trufflehog` in CI)*.
- [ ] Review `.gitignore` and append language/framework build ignores once a stack is chosen.
- [ ] Fill in **Problem** and **Scope & Non-Goals** in `docs/PRD.md` and delete its `Template stub:` line once real facts are written.

## Phase 2: First Stack, Governance & Core Truth

- [ ] Wire real daily commands (`Install`, `Run`, `Test`, `Lint / Format`, `Build / Verify`) into `AGENTS.md` (`## Commands`).
- [ ] Fill in runtime prerequisites, env vars, extended commands, and gotchas in `docs/DEVELOPMENT.md`, and quality gates in `docs/TESTING.md`.
- [ ] Fill in initial codebase map, dependency rules, invariants, and failure posture in `docs/ARCHITECTURE.md`, and threat model / baselines in `docs/SECURITY.md`.
- [ ] Uncomment and populate `.github/CODEOWNERS` with real GitHub handles when ready for review routing (enable *"Require review from Code Owners"* in Rulesets/Branch Protection; private repos require GitHub Pro/Team/Enterprise).
- [ ] Add stack CI checks once the real stack is known (keeping `.github/workflows/harness.yml` active).

## Phase 3: Delete Bootstrap Artifacts

- [ ] Run `git rm BOOTSTRAP.md`, then remove the top setup line from `AGENTS.md`, step 1 (`BOOTSTRAP.md`) from `README.md`, and the `BOOTSTRAP.md` row from `docs/INDEX.md`.
- [ ] Run `sh scripts/check-harness.sh` and confirm exit `0` with zero errors.
- [ ] Move any open risks or deferred hardening shortcuts to `docs/RISKS.md` (including the pre-production launch gate below so `BOOTSTRAP.md` is not kept open).

## Pre-Production Launch Gate (Track in `docs/RISKS.md`)

Before serving live production traffic, populate `docs/API.md`, `docs/DATA_MODEL.md`, `docs/OPERATIONS.md`, `docs/OBSERVABILITY.md`, `docs/DEPLOYMENT.md`, and pre-fill + staging-drill `docs/runbooks/incident.md` and `docs/runbooks/rollback.md`. Only delete a permanently inapplicable doc (and its `docs/INDEX.md` entry) with explicit owner confirmation.

---

*Optional — Gemini CLI users:* To load `AGENTS.md` natively (alongside `GEMINI.md`), set `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` in `~/.gemini/settings.json` or `.gemini/settings.json`.
