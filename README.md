# Words of Jesus

**Every recorded statement of Jesus Christ in the New Testament — 329 passages — in three layers: Textus Receptus Greek, the King James Version (1769), and a modern English rendering. Nothing added, nothing omitted, nothing paraphrased by narrators.**

**Status (2026-09-02):** dataset complete and audited; repository seeded from the original database. The public reading experience is not built yet.

## What is here

| Path | What it is |
|---|---|
| [`docs/one-thing.md`](docs/one-thing.md) | **Start here.** A readable account of the single thread that runs through everything Jesus said. |
| [`text/`](text/) | The words themselves, one file per book, in canonical order — Greek, KJV, modern English, with context and notes. |
| [`data/passages.jsonl`](data/passages.jsonl) · [`data/passages.csv`](data/passages.csv) · [`data/books.json`](data/books.json) | The dataset in machine-readable form, one record per passage. |
| [`docs/notes/`](docs/notes/) | Analytical notes written with the whole corpus in context: the most common misreadings, the underlying message, and the corpus's relation to the ClearView framework. |
| [`docs/audits/`](docs/audits/) | The three audit records — Greek against the TR, KJV against the 1769 text, modern English against the Greek. |
| [`docs/project-spec.md`](docs/project-spec.md) | The specification the dataset was built to. |

## How it was made

The corpus was compiled in March–April 2026 by Scotty with Claude (Anthropic) in one-to-two-passage batches, to the specification in `docs/project-spec.md`: TR Greek (Stephanus 1550 / Beza 1598), KJV 1769 Oxford, and a modern English layer translated from the Greek using the surrounding narrative for register, with Greek nuance the English flattens noted in brackets, and no harmonising across Gospels. Each layer was then independently audited by Grok (xAI) against the source texts; the audit records are in `docs/audits/`. Textual variants where the TR differs from the critical text are flagged in the notes field of the affected passages.

Coverage: Matthew (164), Mark (73), Luke (43), John (34), Acts (5), Revelation (10). Synoptic parallels with materially different wording are recorded separately; near-identical parallels are recorded once under the fullest form.

## How to use it

Read `text/` like a book, or query `data/passages.jsonl` — each record has `book`, `chapter`, `verse_start`, `verse_end`, `reference`, `context`, `tr_greek`, `kjv_text`, `modern_english`, `greek_notes`.

The modern English layer is a translation, not a paraphrase; where it seems surprising, the Greek and the KJV are beside it so the reader can check. That is the point of three layers.

## Related

- `ClearForge-LLC/GalacticChristianity` — the ClearView framework, for which this corpus is the primary evidence.
- Scripture quoted from the KJV is public domain. The Greek text is the Textus Receptus. The modern English layer, context sentences, notes, and analytical documents are © 2026 Scotty / ClearForge LLC and may be quoted freely with attribution.

*The words are His. Everything else here is scaffolding.*
