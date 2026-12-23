# Words of Jesus

**329 curated New Testament passages containing the words of Jesus Christ, in three layers: Textus Receptus Greek, the King James Version (1769), and a modern English rendering. Selected parallel accounts are consolidated, and some dialogue is condensed; check the full passages in their biblical context.**

**Status (2026-12-11):** dataset complete and audited (329 passages); non-destructive enrichment schema, complete `spoken_text` coverage (not a guarantee of narrator-free text), and steering documents (`docs/northstar.md`, `docs/architecture.md`, `docs/roadmap.md`) complete in clone and validated by `tools/enrich.py`.

## Steering documents (read first)

| Path | What it owns |
|---|---|
| [`docs/northstar.md`](docs/northstar.md) | Why this corpus exists and the six numbered invariants that govern it. |
| [`docs/architecture.md`](docs/architecture.md) | Measured ground truth, immutable-primary + enrichment pipeline, and open questions. |
| [`docs/roadmap.md`](docs/roadmap.md) | Dependency-ordered phases (P0–P2), exit gates, and reconciliation. |

## What is here

| Path | What it is |
|---|---|
| [`docs/one-thing.md`](docs/one-thing.md) | **Start here.** A readable account of the single thread that runs through everything Jesus said. |
| [`text/`](text/) | The words themselves, one file per book, in canonical order — Greek, KJV, modern English, with context and notes. |
| [`data/passages.jsonl`](data/passages.jsonl) · [`data/passages.csv`](data/passages.csv) · [`data/books.json`](data/books.json) | The audited primary dataset in machine-readable form, one record per passage. Immutable. |
| [`data/enrichments.jsonl`](data/enrichments.jsonl) · [`data/enrichments.schema.json`](data/enrichments.schema.json) | Non-destructive reading metadata keyed by `passage_id`: emotional arc phase, audience, curated `spoken_text`, key Greek terms, Old Testament echoes, and ClearView v4.0 cross-links. |
| [`tools/enrich.py`](tools/enrich.py) | Zero-dependency Python CLI (`init`, `validate`, `stats`) that scaffolds and fail-closed validates `data/enrichments.jsonl` against `data/passages.jsonl`. |
| [`docs/notes/`](docs/notes/) | Analytical notes written with the whole corpus in context: the most common misreadings and the underlying message. |
| [`docs/audits/`](docs/audits/) | The three audit records — Greek against the TR, KJV against the 1769 text, modern English against the Greek. |
| [`docs/history/`](docs/history/) | Superseded notes kept for provenance (including the April 2026 ClearView v3.3 convergence note). |
| [`docs/project-spec.md`](docs/project-spec.md) | The specification the dataset was built to. |

## How it was made

The corpus was compiled in March–April 2026 by Scotty with Claude (Anthropic) in one-to-two-passage batches, to the specification in `docs/project-spec.md`: TR Greek (Stephanus 1550 / Beza 1598), KJV 1769 Oxford, and a modern English layer translated from the Greek using the surrounding narrative for register, with Greek nuance the English flattens noted in brackets, and no harmonising across Gospels. Each layer was then independently audited by Grok (xAI) against the source texts; the audit records are in `docs/audits/`.

**Why Textus Receptus + KJV 1769?** This is a transparency and licensing choice, not a KJV-only polemic. Anchoring Layer 1 to the Textus Receptus allows Layer 1 (Greek) and Layer 2 (public-domain 1769 KJV) to align one-to-one without copyright restrictions, while every significant difference between the TR and modern critical editions (NA28/UBS) is flagged openly in `greek_notes` so any reader can weigh the manuscript evidence directly.

**Dialogue framing & elisions:** In multi-turn conversations (especially in Mark, Luke, and John), the primary records in `data/passages.jsonl` sometimes retain short narrator speech tags (*"And Jesus said unto them..."*) or use `...` where intermediate narrative lines were omitted. Rather than mutating the audited primary records, the curated spoken selection for continuous reading and audio lives in `data/enrichments.jsonl` (`spoken_text`).

Coverage: Matthew (164), Mark (73), Luke (43), John (34), Acts (5), Revelation (10). Synoptic parallels with materially different wording are recorded separately; near-identical parallels are recorded once under the fullest form.

## How to use it

Read `text/` like a book, or query `data/passages.jsonl` — each record has `book`, `chapter`, `verse_start`, `verse_end`, `reference`, `context`, `tr_greek`, `kjv_text`, `modern_english`, `greek_notes`.

The modern English layer is a translation, not a paraphrase; where it seems surprising, the Greek and the KJV are beside it so the reader can check. That is the point of three layers.

**Where a line sounds familiar.** Scotty and Claude translated the modern English from the Textus Receptus, one or two passages at a time, and it was then reviewed against the Greek, as described above. The aim is plain modern English that is as accurate and honest as we can make it, as if Jesus were speaking today. It was not copied from any published translation. Some lines still read much like other modern versions. The same Greek often leads to the same English, and Claude's training included English Bibles, so some wording may echo one without either of us intending it. If a line looks wrong or needs another look, please [open an issue](https://github.com/ClearForge-LLC/WordsOfJesus/issues).

## Related

- [`ClearForge-LLC/ClearView`](https://github.com/ClearForge-LLC/ClearView) — the ClearView framework, for which this corpus is the primary evidence.
- Scripture quoted from the KJV is public domain. The Greek text is the Textus Receptus. The modern English layer, context sentences, notes, and analytical documents are © 2026 Scotty / ClearForge LLC and may be quoted freely with attribution.

*The words are His. Everything else here is scaffolding.*
