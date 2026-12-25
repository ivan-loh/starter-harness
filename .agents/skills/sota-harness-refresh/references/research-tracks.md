# SOTA Research, Validation & Distillation Playbook

Use this reference during **Stages 1–2** of `sota-harness-refresh` (Mode A). Use your harness's read-only research/explore subagents (e.g., Antigravity `research`, Claude Code `general-purpose`/`Explore`). If subagents are unavailable or concurrency-limited, batch tracks into 2–4 workers or run sequentially while keeping Wave 3 fact-checking intact.

## Coordinator Pre-Flight (Run Once Before Wave 1)

Because read-only research subagents typically lack shell network access and `~/.config/gh` credentials, run these host-network lookups from the **coordinator** (or an unsandboxed `self` subagent) first and pass their outputs to Wave 1 & Wave 3:

```sh
# 1. Check open PRs / issues across all 4 repos
for repo in starter-harness starter-harness-minimal starter-harness-balanced starter-harness-full; do
  echo "=== $repo ==="
  gh pr list --repo "ivan-loh/$repo" --state open
  gh issue list --repo "ivan-loh/$repo" --state open
done

# 2. Check recent upstream harness-engineering trunk commits
gh api "repos/lopopolo/harness-engineering/commits?sha=trunk&per_page=10" \
  --jq '.[] | "\(.commit.author.date) \(.sha[0:7]) \(.commit.message | split("\n")[0])"'

# 3. Resolve exact dereferenced commit SHAs + Node runtime for pinned Actions (handles annotated tags safely)
for action in actions/checkout actions/setup-python; do
  TAG=$(gh api "repos/$action/releases/latest" --jq .tag_name)
  SHA=$(gh api "repos/$action/commits/$TAG" --jq .sha)
  RUNTIME=$(gh api "repos/$action/contents/action.yml?ref=$SHA" --jq .content | base64 -d | grep -E 'using:' | head -n 1)
  printf '%s %s -> %s (%s)\n' "$action" "$TAG" "$SHA" "$RUNTIME"
done
```

Fetch `origin/main` across all 4 repos (without switching dirty trees) so Track 1 audits the real current baseline rather than stale local branches.

## Wave 1: Parallel SOTA Research & Current-State Audit (7 Tracks)

Launch Tracks 1–7 in parallel (web search + local read-only file reads):

1. **Current 4-Repo Baseline Audit:** Inspect `HUB_ROOT` and `SIBLINGS_DIR/starter-harness-{minimal,balanced,full}` (file counts, `AGENTS.md` line counts, `REFERENCES.md` last refresh date, plus coordinator's open PR/issue snapshot).
2. **OpenAI & Lopopolo Harness Engineering:** Check `https://openai.com/index/harness-engineering/`, `lopopolo/harness-engineering` (using coordinator commit list + web search), and `https://hyperbo.la/` for updates since the last refresh.
3. **Anthropic, Fowler & Industry Synthesis:** Check Anthropic engineering blog (context engineering, long-running harnesses, Claude Code memory/skills/hooks), `martinfowler.com` harness engineering articles, Mitchell Hashimoto, and latest Thoughtworks Technology Radar blips.
4. **Empirical Academic Benchmarks:** Search `arXiv` and SE venues for new empirical evaluations of `AGENTS.md`/`CLAUDE.md` bloat, context rot, spec-driven development, and verification harnesses.
5. **Cross-Agent Standards & CLI Specs:** Verify live official docs for `agents.md`, Claude Code (`code.claude.com/docs/en/memory` & `skills`), Codex (`AGENTS.md`/`AGENTS.override.md`), Gemini CLI (`geminicli.com/docs/cli/gemini-md/` & `skills`), OpenCode, Cursor, Windsurf/Devin, and GitHub Copilot.
6. **GitHub Platform, Actions & Licensing:** Cross-check coordinator's live Action SHA/runtime snapshot against runner Node EOL announcements, `github.event.repository.is_template`, Rulesets/CODEOWNERS/PVR/Secret Scanning plan gates (Free vs paid), and Licensee SPDX `MIT-0` rules.
7. **Security, SRE & Adoption Ergonomics:** Check evolving AI-coding app-sec baselines (OWASP, RLS/deny-by-default, webhook HMAC, supply-chain pinning), N-1 migrations, immutable artifact promotion, observability probes, and brownfield `RETROFIT.md` / `UPGRADING.md` friction.

## Wave 2: Evaluation & Gap Mapping (3–4 Subagents)

Map Wave 1 findings against each layer:
1. Entrypoints, workflow sizing & cold-start context economy
2. Core docs, plans, ADRs, governance & security baselines
3. Mechanical sensors (`check-harness.sh`), CI workflows & Hub scripts (`build.py`/`validate.py`/`sync.sh`)
4. Full-tier SRE / backend docs & live runbooks

## Wave 3: Adversarial Fact-Checking & Anti-Hype Red-Teaming (4 Subagents)

1. **Empirical & Citation Fact-Checker:** Verify every paper ID, date, metric, URL, and vendor behavior against primary sources. Drop or label `Inference:` on anything indirect.
2. **Platform & SHA Cross-Checker:** Cross-check proposed workflow SHAs, runtimes, and GitHub plan claims against the coordinator's live `gh api` outputs. *(Sandbox rule: if a subagent cannot verify a SHA via host `gh api`, mark it `UNVERIFIED_SHA` for the coordinator to verify before any workflow edit.)*
3. **Conflict Adjudicator:** Resolve tensions between sources (e.g., vendor-specific features vs model-neutral `AGENTS.md`; comprehensive guidance vs ETH Zurich context-cost overhead).
4. **Red-Team Anti-Hype Critic:** Kill every proposal failing the rejection criteria below.

### Explicit Rejection Criteria
- Pushes any tier `AGENTS.md` over `100` lines or adds inline rationale prose (Chakrabarti App. B.5).
- Adds pre-baked rigid skill checklists, `.json` rule registries, or cosplay meta-docs into generated template repos.
- Duplicates facts living in manifests, schemas, or CI YAML into hand-maintained Markdown tables.
- Breaks Day-0 PR #1 on freshly generated repos (hard-failing setup markers before `BOOTSTRAP.md` is removed).
- Adds external runtime dependencies to `scripts/check-harness.sh` or `scripts/build.py`.
- Locks generated repos to one agent vendor or one language/framework.

## Wave 4: Brutal 80/20 Distillation (4 Domain Distillers -> 1 Blueprint)

Partition Wave 4 by disjoint ownership so outputs merge cleanly without overlap:
1. **`minimal` & Entrypoints Distiller**
2. **`balanced`, Sensors & Security Distiller**
3. **`full` SRE & Runbooks Distiller**
4. **Hub Docs, SSOT Scripts & Rejection-List Distiller**

The coordinator merges all 4 into one **SOTA Refresh Blueprint** (`P0 Footguns`, `P1 High-Leverage Upgrades`, `Tier File-Count Deltas`, `Explicitly Rejected`) stored in conversation or an external scratch directory — **never** write `BLUEPRINT.md` inside the git repo working tree.
