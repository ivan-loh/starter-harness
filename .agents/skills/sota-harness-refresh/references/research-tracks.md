# SOTA Research, Validation & Distillation Playbook

Use this reference during **Stages 1–2** of `sota-harness-refresh`. Keep every research wave strictly parallel using read-only `research` subagents so main context stays clean.

## Wave 1: Parallel SOTA Web Research & Current-State Audit (6–10 Subagents)

Launch these tracks simultaneously:

1. **Current 4-Repo Baseline Audit:** Inspect `starter-harness` and `starter-harness-{minimal,balanced,full}` — file counts, `AGENTS.md` line counts, open GitHub issues/PRs, last refresh date in `REFERENCES.md`, and any accumulated friction.
2. **OpenAI & Lopopolo Harness Engineering:** Check `https://openai.com/index/harness-engineering/`, `https://github.com/lopopolo/harness-engineering` (`trunk` commits & new chapters), and `https://hyperbo.la/` for updates since the last refresh.
3. **Anthropic, Fowler & Industry Synthesis:** Check Anthropic engineering blog (context engineering, long-running harnesses, Claude Code memory/skills/hooks), `martinfowler.com` harness engineering articles, Mitchell Hashimoto, and latest Thoughtworks Technology Radar blips.
4. **Empirical Academic Benchmarks:** Search `arXiv` and peer-reviewed SE venues for new empirical evaluations of `AGENTS.md`/`CLAUDE.md` bloat, context rot, spec-driven development, and agent verification harnesses.
5. **Cross-Agent Standards & CLI Specs:** Verify live official docs for:
   - `AGENTS.md` spec (`agents.md`)
   - Claude Code (`code.claude.com/docs/en/memory` — fallback order, `@` imports, `CLAUDE.local.md`)
   - OpenAI Codex (`AGENTS.md`, `AGENTS.override.md`, byte caps)
   - Google Gemini CLI (`geminicli.com/docs/cli/gemini-md/` — `context.fileName`)
   - OpenCode, Cursor, Windsurf/Devin, GitHub Copilot
6. **GitHub Platform & Actions Supply Chain:** Verify live:
   - Node runtime lifecycle on GitHub-hosted runners (EOL vs LTS)
   - Latest release tags AND full 40-char commit SHAs for `actions/checkout` and `actions/setup-python` (verify via GitHub releases / `gh api`, never guess SHAs)
   - `github.event.repository.is_template` behavior, Rulesets/CODEOWNERS/PVR/Secret Scanning/Push Protection plan gates (Free vs Pro/Team/Enterprise)
   - Licensee SPDX detection rules for `MIT-0`
7. **Security, SRE & Modern Stack Defaults:** Check evolving AI-coding security baselines (OWASP, RLS/deny-by-default, webhook HMAC, secret scanning, supply-chain pinning), N-1 migrations, immutable artifact promotion, and agent-legible observability.

## Wave 2: Evaluation & Gap Mapping (3–5 Subagents)

Map Wave 1 findings against each tier (`minimal`, `balanced`, `full`, and Hub SSOT):
- Entrypoints, workflow sizing & cold-start token economy
- Core docs, plans, ADRs, governance & security baselines
- Mechanical sensors (`scripts/check-harness.sh`), CI workflows & Hub scripts
- Full-tier SRE / backend docs & live runbooks

## Wave 3: Adversarial Fact-Checking & Anti-Hype Red-Teaming (4–6 Subagents)

Before trusting any recommendation, run parallel skeptics:

1. **Empirical & Citation Fact-Checker:** Verify every paper ID, date, metric, URL, and vendor behavior directly against primary sources. Drop or mark `Inference:` on anything unverified.
2. **GitHub & Action SHA Verifier:** Independently confirm every Action SHA resolves to the claimed release tag and Node runtime, and verify plan-gating statements.
3. **Conflict Adjudicators (Entrypoints / Docs & Sensors):** Resolve contradictions between sources (e.g., vendor-specific features vs model-neutral `AGENTS.md`, comprehensive docs vs ETH Zurich context-cost findings).
4. **Red-Team Anti-Hype Critic:** Actively attack proposed additions. Reject anything failing the criteria below.

### Explicit Rejection Criteria (Say NO When Any Apply)
- Pushes `AGENTS.md` over `100` lines or reintroduces inline rationale prose (Chakrabarti App. B.5).
- Adds pre-baked rigid skill checklists, `.json` rule registries, or cosplay meta-docs into generated template repos.
- Duplicates facts already living in package manifests, schemas, or CI YAML into hand-maintained Markdown tables.
- Breaks Day-0 PR #1 on freshly generated repos (hard-failing on unfinished setup markers before `BOOTSTRAP.md` is deleted).
- Introduces external runtime dependencies into `scripts/check-harness.sh` or `scripts/build.py`.
- Locks generated repos to a single coding agent vendor or single programming language/framework.

## Wave 4: Brutal 80/20 Distillation (3–5 Subagents)

Distill surviving verified changes into a concise **SOTA Refresh Blueprint** with:
1. **P0 — Footguns & Breaking Platform Changes** (must fix immediately)
2. **P1 — High-Leverage SOTA Upgrades** (clear value across future projects)
3. **Exact Tier Boundaries & File-Count Deltas** (`minimal ⊂ balanced ⊂ full`)
4. **Explicitly Rejected List** (documents why hype/bloat was left out so future refreshes don't re-litigate it)
