# WordsOfJesus — roadmap

**Status:** current, 2026-12-11. Compact dependency-ordered phases for enrichment completion and corpus freeze.
**Author:** Gemini (Neon) · **Gate:** the owner (Scotty) · **Supersedes:** none.
**Read first:** `docs/northstar.md` (invariants 1–6), then `docs/architecture.md`.

---

## 1. How this document works

Phases are dependency-ordered with checkable exit gates. Work orders follow `repo-genesis` §6 with project prefix **`WOJ`**: `WOJ-WO-PSNN[a]`. No phase number or work-order ID is ever reused.

## 2. Phases and exit gates

### P0 — Primary Corpus & Three-Layer Audit (Complete)

**Goal:** Compile and independently audit all 329 passages across TR Greek, KJV 1769, and modern English.
**Depends on:** nothing.

**Exit gate**
- 329 passages exported to `data/passages.jsonl`, `data/passages.csv`, and `text/*.md`.
- Three independent audit records committed under `docs/audits/` with 0 remaining `[VERIFY]` flags.

### P1 — Audit Hygiene & Non-Destructive Enrichment Pipeline (Complete in clone)

**Goal:** Remove v3.3 holdovers, scrub internal DB IDs, document TR rationale, and achieve 100% clean `spoken_text` coverage via `data/enrichments.jsonl`.
**Depends on:** P0.

**Exit gate**
- `docs/notes/clearview-convergence.md` archived under `docs/history/` (invariant 4).
- `python3 tools/enrich.py validate` exits `0` with 329/329 1:1 parity and `0` missing `spoken_text` (invariants 2, 5).
- Downstream `GalacticChristianity/site/tests/test_build.py` passes all cross-repo parity and chapbook checks.

### P2 — Remaining Verification, OT Echo Expansion & Scope Decision (Next)

**Goal:** Promote remaining `draft` rows (`207`) to `verified` as needed, expand Old Testament echoes (`ot_echo`) across Luke and John, resolve open question #1 (Acts 20:35, 1 Cor 11:24–25, 2 Cor 12:9), and merge PR into upstream `main`.
**Depends on:** P1.

**Exit gate**
- Owner ruling recorded on open question #1 (`docs/architecture.md` §5).
- `python3 tools/enrich.py validate` exits `0` and downstream `GalacticChristianity/site/tests/test_build.py` passes cleanly.
- Steering docs ratified by the owner and PR merged into `main`.

## 3. Reconciliation — plan versus built

| Phase | Built (in clone on Precision) | Still owed for exit gate |
|---|---|---|
| **P0** | 329 passages compiled and three-layer audited | Complete |
| **P1** | v3.3 note archived; DB ID scrubbed; TR rationale added; `tools/enrich.py` + `curated_overrides.json` + `enrichments.jsonl` at 329/329 clean `spoken_text` | PR merge into upstream `main` |
| **P2** | Steering docs (`northstar.md`, `architecture.md`, `roadmap.md`) drafted and synced; OT echoes expanded to `105` (`122` verified, `207` draft, `91` ClearView v4.0 links) | Owner ruling on Acts 20:35 / 1–2 Cor; owner ratification; PR merge |

## 4. Amendments

| Date | Section | Change | Rationale |
|---|---|---|---|
| 2026-12-11 | — | Initial roadmap authored | Documented completed P0/P1 state and remaining P2 scope for context-less future sessions. |
| 2026-12-11 | §3 | Updated P2 reconciliation with expanded OT echoes (`84`), verified count (`122`), and ClearView links (`91`). | Kept roadmap reconciliation synchronized with `python tools/enrich.py stats`. |

## 5. Provenance

Authored on 2026-12-11 by Gemini (Neon) on Precision. Aligned with `docs/northstar.md` and `docs/architecture.md`.

## 6. Critical path at a glance

```
P0 Primary Corpus & Audit (done) ──► P1 Hygiene & 329/329 Enrichments (done in clone) ──► P2 Scope Ruling, OT Echoes & PR Merge (next)
```

- **Where risk concentrates:** Silent drift between `data/passages.jsonl` and `data/enrichments.jsonl` during manual curation (mitigated by fail-closed `tools/enrich.py validate`).
- **What runs in parallel:** Expanding OT echoes and promoting `draft` rows to `verified` runs in parallel with `GalacticChristianity/site/` UI polish.
- **Human-track, not code:** Owner ruling on open question #1 (Acts 20:35, 1 Cor 11:24–25, 2 Cor 12:9) and PR review/merge into upstream `main`.

