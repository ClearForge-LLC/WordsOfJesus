# WordsOfJesus — north star

**Status:** draft for ratification, 2026-12-11. Compact steering northstar for an already-audited primary-source corpus.
**Author:** Gemini (Neon) · **Gate:** the owner (Scotty) · **Supersedes:** none (`docs/project-spec.md` remains preserved as the original compilation specification).
**Read first:** this document, then `docs/architecture.md`, then `docs/roadmap.md`.

---

## 1. The one sentence

**WordsOfJesus is an immutable, independently audited, three-layer dataset of every recorded statement of Jesus Christ in the New Testament — Textus Receptus Greek, 1769 KJV, and plain modern English — paired with a non-destructive metadata layer so any reader or downstream application can hear His voice directly and verify every word against the source.**

## 2. The problem, stated precisely

Most people encounter the words of Jesus as isolated fragments lifted out of sermons or social media, stripped of who was in the room and which movement of His ministry they belong to. Read in sequence across all 329 passages, a different picture emerges: a single dominant subject (the Kingdom of God), three distinct registers for three audiences, and a four-phase emotional arc hinging on Gethsemane (`docs/one-thing.md`).

For downstream reading, audio, and cross-reference tools (`GalacticChristianity/site/`) to stay trustworthy, the audited primary text must never be silently edited to serve UI convenience, and textual variants must remain transparently visible.

## 3. End state

A permanent, machine-readable, fail-closed primary-source repository where `data/passages.jsonl` remains frozen and independently verifiable, while `data/enrichments.jsonl` (curated via `data/curated_overrides.json` and validated by `tools/enrich.py`) supplies clean uninterrupted `spoken_text`, emotional arc phases, audiences, key Greek terms, Old Testament echoes, and ClearView v4.0 cross-links.

## 4. Invariants — true regardless of what any work order asks

Numbered, because work orders and `architecture.md` cite them by number; no number is ever reused.

1. **`data/passages.jsonl` is immutable once audited.** *This invariant is the project.* Downstream UI, audio, or editorial refinements never mutate the audited Greek, KJV, or modern English records in `passages.jsonl`; they live strictly in the separate enrichment layer.
   *Falsifier.* Any commit modifying `tr_greek`, `kjv_text`, or `modern_english` in `data/passages.jsonl` without an explicit, documented re-audit recorded in `docs/audits/`.
2. **Every enrichment record binds 1:1 to `data/passages.jsonl` by both UUID and exact `reference`.**
   *Falsifier.* `python3 tools/enrich.py validate` passing when a `passage_id` is missing, duplicated, unknown, or paired with a mismatched `reference`.
3. **Zero harmonization across Gospels, and transparent textual-variant reporting.** Synoptic differences are preserved as recorded; significant differences between the Textus Receptus and modern critical texts (NA28/UBS) are flagged openly in `greek_notes`.
   *Falsifier.* A Gospel passage harmonized to match another Gospel, or a major TR vs. critical-text variant silently omitted from `greek_notes`.
4. **No retracted ClearView v3.3 claims in active notes.** Active analytical notes in `docs/notes/` must stay aligned with `ClearView_v4_0.md`; superseded v3.3 notes stay quarantined in `docs/history/`.
   *Falsifier.* Active files under `docs/notes/` citing retracted v3.3 frequency/compiler theses or retired Roman-numeral thesis numbers.
5. **100% clean `spoken_text` coverage across all 329 passages for continuous reading and audio.** Every passage in `data/enrichments.jsonl` carries non-empty `spoken_text` stripped of third-person narrator speech tags.
   *Falsifier.* Any row in `data/enrichments.jsonl` having `spoken_text: null` or empty, or a `verified` row missing `arc_phase` or `audiences`.
6. **Validation is zero-dependency and fail-closed.** `tools/enrich.py` runs on Python 3 standard library alone and exits non-zero on any unknown reference, schema violation, duplicate UUID, or parity drift.
   *Falsifier.* `tools/enrich.py` importing a third-party package, or exiting `0` on a malformed or drifted `data/enrichments.jsonl` or `data/curated_overrides.json`.

## 5. Non-goals — deliberately not built

- **A theological commentary or denominational study Bible.** Notes explain Greek nuance, textual variants, and Old Testament echoes; doctrinal frameworks live in `GalacticChristianity`.
- **A web frontend inside this repository.** This repo owns the data and its fail-closed validator; the interactive site and print exporters live in `GalacticChristianity/site/` and consume this repo read-only.
- **A KJV-only polemic.** TR + KJV 1769 is a licensing and 1-to-1 verification anchor, not an ideological claim against textual criticism.

## 6. What would make this a failure

- UI convenience edits silently corrupt the audited primary text in `data/passages.jsonl`.
- Stale v3.3 notes or unexplained TR-only rules cause thoughtful readers to dismiss the corpus before checking the text.
- `data/enrichments.jsonl` drifts out of sync with `data/passages.jsonl` or drops passages from continuous reading.

## 7. Amendments

| Date | Section | Change | Rationale |
|---|---|---|---|
| 2026-12-11 | — | Initial northstar authored | Captured the corpus's five hard invariants after completing the P0/P1 audit cleanups and 329/329 `spoken_text` curation. |

## 8. Provenance

Authored on 2026-12-11 by Gemini (Neon) on Precision (`review/WordsOfJesus`). Rests on `docs/project-spec.md` (Apr 2026), `docs/one-thing.md` (Sept 2026), `docs/audits/*`, `docs/Gemini/review.md`, and `tools/enrich.py`. Awaiting owner ratification.
