# Documentation Index

> Owns: Complete one-entry-per-file catalog of docs, governance files, and templates. Update when: durable files are added, removed, renamed, or reassigned.

On-demand catalog — routine coding sessions start in [AGENTS.md](../AGENTS.md) and open files listed here only when needed.

| File | Owns |
| --- | --- |
| `README.md` | Human-facing project overview and quick start |
| `AGENTS.md` | Canonical agent control plane, daily commands, change-type triggers, and DoD |
| `CLAUDE.md` | 3-line Claude Code `@AGENTS.md` eager import shim |
| `BOOTSTRAP.md` | Temporary Day-0 setup checklist (delete once setup completes) |
| `.gitignore` | Baseline secret, OS, editor, and local agent exclusions |
| `.gitattributes` | Line-ending rules (`*.sh` LF enforcement for cross-platform scripts) |
| `LICENSE` | Project license terms (`MIT-0` template default — replace during bootstrap) |
| `CONTRIBUTING.md` | Branch/merge workflow, AI accountability, and reviewer convergence |
| `SECURITY.md` | Public vulnerability reporting policy (GitHub PVR + fallback contact) |
| `CHANGELOG.md` | Curated history of notable shipped changes |
| `docs/PRD.md` | Product problem, users, scope, prioritized requirements, NFRs, and open questions |
| `docs/ARCHITECTURE.md` | Durable system shape, codebase map, dependency rules, invariants, and failure posture |
| `docs/DEVELOPMENT.md` | Runtime prerequisites, extended commands, agent command safety, and repo gotchas |
| `docs/TESTING.md` | Quality gates, change-type proof matrix, validation evidence, and test integrity |
| `docs/SECURITY.md` | Security model, trust boundaries, engineering baselines, and HITL protected zones |
| `docs/DECISIONS.md` | ADR bar, status model, human-approval rule, and ADR index |
| `docs/adr/0000-template.md` | Reusable template for single-decision Architecture Decision Records |
| `docs/RISKS.md` | Active risks, area hardening status, deliberate shortcuts/tech debt, assumptions |
| `docs/ROADMAP.md` | Coarse directional priorities (`Now` / `Next` / `Later`) and decision gates |
| `docs/plans/TEMPLATE.md` | Single living plan template (`docs/plans/<YYYY-MM-DD>-<slug>.md` for Medium/Large work) |
| `.github/CODEOWNERS` | Path-based PR review ownership and HITL protected zones |
| `.github/PULL_REQUEST_TEMPLATE.md` | PR summary, review focus, validation evidence, and references |
| `.github/ISSUE_TEMPLATE/*` | Issue chooser config, bug report, and feature request templates |
| `.github/workflows/harness.yml` | CI workflow invoking `scripts/check-harness.sh` |
| `scripts/check-harness.sh` | Mechanical harness check (structural hard-fails; setup warns until bootstrap finishes) |
