# Retrofitting an Existing Repository

Use this guide when adding `starter-harness` to a codebase that already exists (instead of clicking `/generate` for a new repo).

## 1. Non-Destructive Copy on a Branch

Never overwrite your existing `README.md`, `LICENSE`, `.gitignore`, `SECURITY.md`, or `.github/CODEOWNERS`. Replace `-balanced` with `-minimal` or `-full` below if targeting another tier:

```sh
git checkout -b chore/add-starter-harness
TMP_DIR=$(mktemp -d)
git clone --depth 1 https://github.com/ivan-loh/starter-harness-balanced.git "$TMP_DIR"

# Copy only files that do not already exist (skip .git, LICENSE, README.md, .gitignore)
rsync -av --ignore-existing \
  --exclude='.git' \
  --exclude='LICENSE' \
  --exclude='README.md' \
  --exclude='.gitignore' \
  "$TMP_DIR/" ./

rm -rf "$TMP_DIR"
```

*(Windows / no `rsync`? Download the tier repo as a ZIP and copy `AGENTS.md`, `CLAUDE.md`, `BOOTSTRAP.md`, `docs/`, and optionally `.gitattributes`, `scripts/check-harness.sh`, and `.github/` without overwriting existing root files.)*

## 2. Merge Essential Root Hygiene

1. **Check `.gitignore` and tracked secrets:** Ensure `.gitignore` ignores `.env`, `.env.*` (`!.env.example`), `*.pem`, `*.key`, `AGENTS.override.md`, `AGENTS.local.md`, `CLAUDE.local.md`, `GEMINI.local.md`, `.claude/worktrees/`, and `**/.claude/settings.local.json`. Run:
   ```sh
   git -c core.quotepath=false ls-files \
     | grep -E '(^|/)\.env(\.[^/]+)?$|(^|/)id_(rsa|ed25519|ecdsa|dsa)$' \
     | grep -Ev '(^|/)\.env\.(example|sample|template)$'
   ```
   If any real secret is tracked, untrack (`git rm --cached`) and rotate it immediately.
2. **Link the harness from your existing `README.md`:** Add a short Documentation section pointing to `docs/INDEX.md` (or `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/DEVELOPMENT.md`, `docs/TESTING.md` on `minimal`) and `AGENTS.md`.
3. **Merge existing agent rules:** If you already have `CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `GEMINI.md`, or `.github/copilot-instructions.md`, move universal repo rules into `AGENTS.md`, keep `CLAUDE.md` as `@AGENTS.md` + Claude-only overrides, and delete duplicate vendor files.

## 3. Code-First Brownfield Agent Prompt

Paste this into your coding agent after copying the files:

> We just retrofitted `starter-harness` into this existing repository. Inspect live manifests, CI workflows, code directories, tests, and env references first — do **not** overwrite existing `LICENSE` or invent unverified claims:
> 1. Replace placeholder tokens in any newly copied files (`docs/DEVELOPMENT.md`, `docs/TESTING.md`, `CONTRIBUTING.md`, `SECURITY.md`, deleting `SECURITY.md`'s top stub comment if copied) using confirmed repo facts; index any pre-existing `docs/*.md` files in `docs/INDEX.md` (if present) and update `docs/INDEX.md`'s `LICENSE` row to match our existing license.
> 2. Extract real install, run, test, lint/format, and build/verify commands into `AGENTS.md` (`## Commands`) and run one safe, non-blocking check to confirm they actually work.
> 3. Populate `docs/DEVELOPMENT.md` (observed runtime versions, `.env.example` vars, extended commands, real gotchas), `docs/TESTING.md` (honest current coverage and gaps), `docs/ARCHITECTURE.md` (actual codebase map, boundaries, and invariants), and `docs/RISKS.md` (if present — real shortcuts/hardening debt spotted in code).
> 4. Ask me for product problem, MVP scope, and non-goals before filling `docs/PRD.md`.
> 5. Delete `Template stub:` only on docs you actually verified against live code; only delete permanently inapplicable optional docs (and their `docs/INDEX.md` entries) after my confirmation.
> 6. Run `sh scripts/check-harness.sh` (if present — expect exit 0 with only the `BOOTSTRAP.md still present` warning), fix any errors, then ask before running `git rm BOOTSTRAP.md` and cleaning up bootstrap references in `AGENTS.md` and `docs/INDEX.md`.
