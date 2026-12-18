# WordsOfJesus — architecture

**Status:** current, 2026-12-11. Compact architecture for the audited 329-passage dataset and its non-destructive enrichment pipeline.
**Author:** Gemini (Neon) · **Gate:** the owner (Scotty) · **Supersedes:** none (`docs/project-spec.md` is preserved as historical input).
**Read first:** `docs/northstar.md` (defines invariants 1–6). Sequencing lives in `docs/roadmap.md`.

---

## 1. How to use this document

This document records measured ground truth, data layout, validator rulings, and open questions for `WordsOfJesus`. Invariants are defined in `docs/northstar.md` §4 and cited by number only.

## 2. Ground truth — measured, not assumed

Measured on Precision (`review/WordsOfJesus`) on 2026-12-11 with Python 3.12.3:

| Fact | Measured result |
|---|---|
| Audited primary passages (`data/passages.jsonl`) | `329` rows: Matthew (164), Mark (73), Luke (43), John (34), Acts (5), Revelation (10) |
| Enrichment parity (`python tools/enrich.py validate`) | `OK: 329/329 enrichment records valid and bound 1:1 to data/passages.jsonl.` |
| Curation status (`python tools/enrich.py stats`) | `122` verified, `207` draft, `0` scaffold |
| Clean `spoken_text` coverage | `329/329` (100%; `116` narrator-framed rows stripped cleanly; `0` remaining manual gaps) |
| Linked enrichments | `12/12` misunderstandings, `105` OT echoes, `91` ClearView v4.0 passage links |
| Remaining `[VERIFY]` flags in `passages.jsonl` | `0` |
| Stale v3.3 convergence note | Archived to `docs/history/clearview-convergence-v3_3.md` |
| Internal DB project ID in `docs/project-spec.md` | Scrubbed |

## 3. Shape — immutable primary data + non-destructive enrichments

```
  data/passages.jsonl (329 rows, immutable, audited)
  data/curated_overrides.json (human-audited spoken_text, audiences, OT echoes, ClearView links)
                      │
                      ▼
       tools/enrich.py  (Python 3 stdlib, fail-closed: init | validate | stats)
                      │
                      ▼
  data/enrichments.jsonl  (329 rows, validated against data/enrichments.schema.json)
                      │
                      ▼  (read-only cross-repo contract)
  GalacticChristianity/site/build.py  (web app, chapbook, recording kit)
```

## 4. Architectural rulings in force

| ID | Ruling | Rationale | Invariants |
|---|---|---|---|
| R1 | Separate `data/enrichments.jsonl` + `data/curated_overrides.json` instead of editing `data/passages.jsonl` | Preserves the three-layer Grok-audited primary text untouched while supporting continuous reading, audio, and UI filters. | 1, 2, 5 |
| R2 | Zero-dependency Python 3 stdlib CLI (`tools/enrich.py`) | Reproducible anywhere with zero `pip`/venv friction; fails closed on unknown references, duplicate UUIDs, or incomplete `verified` rows. | 2, 5 |
| R3 | Explicit TR + KJV 1769 rationale in `README.md` | Prevents readers from misreading a transparent licensing/pairing choice as a KJV-only polemic. | 3 |
| R4 | Quarantine superseded v3.3 notes under `docs/history/` | Preserves provenance without contaminating active ClearView v4.0 readers. | 4 |

## 5. Open questions

| # | Question | Decider | Blocks |
|---|---|---|---|
| 1 | Whether to add the three missing NT quotations outside the Gospels/Revelation (**Acts 20:35**, **1 Cor 11:24–25**, **2 Cor 12:9**) or explicitly lock the corpus scope to Gospels + Acts direct appearances + Revelation | Owner (Scotty) | Phase P2 corpus freeze |
| 2 | Whether to populate `passage_count` mechanically in `data/books.json` | Architect / Owner | Optional downstream tooling |

## 6. Amendments

| Date | Section | Change | Rationale |
|---|---|---|---|
| 2026-12-11 | — | Initial architecture authored | Recorded measured ground truth and the non-destructive enrichment architecture after reaching 329/329 clean `spoken_text`. |
| 2026-12-11 | §2 | Updated ground truth counts to `122` verified, `207` draft, `84` OT echoes, and `91` ClearView v4.0 links after P2 OT echo expansion. | Kept measured ground truth synchronized with `python tools/enrich.py stats`. |

## 7. Provenance

Authored on 2026-12-11 by Gemini (Neon) on Precision from measured outputs of `tools/enrich.py` and `docs/Gemini/review.md`.

## 8. Security posture

This repository contains public-domain scripture, open analytical notes, and zero-dependency Python stdlib validation tooling (`tools/enrich.py`). It holds no credentials, API keys, or internal database identifiers (the legacy PupPad project ID in `docs/project-spec.md` was scrubbed in P1). Downstream consumers (`GalacticChristianity/site/build.py`) read `data/` strictly read-only.

