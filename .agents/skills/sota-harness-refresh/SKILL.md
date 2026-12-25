---
name: sota-harness-refresh
description: >-
  Audits, upgrades, validates, and syncs the starter-harness SSOT hub and its
  minimal, balanced, and full template repositories across cross-linked PRs.
  Use for quarterly SOTA harness refreshes, periodic research sweeps, or
  targeted template updates requiring sibling sync and PR release. Don't use
  for adopting or upgrading a downstream repo (see RETROFIT.md / UPGRADING.md),
  single-file hub doc/script edits that do not touch templates/, or auditing
  this skill itself.
---

# Starter Harness SOTA Maintenance & Refresh

Maintainer runbook for auditing, upgrading, validating, and releasing `starter-harness` (hub + SSOT) and its sibling template repos (`starter-harness-minimal`, `starter-harness-balanced`, `starter-harness-full`). Always-on SSOT, tier-subset, and line-budget rules live in [AGENTS.md](../../../AGENTS.md).

## Modes

- **Mode A — Full SOTA Refresh (Quarterly / Semi-Annual):** Stages 1 -> 5 (all research/distillation waves, full 10+4 QA panel, sync, and PRs for changed repos).
- **Mode B — Targeted Maintenance / Patch:** Skip Stages 1–2 (unless verifying specific Action SHAs or vendor specs); run Stage 3 -> Stage 4 (only affected QA specialists + matching final verifier(s) + `validate.py --require-tools`) -> Stage 5 (commit/push/PR **only** repos with actual diffs).

## Prerequisites & Portability

- **Host tools:** `git`, `gh` (authenticated with `repo` + `workflow` scopes), `python3`, `PyYAML`, `shellcheck`, `rsync`.
- **Workspace layout:** `HUB_ROOT` (`starter-harness/`) beside `SIBLINGS_DIR` containing `starter-harness-{minimal,balanced,full}`. Auto-discovery triggers when `starter-harness/` is the workspace root (if opened from the parent folder, invoke this `SKILL.md` explicitly or register it in `skills.json`). Under strict sandboxes, ensure all 4 sibling folders are mounted (multi-folder workspace or `--add-dir`).
- **Tool / sandbox split:** The **coordinator** (or an unsandboxed `self` subagent) runs host-network and stateful commands (`gh api`, `gh pr/issue list`, `git fetch/diff/push`, `build.py`, `validate.py`, `sync.sh`) and passes exact outputs to read-only research/review subagents (e.g., Antigravity `research`, Claude Code `Explore`/`general-purpose`). If subagents are unavailable or concurrency-limited, batch into 2–4 workers or run passes sequentially.
- **Refresh invariants:** Every proposed addition must clear the empirical/anti-bloat bar, re-verify live platform specs & Action SHAs (never trust cached assumptions), and preserve Day-0 safe CI (hard-fail structural bugs; warn setup markers until `BOOTSTRAP.md` is removed).

## Stage 1: Parallel SOTA Research & Current-State Audit (Mode A)

Run the coordinator pre-flight (`gh` issue/PR lists, `lopopolo` commits, Action SHAs) and launch Wave 1 Tracks 1–7 from [research-tracks.md](./references/research-tracks.md) against the last baseline in [REFERENCES.md](../../../REFERENCES.md).

## Stage 2: Gap Mapping, Adversarial Fact-Check & 80/20 Distillation (Mode A)

Execute Waves 2–4 in [research-tracks.md](./references/research-tracks.md): map gaps per tier, fact-check citations/SHAs & red-team hype, and merge per-domain distillations into a single **SOTA Refresh Blueprint** kept in conversation or scratch **outside** the git repo. Unless the user asked for a one-shot run, pause for approval before editing.

## Stage 3: Branch, Implement SSOT & Preview Sync

Follow **Sections 1–2** of [release-and-sync.md](./references/release-and-sync.md): run atomic 4-repo preflight (clean trees, open-PR check, non-colliding branch), implement approved edits in `templates/`, `scripts/`, and hub docs, run dual-mode validation (`local` + `GITHUB_ACTIONS=true`), and preview-sync siblings with `--allow-dirty-templates`.

## Stage 4: Two-Pass Pre-PR QA Panel & Sign-Off

Follow [qa-review-panel.md](./references/qa-review-panel.md) using parallel read-only subagents (not `/swarm`):

1. Run Pass 1 specialists (all 10 in Mode A; affected subset in Mode B) against coordinator-supplied diffs, `git status --short`, and validation output.
2. Fix every concrete blocker in `templates/`, `scripts/`, and hub docs, adding permanent regression tests to [validate.py](../../../scripts/validate.py) for any new script/CI/sensor bug class.
3. Rebuild, re-validate (local + `GITHUB_ACTIONS=true`), re-sync siblings, and run Pass 2 Final Sign-Off Verifiers until every required verifier reports `PASS — zero blockers`.

## Stage 5: Hub-First Commit, Parity Proof & Cross-Linked PRs

Follow **Sections 3–4** of [release-and-sync.md](./references/release-and-sync.md): commit `starter-harness` first to capture `HUB_SHA`, commit **only** siblings with actual diffs (placing `Synced-From: ivan-loh/starter-harness@<HUB_SHA>` as the final commit paragraph), verify post-commit parity with `validate.py --require-tools --check-siblings` and `sync.sh --dry-run`, push changed branches, open cross-linked PRs, and confirm live `gh pr checks --watch` passes.
