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
PupPad project (fceczzatpuvucfsjxrgw). Tables: woj_books (27 NT books seeded), woj_passages (main collection), woj_project_docs (this spec).

## Book Order
Matthew > Mark > Luke > John > Acts > Romans through Revelation. Gospels contain vast majority. Acts has a few. Epistles have occasional quotations. Revelation chapters 1-3 especially.

## Status
As of Apr 4 2026: 280 passages loaded. Matthew COMPLETE (ch3-28, 164 passages; ch3-24 audited, ch25-28 draft). Mark COMPLETE (ch1-16, 73 passages, all draft). Luke TWO-PASS COMPLETE (43 passages across 19 chapters, all draft). Major Luke content: temptations 4:4-12, Nazareth manifesto 4:18-21, call of Peter 5:4-10, Sermon on Plain with beatitudes/woes 6:20-36, Lord's Prayer 11:2-4, repent or perish 13:1-5, barren fig tree 13:6-9, cost of discipleship 14:26-33, lost trilogy 15:3-32, Rich Man/Lazarus 16:19-31, faithful in little 16:10-13, forgiveness 17:3-4, kingdom among you 17:20-21, Persistent Widow 18:1-8, Pharisee/Tax Collector 18:10-14, Zacchaeus 19:5-10, weeping over Jerusalem 19:41-44, Last Supper 22:15-20, sifting Peter 22:31-32, buy a sword 22:36-38, Gethsemane 22:42, all four cross words 23:28-46, Emmaus 24:25-27, commission 24:44-49. Luke verify flags: 4:8 (TR includes "get behind me Satan"), 11:2-4 (TR harmonizes toward Matthew), 22:19b-20 (shorter text debate), 22:42-44 (angel/bloody sweat absent some MSS), 23:34 (Father forgive absent some MSS). As of Apr 5 2026 (early AM): 321 passages total across 6 books. Matthew COMPLETE (164, ch3-24 audited, ch25-28 draft). Mark COMPLETE (73, all draft). Luke TWO-PASS (43, all draft). John TWO-PASS (34, all draft — all 7 "I am" predicates, all Paraclete passages, High Priestly Prayer, Pericope Adulterae, full Farewell Discourse coverage). Acts (2 — ascension commission 1:4-8, Damascus road 9:4-6). Revelation (5 — self-identification 1:17-19, Ephesus 2:1-7, Laodicea 3:15-22, Alpha/Omega 22:12-13, final promise 22:20). 82 verify flags (mostly pre-existing from Matt audit; new flags: John 8:7-11 Pericope Adulterae, Acts 9:5 goads clause, Luke textual variants). REMAINING: Rev 2-3 letters 2-6 (Smyrna through Philadelphia), additional Acts sayings (18:9-10, 22:10, 26:15-18), any missed Luke/John Synoptic parallels with unique forms. AUDIT NEEDED: all draft passages need TR Greek verification against Stephanus/Beza editions.
