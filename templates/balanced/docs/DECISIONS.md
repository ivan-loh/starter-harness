# Decisions

> Owns: ADR threshold, status lifecycle, human approval rule, and chronological ADR index. Update when: a new ADR is proposed, accepted, superseded, or deprecated.
> Template stub: replace with real project facts and delete this line.

## When to Write an ADR

- Write an ADR for hard-to-reverse or high blast-radius choices: stack selection, architecture boundaries, data model shifts, auth/trust boundaries, vendor lock-in, or workflow changes.
- Skip ADRs for easily reversible local refactors or tactical implementation details.

## Status Model

- `Proposed` — drafted and open for review (coding agents may draft `Proposed` ADRs).
- `Accepted` / `Rejected` / `Superseded` / `Deprecated` — **only a human owner** approves final status transitions (link both directions when superseding).

## Index

- Add entries as `- [0001-short-title](adr/0001-short-title.md) — Status (<YYYY-MM-DD>)`.

## Rules

- Start from [docs/adr/0000-template.md](adr/0000-template.md) and save as `docs/adr/<NNNN>-<short-title>.md`.
- Keep each ADR short and focused on one decision; supersede instead of rewriting history.
- Link accepted ADRs from [docs/ARCHITECTURE.md](ARCHITECTURE.md) or the affected owning doc.
