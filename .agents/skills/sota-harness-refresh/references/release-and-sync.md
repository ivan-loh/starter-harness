# Build, Validation, Sync & Cross-Linked PR Release Runbook

Use **Sections 1–2** during **Stage 3** (and Stage 4 re-syncs) and **Sections 3–4** during **Stage 5**. Every shell block below is self-contained (`set -eu` with explicit `HUB_ROOT` and `SIBLINGS_DIR` anchoring) so it runs reliably across stateless agent tool calls.

---

## 1. Atomic Preflight & Branch Setup (Stage 3)

Set `HUB_ROOT` and `SIBLINGS_DIR` explicitly (works regardless of starting CWD or git worktrees):

```sh
set -eu
HUB_ROOT="/home/dev/Projects/Personal/starter-harness"   # adjust if cloned elsewhere
SIBLINGS_DIR="$(CDPATH='' cd -- "$HUB_ROOT/.." && pwd)"  # parent dir holding all 4 repos
BRANCH="feat/sota-harness-refresh-$(date +%Y-%m-%d)"     # Mode B: e.g. fix/<slug>-$(date +%Y-%m-%d)

# 1. Verify host tools, auth, and git identity
for bin in git gh python3 rsync shellcheck; do
  command -v "$bin" >/dev/null 2>&1 || { echo "Missing tool: $bin" >&2; exit 1; }
done
gh auth status >/dev/null

# 2. Verify all 4 repos exist (clone missing siblings if needed)
[ -e "$HUB_ROOT/.git" ] || { echo "Missing hub repo: $HUB_ROOT" >&2; exit 1; }
for tier in minimal balanced full; do
  [ -e "$SIBLINGS_DIR/starter-harness-$tier/.git" ] || \
    gh repo clone "ivan-loh/starter-harness-$tier" "$SIBLINGS_DIR/starter-harness-$tier"
done

# 3. Atomic preflight across all 4 repos BEFORE creating any branch
for repo in starter-harness starter-harness-minimal starter-harness-balanced starter-harness-full; do
  R="$SIBLINGS_DIR/$repo"
  OPEN_PRS=$(gh pr list --repo "ivan-loh/$repo" --state open --json number,headRefName -q '.[] | "#\(.number) (\(.headRefName))"')
  if [ -n "$OPEN_PRS" ]; then
    printf 'STOP: Open PR(s) exist on %s:\n%s\nDecide whether to update existing branch or merge first.\n' "$repo" "$OPEN_PRS" >&2
    exit 1
  fi
  if [ -n "$(git -C "$R" status --porcelain)" ]; then
    printf 'STOP: Dirty working tree in %s — commit or stash before branching.\n' "$R" >&2
    exit 1
  fi
  if git -C "$R" show-ref --verify --quiet "refs/heads/$BRANCH" \
    || git -C "$R" ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then
    printf 'STOP: Branch %s already exists locally or on origin in %s — append a unique suffix.\n' "$BRANCH" "$repo" >&2
    exit 1
  fi
done

# 4. Fetch origin/main explicitly (safe on single-branch clones) and branch without tracking origin/main
for repo in starter-harness starter-harness-minimal starter-harness-balanced starter-harness-full; do
  R="$SIBLINGS_DIR/$repo"
  git -C "$R" fetch origin +refs/heads/main:refs/remotes/origin/main
  git -C "$R" checkout --no-track -b "$BRANCH" origin/main
done
```

---

## 2. Build, Dual-Mode Validation & Preview Sync (Stages 3–4)

Use `--allow-dirty-templates` (NOT `--force`) during pre-commit QA preview so sibling clean-tree, default-branch, and `Synced-From:` guards stay active. *(Only pass `--force` on a sibling after explicitly auditing its `origin/main` HEAD if an out-of-band commit lacked a `Synced-From:` trailer, or when re-syncing already-previewed uncommitted sibling diffs in Stage 4.)*

```sh
set -eu
HUB_ROOT="/home/dev/Projects/Personal/starter-harness"
SIBLINGS_DIR="$(CDPATH='' cd -- "$HUB_ROOT/.." && pwd)"
cd -- "$HUB_ROOT"

chmod +x templates/balanced/scripts/check-harness.sh scripts/build.py scripts/validate.py scripts/sync.sh
python3 scripts/build.py
python3 scripts/validate.py --require-tools
GITHUB_ACTIONS=true python3 scripts/validate.py --require-tools

# First preview sync (requires clean siblings on feature branch with Synced-From trailer):
sh scripts/sync.sh --allow-dirty-templates --siblings-dir "$SIBLINGS_DIR"
python3 scripts/validate.py --require-tools --check-siblings "$SIBLINGS_DIR"
```

---

## 3. Hub-First & Changed-Tier-Only Commits (Stage 5)

Check `git config user.email` first (pass `-c user.name="..." -c user.email="..."` per commit if unset — never mutate global git config). Inspect `git status --short` before staging so stray scratch files are never committed.

```sh
set -eu
HUB_ROOT="/home/dev/Projects/Personal/starter-harness"
SIBLINGS_DIR="$(CDPATH='' cd -- "$HUB_ROOT/.." && pwd)"
BRANCH=$(git -C "$HUB_ROOT" branch --show-current)
[ -n "$BRANCH" ] && [ "$BRANCH" != "main" ] || { echo "Refusing to commit on main/detached HEAD" >&2; exit 1; }

# 1. Inspect and commit starter-harness FIRST to obtain exact 40-char HUB_SHA
git -C "$HUB_ROOT" status --short
# (Verify zero unexpected files; stage and commit hub changes)
git -C "$HUB_ROOT" add -A
git -C "$HUB_ROOT" commit -m "feat: SOTA harness refresh (<version>)"
HUB_SHA=$(git -C "$HUB_ROOT" rev-parse HEAD)
[ "${#HUB_SHA}" -eq 40 ] || { echo "Invalid HUB_SHA" >&2; exit 1; }

# 2. Commit ONLY sibling repos that actually changed; Synced-From MUST be the final -m paragraph
for tier in minimal balanced full; do
  TARGET="$SIBLINGS_DIR/starter-harness-$tier"
  if [ -n "$(git -C "$TARGET" status --porcelain)" ]; then
    git -C "$TARGET" status --short
    git -C "$TARGET" add -A
    git -C "$TARGET" commit \
      -m "feat: SOTA harness refresh ($tier <version>)" \
      -m "Synced-From: ivan-loh/starter-harness@$HUB_SHA"
  else
    echo "No changes in starter-harness-$tier — removing unused branch $BRANCH"
    git -C "$TARGET" checkout main
    git -C "$TARGET" merge --ff-only origin/main
    git -C "$TARGET" branch -d "$BRANCH"
  fi
done

# 3. Post-commit parity + clean dry-run proof
cd -- "$HUB_ROOT"
python3 scripts/validate.py --require-tools --check-siblings "$SIBLINGS_DIR"
sh scripts/sync.sh --dry-run --siblings-dir "$SIBLINGS_DIR"
```

---

## 4. Push, Non-Interactive Cross-Linked PRs & Live CI Verification (Stage 5)

Push and open PRs **only** for repos with commits ahead of `origin/main` (1 PR for hub-only patches, 2 for `full`-only, 3 for `balanced`+`full`, 4 for all tiers). Always pass `--title` and `--body` / `--body-file -` to `gh pr create` so it never blocks on interactive prompts:

```sh
set -eu
HUB_ROOT="/home/dev/Projects/Personal/starter-harness"
SIBLINGS_DIR="$(CDPATH='' cd -- "$HUB_ROOT/.." && pwd)"
BRANCH=$(git -C "$HUB_ROOT" branch --show-current)

for repo in starter-harness starter-harness-minimal starter-harness-balanced starter-harness-full; do
  R="$SIBLINGS_DIR/$repo"
  CUR=$(git -C "$R" branch --show-current)
  if [ "$CUR" = "$BRANCH" ] && [ "$(git -C "$R" rev-list --count origin/main..HEAD)" -gt 0 ]; then
    git -C "$R" push -u origin "$BRANCH"
  fi
done
```

1. Create the Hub PR first via `gh pr create --repo ivan-loh/starter-harness --base main --head "$BRANCH" --title "..." --body-file -`, capturing its URL in `$HUB_PR`.
2. Create PRs for each pushed sibling (`--title` + `--body-file -`), referencing `ivan-loh/starter-harness@$HUB_SHA`, `$HUB_PR`, and exact validation output; capture their URLs.
3. Update `$HUB_PR` via `gh pr edit "$HUB_PR"` to cross-link every opened sibling PR URL.
4. Wait for live GitHub Actions checks on every opened CI-enabled PR (`starter-harness`, `starter-harness-balanced`, `starter-harness-full`; `starter-harness-minimal` intentionally has no CI workflow). If Actions registration lags by a few seconds, retry once before `--watch`:
   ```sh
   gh pr checks "$HUB_PR" --watch --interval 3
   gh pr checks "$BAL_PR" --watch --interval 3   # if opened
   gh pr checks "$FULL_PR" --watch --interval 3  # if opened
   ```
