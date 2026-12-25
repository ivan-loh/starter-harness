# AGENTS

## Commands

- Build all tiers: `python3 scripts/build.py`
- Validate SSOT & sensor tests: `python3 scripts/validate.py --require-tools`
- Validate + sibling parity: `python3 scripts/validate.py --require-tools --check-siblings ..`
- Sync siblings (preview / apply): `sh scripts/sync.sh --dry-run` / `sh scripts/sync.sh`

## Working Rules

- `templates/{minimal,balanced,full}/` is the single source of truth (`minimal ⊂ balanced ⊂ full`, additive layers only, zero identical duplicate overrides).
- Never hand-edit `dist/` or sibling repos (`starter-harness-{minimal,balanced,full}`) directly — edit `templates/`, run `python3 scripts/validate.py --require-tools`, sync via `scripts/sync.sh`, and commit siblings with the `Synced-From: ivan-loh/starter-harness@<40-char-sha>` trailer.
- Keep `minimal` pure docs + `.gitignore` (no `.github/`, `scripts/`, or `docs/INDEX.md`); keep every tier's `AGENTS.md <= 100` lines and `CLAUDE.md` as a 3-line `@AGENTS.md` shim.
- Preserve the exact placeholder token contract (`5` tokens in `minimal`; `6` in `balanced`/`full`), `MIT-0` template `LICENSE`, and executable bit (`+x`) on `templates/balanced/scripts/check-harness.sh`.
- Keep hub `README.md` file counts and token list synced with built tiers (enforced by `scripts/validate.py`).
- Never bypass hooks (`--no-verify`), weaken validation checks, or push directly to `main`.

## Key Files

- `templates/{minimal,balanced,full}/` — additive template layers
- `scripts/{build.py,validate.py,sync.sh}` — build, validation, and sibling sync pipeline
- `.agents/skills/sota-harness-refresh/SKILL.md` — repeatable multi-subagent SOTA refresh & 4-PR maintenance skill
- `README.md`, `RETROFIT.md`, `UPGRADING.md`, `REFERENCES.md` — hub user docs and empirical citations
