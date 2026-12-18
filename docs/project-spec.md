# Words of Jesus (WoJ) — Project Specification

## Purpose
Collect every statement attributed to Jesus Christ in the New Testament into a structured database. Every word He is recorded as having spoken — nothing added, nothing omitted, nothing paraphrased by narrators.

## Three-Layer Format

### Layer 1: Textus Receptus Greek
Greek text from the TR tradition (Stephanus 1550 or Beza 1598 preferred, Elzevir 1633 acceptable). Do NOT use NA28/UBS critical text. If uncertain, mark [VERIFY AGAINST TR] via verify_flag=true.

### Layer 2: KJV (1769 Oxford Standard)
Public domain, translated from the TR. Use standard 1769 text. Do not modernize.

### Layer 3: Modern English (Claude)
Translate the Greek into modern spoken English — how these words would land if spoken today. Rules:
- Use surrounding narrative context for word choice (who is Jesus talking to, emotional register)
- Do not compromise meaning for readability
- Where Greek carries nuance English flattens (agape vs phileo, chronos vs kairos, logos vs rhema), note in bracketed annotation
- Where genuinely ambiguous, note both possibilities
- Do NOT harmonize across gospels — differences matter
- Contractions and modern idiom fine, never sacrifice precision for casualness

## Organization
By book (canonical NT order), chapter, verse. Context field = 1 sentence on who/what prompted it. Greek notes field for significant nuance, variants, translation difficulty.

## TR Variant Policy
Flag significant TR vs critical text differences in greek_notes. Note when KJV follows TR reading that critical text omits.

## Quality Standard
5 passages done perfectly > 50 done hastily. Flag uncertainty honestly. This is a research foundation.

## Batch Size
1-2 passages per SQL INSERT to avoid output token limits.

## Database
Originally compiled in a private Postgres database (`woj_books`, `woj_passages`, `woj_project_docs`) and exported cleanly to `data/passages.jsonl`, `data/passages.csv`, and `data/books.json` as the canonical repository files.

## Book Order
Matthew > Mark > Luke > John > Acts > Romans through Revelation. Gospels contain vast majority. Acts has a few. Epistles have occasional quotations. Revelation chapters 1-3 especially.

## Status
**Current (audited):** 329 passages complete and independently audited across all three layers (TR Greek, KJV 1769, Modern English — see `docs/audits/`). Coverage: Matthew (164), Mark (73), Luke (43), John (34), Acts (5), Revelation (10). Enrichment metadata for the public reading experience lives separately in `data/enrichments.jsonl` (validated by `tools/enrich.py`) so `data/passages.jsonl` remains immutable.

*Historical build log (Apr 4–5, 2026):* Initial batch compilation reached 280 passages on Apr 4 and 321 on Apr 5 before completing the remaining Revelation letters and Acts sayings (329 total) and running the full three-layer Grok audit.
