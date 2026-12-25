# References

> Owns: Curated primary sources and empirical rationale behind the starter-harness structure. Update when: scaffold architecture changes based on new primary evidence or updated platform specs.

## How to Read This

- Sources below ground specific design choices across `minimal`, `balanced`, and `full`; not every source prescribes this exact layout.
- Where a source motivates a synthesis pattern rather than a literal filename, that relationship is marked **`Inference:`**.

## Harness Engineering & Empirical Context Evidence

- **OpenAI — Harness engineering: leveraging Codex in an agent-first world** (Ryan Lopopolo, Feb 2026)
  - Grounds repository-as-system-of-record, short `AGENTS.md` as a table-of-contents map (`<= 100` lines), progressive disclosure into `docs/`, mechanical verifiers with remediation errors, and real-environment proof.
  - Source: <https://openai.com/index/harness-engineering/>

- **Ryan Lopopolo — Harness Engineering Anthology & Field Guide (`trunk`)** (Jul 2026) & ***Tell the Model How to Work, Not What to Do*** (Aug 2026)
  - Grounds the `@AGENTS.md` Claude shim pattern, avoiding rigid pre-baked skill checklists, tool legibility (quiet success, never masking exit codes), false-proxy proof distinctions, and reviewer convergence norms.
  - Sources: <https://github.com/lopopolo/harness-engineering/tree/trunk> · <https://hyperbo.la/w/tell-the-model-how-to-work/>

- **Birgitta Böckeler (martinfowler.com) — Harness engineering for coding agent users** (Apr 2026)
  - Grounds pairing feedforward **Guides** (`AGENTS.md`, `docs/`) with deterministic computational **Sensors** (`scripts/check-harness.sh`, CI, type/lint/test gates).
  - Source: <https://martinfowler.com/articles/harness-engineering.html>

- **ETH Zurich & LogicStar.ai — *Evaluating AGENTS.md* (`arXiv:2602.11988` v3, Sep 2026)**
  - Empirical benchmark showing verbose or LLM-generated context files inflate inference cost (+20–23%) without improving task resolution, largely due to redundancy with existing docs.
  - `Inference:` Directly grounds slashing cold-start hops, keeping `AGENTS.md` strictly minimal/non-inferable, capping core docs, and removing redundant meta-docs.
  - Source: <https://arxiv.org/abs/2602.11988>

- **Kushal Chakrabarti — *Why Does CLAUDE.md Keep Growing? Catastrophic Remembering in Agentic Coding* (`arXiv:2608.11095` v2, Nov 2026)**
  - Documents monotonic instruction-file bloat (+226% across 1,867 repos) and shows (Appendix B.5) that rationale comments left inline for the executor *increase* bloat unless stripped.
  - `Inference:` Grounds keeping `AGENTS.md` strictly executable rules (no inline rationale prose) and keeping rationale in `REFERENCES.md`, ADRs, or code comments.
  - Source: <https://arxiv.org/abs/2608.11095>

- **Anthropic — Effective context engineering for AI agents** (Sep 2025) & **Effective harnesses for long-running agents** (Nov 2025)
  - Grounds finite attention budgets / anti-context-rot, just-in-time retrieval, durable cross-session state, and real end-to-end verification before claiming completion.
  - Sources: <https://www.anthropic.com/research/effective-context-engineering-for-ai-agents> · <https://www.anthropic.com/research/effective-harnesses-for-long-running-agents>

- **Mitchell Hashimoto — My AI Adoption Journey** (Feb 2026)
  - Grounds incremental harness evolution (Step 5): encode recurring agent failures into durable checks and concise repo rules rather than speculative upfront essays.
  - Source: <https://mitchellh.com/writing/my-ai-adoption-journey>

- **Thoughtworks Technology Radar Vol. 35 — *AI-driven documentation sprawl* & *Agent instruction bloat*** (Nov 2026)
  - Caution blips warning against multi-file AI-generated spec mud and overgrown instruction files.
  - `Inference:` Directly grounds collapsing 3-file `docs/specs/*` into 1 flat `docs/plans/TEMPLATE.md`, the 4-tier change-sizing rubric, and pruning tombstone docs.
  - Sources: <https://www.thoughtworks.com/radar/techniques/ai-driven-documentation-sprawl> · <https://www.thoughtworks.com/radar/techniques/agent-instruction-bloat>

## Canonical Agent Standards & Tool Docs

- **AGENTS.md Specification (Linux Foundation / AAIF)**
  - Open, model-neutral agent entry point supported natively across Codex, Claude Code, Copilot, Cursor/Grok Build, Windsurf/Devin Local, and OpenCode.
  - Source: <https://agents.md/>

- **Anthropic — Claude Code Memory (`CLAUDE.md`)**
  - Documents native `AGENTS.md` fallback, `CLAUDE.md`/`CLAUDE.local.md` shadowing behavior, eager `@AGENTS.md` imports (max depth 4 hops), `<200`-line adherence target, and explicit deprecation of prose routing to `AGENTS.md`.
  - Source: <https://code.claude.com/docs/en/memory>

- **OpenAI Codex `AGENTS.md` Configuration** & **OpenCode Instructions**
  - Documents root-to-subdirectory discovery, `AGENTS.override.md` local overrides, `32 KiB` default cap in Codex, and multi-agent `AGENTS.md` precedence.
  - Sources: <https://learn.chatgpt.com/docs/agent-configuration/agents-md> · <https://opencode.ai/docs/instructions/>

- **Google Gemini CLI Context (`GEMINI.md` & `context.fileName`)**
  - Documents nested `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` configuration so Gemini CLI loads `AGENTS.md` alongside `GEMINI.md`.
  - Source: <https://geminicli.com/docs/cli/gemini-md/>

## Planning & Execution Workflows

- **OpenAI Cookbook — Using `PLANS.md` for multi-hour problem solving** (Oct 2025)
  - Grounds single self-contained living plans with progress, discoveries, decision log, and handoff state in `docs/plans/TEMPLATE.md`.
  - Source: <https://developers.openai.com/cookbook/articles/codex_exec_plans>

- **GitHub Blog — Spec-Driven Development with AI** (Sep 2025)
  - `Inference:` Informs the Gate 1 (Spec/Plan approval) and Gate 2 (Ship & Compound) checkpoints inside our lightweight flat `docs/plans/TEMPLATE.md`.
  - Source: <https://blog.github.com/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/>

## GitHub Platform & Licensing Conventions

- **GitHub Repository Surface Docs:** [READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes), [Contributing Guidelines](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors), [Security Policy (`SECURITY.md`)](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/add-security-policy), [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners), [Issue & PR Templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates), and [Template Repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository).
- **SPDX `MIT-0` (`MIT No Attribution`):** OSI-approved, GitHub-recognized no-attribution template license preventing commercial attribution residue and accidental MIT relicensing.
  - Source: <https://spdx.org/licenses/MIT-0.html>

## Architecture, Security, Operations & Release Hygiene

- **[C4 Model](https://c4model.com/diagrams)** & **[matklad — `ARCHITECTURE.md`](https://matklad.github.io/2021/02/06/ARCHITECTURE.md.html)** — Grounds coarse codebase maps and System Context/Container views in `docs/ARCHITECTURE.md`.
- **[Alexis King — *Parse, don't validate*](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/)** — Grounds ingress boundary parsing in `docs/ARCHITECTURE.md`.
- **[Martin Fowler — Architecture Decision Records](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html)** — Grounds short, immutable, superseded ADRs in `docs/DECISIONS.md` and `docs/adr/`.
- **[OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)** — Grounds assets, trust boundaries, and threat controls in `docs/SECURITY.md`.
- **[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/)** & **[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html)** — Grounds `CHANGELOG.md` and `docs/DEPLOYMENT.md`.
- **[Google SRE Book](https://sre.google/sre-book/table-of-contents/)** & **[OpenTelemetry Signals](https://opentelemetry.io/docs/concepts/signals/)** — Grounds SLOs, operational ownership, live runbooks, and telemetry queries in `full`'s `docs/OPERATIONS.md`, `docs/OBSERVABILITY.md`, and `docs/runbooks/`.
