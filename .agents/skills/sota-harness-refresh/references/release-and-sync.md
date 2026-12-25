# Build, Validation, Sync & 4-PR Release Runbook

Use this reference during **Stage 3** and **Stage 5** of `sota-harness-refresh`.

## 1. Branch Setup (All 4 Repos)

Confirm clean working trees and up-to-date `main` before branching:

```sh
BRANCH="feat/sota-harness-refresh-$(date +%Y-%m)"
for repo in starter-harness starter-harness-minimal starter-harness-balanced starter-harness-full; do
  git -C "../$repo" fetch origin main
  git -C "../$repo" checkout -b "$BRANCH" origin/main
done
```

## 2. Build, Dual-Mode Validation & Sibling Sync

Run from the `starter-harness` root:

```sh
chmod +x templates/balanced/scripts/check-harness.sh scripts/build.py scripts/validate.py scripts/sync.sh
python3 scripts/build.py
python3 scripts/validate.py --require-tools
GITHUB_ACTIONS=true python3 scripts/validate.py --require-tools
sh scripts/sync.sh --force
python3 scripts/validate.py --require-tools --check-siblings ..
```

All commands must exit `0` with zero warnings or errors. (Ensure `dist/` and `scripts/__pycache__/` remain gitignored and untracked.)

## 3. Commit Order & `Synced-From` Trailer

Commit `starter-harness` **first** so the sibling repos reference the exact 40-char hub commit SHA:

```sh
# 1. Commit hub repo
git add -A
git commit -m "feat: SOTA harness refresh (<version>)"
HUB_SHA=$(git rev-parse HEAD)

# 2. Commit each sibling repo with exact Synced-From trailer
for tier in minimal balanced full; do
  git -C "../starter-harness-$tier" add -A
  git -C "../starter-harness-$tier" commit \
    -m "feat: SOTA harness refresh ($tier <version>)" \
    -m "Synced-From: ivan-loh/starter-harness@$HUB_SHA"
done

# 3. Prove anti-drift trailer passes sync.sh WITHOUT --force
sh scripts/sync.sh --dry-run
```

*(If local git `user.name`/`user.email` is unset, pass `-c user.name="..." -c user.email="..."` per commit rather than modifying global config.)*

## 4. Push, Open 4 Cross-Linked PRs & Verify Live CI

1. Push the branch in all 4 repos:
   ```sh
   for repo in starter-harness starter-harness-minimal starter-harness-balanced starter-harness-full; do
     git -C "../$repo" push -u origin "$BRANCH"
   done
   ```
2. Create the Hub PR first via `gh pr create --repo ivan-loh/starter-harness --base main --head "$BRANCH" ...`, capturing `HUB_PR`.
3. Create the 3 sibling PRs (`starter-harness-{minimal,balanced,full}`), each referencing `ivan-loh/starter-harness@$HUB_SHA` and `$HUB_PR` plus exact validation evidence.
4. Update `$HUB_PR` via `gh pr edit` to link all 3 sibling PR URLs.
5. Verify live GitHub Actions checks pass on all CI-enabled repos before finishing:
   ```sh
   gh pr checks <HUB_PR_NUM> --repo ivan-loh/starter-harness
   gh pr checks <BAL_PR_NUM> --repo ivan-loh/starter-harness-balanced
   gh pr checks <FULL_PR_NUM> --repo ivan-loh/starter-harness-full
   ```
