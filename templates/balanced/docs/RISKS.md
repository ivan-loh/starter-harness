# Risks, Hardening & Technical Debt

> Owns: Active delivery/security risks, coarse subsystem hardening maturity, deliberate shortcuts/tech debt, assumptions, and external vendor risk exposure. Update when: risks emerge/close, subsystems harden, or shortcuts are taken/paid down.
> Template stub: replace with real project facts and delete this line.

## Risk Register

External or operational threats and unknowns that could impact delivery or reliability. Remove or archive closed items.  
`Severity:` `Critical` | `High` | `Medium` | `Low` · `Status:` `Open` | `Mitigating` | `Accepted`

| Risk | Severity | Status | Owner | Mitigation / Next Action |
| --- | --- | --- | --- | --- |
| Example risk | `High` | `Open` | `@owner` | Concrete mitigation step |

## Area Hardening Status

Coarse subsystem heat map (3–8 rows max, not tickets). Maturity: `Prototype` | `Beta` | `Hardened` *(tests + authz + alerts/drilled recovery where applicable)*.

| Area / Subsystem | Maturity | Main Gaps to Next Stage | Owner |
| --- | --- | --- | --- |
| Example area | `Prototype` | Missing integration tests and authz checks | `@owner` |

## Technical Debt & Shortcuts

Deliberate compromises affecting safety, correctness, or scale, paired with the concrete trigger that forces paydown. Routine cleanup belongs in issues/PRs, not here.

| Shortcut / Debt | Location | Paydown Trigger | Owner |
| --- | --- | --- | --- |
| Example shortcut | `src/...` | Before public launch / >1k users | `@owner` |

## Assumptions & External Dependencies

- **Assumptions:** `TODO` — record critical unvalidated assumptions and how to verify them.
- **Vendor / external dependency exposure:** `TODO` — list critical external APIs/vendors and SLA/rate-limit/SPOF exposure (technical fallback posture lives in [docs/ARCHITECTURE.md](ARCHITECTURE.md)).
