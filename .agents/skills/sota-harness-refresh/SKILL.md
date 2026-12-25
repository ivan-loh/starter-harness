---
name: sota-harness-refresh
description: >-
  Use when the user asks to refresh, audit, or upgrade the starter-harness
  suite (hub + minimal, balanced, and full templates) against the latest
  state-of-the-art harness engineering research, run a periodic SOTA sweep,
  or execute the full multi-subagent research, distillation, QA, and 4-PR
  maintenance workflow.
---

# Starter Harness SOTA Maintenance & Refresh

Repeatable playbook for auditing and upgrading `starter-harness` (hub + SSOT) and its three template repositories (`starter-harness-minimal`, `starter-harness-balanced`, `starter-harness-full`) without adding context bloat or regressing Day-0 ergonomics.

## Modes

- **Full SOTA Refresh (Quarterly / Semi-Annual):** Run Stages 1–5 end-to-end (parallel web research -> adversarial validation & 80/20 distillation -> SSOT implementation -> deep QA swarm + sign-off -> build, sync, and 4 cross-linked PRs).
- **Targeted Maintenance / Patch:** Skip Stage 1 web research (unless checking specific vendor/SHA updates); run Stage 3 -> Stage 4 (targeted QA + `validate.py --require-tools`) -> Stage 5.

## Non-Negotiable Invariants

1. **SSOT discipline:** Edit only `templates/{minimal,balanced,full}/`, `scripts/`, and hub docs in `starter-harness` (see [AGENTS.md](../../../AGENTS.md)). Never hand-edit `dist/` or sibling repos directly.
2. **Strict additive subset:** Preserve `minimal ⊂ balanced ⊂ full` with zero identical duplicate overrides; keep `minimal` pure docs + `.gitignore` (no `.github/`, `scripts/`, or `docs/INDEX.md`).
3. **Anti-bloat & empirical bar:** Reject trends that add cold-start context tax, cosplay meta-docs, or inline rationale prose inside `AGENTS.md`. Every tier `AGENTS.md` stays `<= 100` lines of executable rules only; `CLAUDE.md` stays a 3-line `@AGENTS.md` shim.
4. **Fresh live verification:** Never trust cached assumptions from prior refreshes — re-verify current GitHub Actions Node runtimes & release commit SHAs, agent CLI memory/instruction specs, and GitHub Free vs paid plan gates every cycle.
5. **Day-0 safe CI:** Structural disasters hard-fail immediately; unfinished setup markers emit non-blocking warnings until `git rm BOOTSTRAP.md`.

## Stage 1: Parallel SOTA Research & Current-State Audit

Read [research-tracks.md](./references/research-tracks.md) and launch parallel read-only `research` subagents covering:

1. **Live 4-repo audit:** Current file trees, line counts, open issues/PRs, and pain points across `starter-harness` and `starter-harness-{minimal,balanced,full}`.
2. **Harness & context engineering SOTA:** Updates since the dates in [REFERENCES.md](../../../REFERENCES.md) across OpenAI Harness Engineering, `lopopolo/harness-engineering`, Anthropic context/memory engineering, Martin Fowler, Thoughtworks Radar, and empirical `arXiv` benchmarks.
3. **Agent platform & CLI specs:** Current instruction-loading behavior for `AGENTS.md`, Claude Code (`CLAUDE.md`/`@` imports), Codex (`AGENTS.override.md`), Gemini CLI (`context.fileName`), OpenCode, Cursor, Windsurf, and Copilot.
4. **GitHub platform, Actions & security hygiene:** Current Actions Node runtime EOL/LTS, latest commit SHAs for `actions/checkout` and `actions/setup-python`, `CODEOWNERS`/Rulesets/PVR/Secret Scanning plan gates, and app-sec baselines.
5. **SRE, backend & template UX:** Runbooks, N-1 migrations, immutable artifact promotion, observability queries, `MIT-0`, and brownfield retrofit / tier upgrade friction.

## Stage 2: Adversarial Validation & 80/20 Distillation

Follow Waves 2–4 in [research-tracks.md](./references/research-tracks.md):

1. Launch parallel **fact-checkers, conflict adjudicators, and an anti-hype red-team critic** to verify every URL, release SHA, version number, and empirical claim — and cut low-signal hype.
2. Launch parallel **distillers** to produce a single prioritized **SOTA Refresh Blueprint** with:
   - **P0 Footguns** (broken defaults, security/CI bugs, EOL runtimes)
   - **P1 High-Leverage Upgrades** (measurable improvement across future projects)
   - **Explicitly Rejected** (trends deliberately excluded and why)
3. **Approval checkpoint:** Unless the user asked for a one-shot run, present the Blueprint and confirm scope before editing files.

## Stage 3: Implement SSOT Layers & Hub Pipeline

1. Cut a fresh branch (e.g., `feat/sota-harness-refresh-<YYYY-MM>`) from up-to-date `main` in all 4 repos.
2. Apply approved updates cleanly in `templates/minimal/`, `templates/balanced/`, `templates/full/`, hub docs (`README.md`, `REFERENCES.md`, `RETROFIT.md`, `UPGRADING.md`, `AGENTS.md`), `scripts/`, and `.github/workflows/ci.yml`.
3. Run the initial build, dual-mode validation (`local` + `GITHUB_ACTIONS=true`), and sibling sync (`sh scripts/sync.sh --force`) so QA reviewers can inspect the exact built sibling repos.

## Stage 4: Deep Pre-PR QA Swarm & Post-Fix Sign-Off

Read [qa-review-swarm.md](./references/qa-review-swarm.md):

1. Launch the **10-specialist Pre-PR QA Swarm** in parallel (Day-0 journey simulator, cross-agent compatibility, Lopopolo/OpenAI rubric grader, scripts/CI/POSIX auditor, GitHub & security auditor, prose/context-economy editor, Full-tier SRE auditor, future-projects archetype auditor, template PR reviewer, hub/SSOT reviewer).
2. Fix every concrete blocker and edge-case bug in `templates/` and hub scripts/docs. Add a permanent regression test in [validate.py](../../../scripts/validate.py) for every newly discovered script/CI/sensor bug class.
3. Rebuild, re-validate (local + `GITHUB_ACTIONS=true`), and re-sync siblings.
4. Run the **4-subagent Final Sign-Off Gate** (`Minimal & Balanced`, `Full & SRE`, `Hub Docs`, `Scripts & CI`). Repeat fixes until all four report `PASS — zero blockers`.

## Stage 5: Commit, Sync Verification & 4 Cross-Linked PRs

Follow [release-and-sync.md](./references/release-and-sync.md):

1. Commit `starter-harness` **first** to obtain the exact 40-char `HUB_SHA`.
2. Commit `starter-harness-{minimal,balanced,full}` with trailer `Synced-From: ivan-loh/starter-harness@<HUB_SHA>`.
3. Verify `sh scripts/sync.sh --dry-run` (without `--force`) passes with zero drift.
4. Push all 4 branches, open 1 PR per repo (cross-linking the hub PR and all 3 sibling PRs), and verify `gh pr checks` is green on `starter-harness`, `starter-harness-balanced`, and `starter-harness-full`.
