# Gemini Candid Review & Pre-Build Audit — WordsOfJesus

**Date:** 2026-12-11
**Scope:** `review/WordsOfJesus` (329 passages in `data/passages.jsonl`, `text/*.md`, `docs/one-thing.md`, `docs/project-spec.md`, `docs/notes/*`, `README.md`)
**Reviewer:** Gemini (Neon)

---

## 1. Executive Assessment

`WordsOfJesus` is the true bedrock of the `WordsOfJesus` + `ClearView` + `GalacticChristianity` body of work. Where theological frameworks can easily drift into cleverness, isolating every recorded statement of Jesus in three transparent layers (TR Greek, KJV 1769, and plain modern English with bracketed Greek nuance) forces the reader back to the primary source.

`docs/one-thing.md` and `docs/notes/misunderstandings-and-hidden-themes.md` are genuinely strong writing. Stripping the narrative buffer surfaces two structural features that most lifelong churchgoers never notice:
1. **The overwhelming focus on the Kingdom of God** (identity and invitation, with almost none of the later institutional or systematic disputes).
2. **The four-phase emotional arc** (Invitation → Frustration/Urgency → Grief → Tenderness, hinging on Gethsemane), which is invisible when sayings are read one verse at a time.

Before building a public reading experience or interactive web app on top of this dataset, however, there are **five concrete audit issues** in the repository that should be cleaned up so the primary source holds the same rigor as `ClearView_v4_0.md`.

---

## 2. Concrete Pre-Build Audit Findings

### Finding 1 (High): Stale ClearView v3.3 Holdovers in `docs/notes/clearview-convergence.md`
`ClearView_v4_0.md` §21 explicitly retracted v3.3's frequency-as-physical-mechanism thesis, demoted computer-code metaphors to loose bridges, and retired all Roman-numeral theses (*"not to be cited from this version"*). Yet `docs/notes/clearview-convergence.md` (dated 2026-04-04) is still live in `docs/notes/` and directly contradicts v4.0:
- **Line 3:** Explicitly cites `ClearView v3.3`.
- **Line 16:** Calls healings, nature commands, and resurrection *"a frequency event in ClearView's terms."* (Retracted in v4.0 §15, §21.2.)
- **Line 22:** Claims *"physical reality is compiled from the Logos substrate... The parables are reverse-engineered source code."* (Demoted in v4.0 §0.)
- **Line 28:** Cites *"ClearView Thesis VI."* (Retired numbering.)
- **Lines 30–31:** *"Gethsemane as the Hinge of the Frequency Thesis"* — *"the uncorrupted source code voluntarily submits to the deletion protocol. 'It is finished' (tetélestai) is the compilation completing. New creation can now boot."* (Retracted frequency/compiler claim.)
- **Line 38:** Recommends making items *"formal ClearView theses."*

**Action:** Either move `docs/notes/clearview-convergence.md` to `docs/history/clearview-convergence-v3_3.md` with a clear superseded banner, or rewrite it to align with `ClearView_v4_0.md`'s `[E]` / `[I]` / `[S]` discipline. Do not link an active v4.0 reader to v3.3 claims.

---

### Finding 2 (High): Narrator-Text Leaks Across ~1/3 of `data/passages.jsonl` and `text/*.md`
`README.md` promises: *"Nothing added, nothing omitted, nothing paraphrased by narrators."* `docs/one-thing.md` states: *"with the narrative removed."*

A programmatic scan of `data/passages.jsonl` (329 rows) shows significant drift between Matthew (mostly pure direct speech) and Mark/Luke/John/Acts (which frequently include full narrator lead-ins and interlocutor replies):

| Book | Total Passages | `kjv_text` with Narrator Framing | `modern_english` with Narrator Framing |
|---|---:|---:|---:|
| Matthew | 164 | 18 | 19 |
| Mark | 73 | 56 | 48 |
| Luke | 43 | 28 | 23 |
| John | 34 | 14 | 16 |
| Acts | 5 | 3 | 3 |
| Revelation | 10 | 0 | 0 |
| **Total** | **329** | **119 (36.2%)** | **109 (33.1%)** |

Additionally, **42 passages** contain ellipses (`...`) in `modern_english` where intermediate narrative lines inside a dialogue were elided (e.g., `Luke 19:5–10`, `Acts 1:4–8`).

**Why this matters:** For a web reader or audio experience ("The Voice, Uninterrupted"), having Matthew read as pure speech while 77% of Mark starts with *"And Jesus answered and said unto them..."* breaks the reading flow and contradicts the README's headline claim.

**Action:**
- Decide one clean rule before building the UI: either (a) strip third-person narrator clauses out of `modern_english` (and `kjv_text`/`tr_greek`) into the `context` field so the spoken layer is truly uninterrupted speech, OR (b) keep full verse text in `kjv_text`/`tr_greek` for auditability and add a dedicated `spoken_english` field in an enrichment layer with narrator framing stripped cleanly, and update `README.md` to explain how `...` dialogue elisions work.

---

### Finding 3 (Medium): Textus Receptus (TR) Rationale Is Missing at the Front Door
- `README.md` states that Layer 1 is Textus Receptus Greek and Layer 2 is KJV 1769, and `docs/project-spec.md` says *"Do NOT use NA28/UBS critical text."*
- The corpus actually handles textual criticism responsibly: `greek_notes` transparently flags major TR vs. critical-text variants (e.g., `Acts 9:5`, `John 8:7–11`, `Matthew 6:1`).
- **Risk:** Modern readers used to ESV/NIV/NRSV who see "TR only, no NA28" without explanation will assume this is a KJV-only polemic and dismiss the whole project before reading `one-thing.md`.

**Action:** Add a short, candid paragraph in `README.md` explaining the choice plainly: *"We anchored Layer 1 to the Textus Receptus so that it pairs 1-to-1 with the public-domain 1769 KJV (Layer 2) without copyright friction, while flagging every significant difference between the TR and modern critical texts (NA28/UBS) transparently in `greek_notes`."*

---

### Finding 4 (Medium): Stale `docs/project-spec.md` & Exposed Internal Database ID
- `docs/project-spec.md` still reads *"As of Apr 5 2026: 321 passages total... REMAINING: Rev 2-3 letters 2-6, additional Acts sayings... AUDIT NEEDED"*, even though the dataset is at 329 passages and all three audits (`docs/audits/`) are complete.
- **Security hygiene:** `docs/project-spec.md` line 39 exposes an internal PupPad/Supabase project reference ID (`fceczzatpuvucfsjxrgw`). Scrub that line before any public release.
- **`data/books.json`:** All 27 NT books are present, but none carries a populated `passage_count` field (if downstream UI code expects counts from `books.json`, populate them mechanically from `passages.jsonl`).

---

### Finding 5 (Low-Medium): Missing NT Quotations Outside the Gospels/Revelation
`docs/project-spec.md` says *"Acts has a few. Epistles have occasional quotations."* Yet `passages.jsonl` has **0 Epistle rows** and misses at least three famous NT quotations of Jesus:
- **Acts 20:35** — *"It is more blessed to give than to receive."* (The only recorded saying of Jesus in the NT not found in the four Gospels.)
- **1 Corinthians 11:24–25** — Paul's earliest written quotation of the Last Supper words.
- **2 Corinthians 12:9** — *"My grace is sufficient for you, for my power is made perfect in weakness."* (Direct speech of the risen Lord to Paul, parallel to Acts 18:9–10.)

**Action:** Either add those three passages to complete the NT scope, or state explicitly in `README.md` that the corpus covers the four Gospels, Acts direct appearances, and Revelation.

---

## 3. Data Enrichment Plan for the Interactive Web Experience

Keep `data/passages.jsonl` immutable as the audited primary source. Add a separate, non-destructive metadata file `data/enrichments.jsonl` (keyed by `id`) carrying only what the reading experience needs:
- `audience`: `"crowds" | "disciples" | "religious_leaders" | "individuals" | "churches" | "father"`
- `arc_phase`: `"invitation" | "urgency" | "grief" | "tenderness" | "ascended"`
- `misunderstanding_id`: optional link to the 12 items in `misunderstandings-and-hidden-themes.md`
- `clearview_sections`: array of section numbers in `ClearView_v4_0.md` (e.g., `[6, 7]`)
- `spoken_text`: clean uninterrupted modern English for the continuous reader & audio track (free of narrator tags)
- `key_terms`: array of `{ greek, transliteration, gloss }` for interactive inline highlights

---

## 4. Prioritized Cleanup Checklist

| Priority | Item | Effort |
|---|---|---|
| **P0** | Archive or rewrite `docs/notes/clearview-convergence.md` to remove retracted v3.3 frequency/source-code claims | 20 min |
| **P0** | Scrub internal DB project ID (`fceczzatpuvucfsjxrgw`) from `docs/project-spec.md` and update its stale status block | 5 min |
| **P1** | Resolve the 119/109 narrator-framing inconsistency (either clean `spoken_text` enrichment or direct cleanup + README clarification of `...`) | 1–2 hrs |
| **P1** | Add transparent 1-paragraph TR/KJV rationale to `README.md` | 10 min |
| **P2** | Decide on Acts 20:35, 1 Cor 11:24–25, 2 Cor 12:9 (add or scope explicitly) | 15 min |
| **P2** | Create `data/enrichments.jsonl` (audience, arc phase, key terms, ClearView cross-links) to power the web app | 1–2 hrs |
