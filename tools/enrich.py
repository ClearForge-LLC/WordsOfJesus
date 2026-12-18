#!/usr/bin/env python3
"""Scaffold, curate, validate, and inspect data/enrichments.jsonl against data/passages.jsonl.

Zero external dependencies (Python 3 stdlib only). Fail-closed validation ensures
enrichments never drift from the immutable, audited primary dataset.

Usage:
    python3 tools/enrich.py init [--force]  # Create/update data/enrichments.jsonl (preserves verified rows)
    python3 tools/enrich.py validate        # Fail-closed check against passages.jsonl and schema rules
    python3 tools/enrich.py stats           # Print curation progress and queue counts
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PASSAGES_PATH = ROOT / "data" / "passages.jsonl"
ENRICHMENTS_PATH = ROOT / "data" / "enrichments.jsonl"
OVERRIDES_PATH = ROOT / "data" / "curated_overrides.json"

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
NARRATOR_RE = re.compile(
    r"(^saying,\s*\"|\b(And Jesus|Jesus said|he said unto|He said|he saith|they say unto|"
    r"Pilate asked|she answered|he answered|The Lord said|He fell to|As He passed|"
    r"When Jesus saw|When Jesus heard|When Jesus reached|And when he|Jesus answered|"
    r"Jesus rebuked|Jesus, moved|Then Jesus|And He called|He called)\b)",
    re.I,
)
SIMPLE_LEAD_RE = re.compile(
    r'^(?:saying,\s*|(?:And |Then |But )?(?:Jesus|He|The Lord)[^"]{0,90}?(?:said|answered|replied|called|cried|asked|spoke|rebuked)[^"]{0,40}?,\s*)"([^"]+)"\.?$'
)

VALID_ARC_PHASES = {"invitation", "urgency", "grief", "tenderness", "ascended", None}
VALID_AUDIENCES = {
    "crowds",
    "disciples",
    "religious_leaders",
    "individuals",
    "churches",
    "father",
    "demons_or_nature",
}
VALID_STATUSES = {"scaffold", "draft", "verified"}
REQUIRED_KEYS = {
    "passage_id",
    "reference",
    "arc_phase",
    "audiences",
    "spoken_text",
    "has_narrator_framing",
    "has_elision",
    "misunderstanding_id",
    "clearview_sections",
    "key_terms",
    "ot_echo",
    "status",
}

# Hand-curated seeds: 12 core misunderstandings, major Old Testament echoes, and ClearView v4.0 cross-links.
CURATED_SEEDS: dict[str, dict] = {
    "Matthew 4:4": {
        "arc_phase": "invitation",
        "audiences": ["demons_or_nature"],
        "clearview_sections": [1, 2],
        "ot_echo": {
            "reference": "Deuteronomy 8:3",
            "note": "Jesus relives Israel's 40 years in the wilderness in 40 days, answering hunger with Moses's reminder that life rests on God's word.",
        },
        "verified": True,
    },
    "Matthew 4:7": {
        "arc_phase": "invitation",
        "audiences": ["demons_or_nature"],
        "ot_echo": {
            "reference": "Deuteronomy 6:16",
            "note": "Echoes Israel testing God at Massah — refusing to force God's hand for spectacle.",
        },
        "verified": True,
    },
    "Matthew 4:10": {
        "arc_phase": "invitation",
        "audiences": ["demons_or_nature"],
        "ot_echo": {
            "reference": "Deuteronomy 6:13",
            "note": "Grounds exclusive allegiance to God alone before the public ministry begins.",
        },
        "verified": True,
    },
    "Matthew 4:17": {
        "arc_phase": "invitation",
        "audiences": ["crowds"],
        "clearview_sections": [7],
        "verified": True,
    },
    "Matthew 5:3–12": {
        "arc_phase": "invitation",
        "audiences": ["disciples", "crowds"],
        "misunderstanding_id": 12,
        "clearview_sections": [4, 7],
        "key_terms": [
            {"greek": "πτωχοί", "transliteration": "ptōchoi", "gloss": "destitute, beggar-level poor — recognizing complete spiritual bankruptcy before God"}
        ],
        "ot_echo": {
            "reference": "Psalm 37:11; Isaiah 61:1–2",
            "note": "'The meek shall inherit the earth' quotes Psalm 37:11 directly — the promise is earthly inheritance, not escape from earth.",
        },
        "verified": True,
    },
    "Matthew 5:38–42": {
        "arc_phase": "invitation",
        "audiences": ["disciples", "crowds"],
        "misunderstanding_id": 7,
        "clearview_sections": [7],
        "verified": True,
    },
    "Matthew 5:43–48": {
        "arc_phase": "invitation",
        "audiences": ["disciples", "crowds"],
        "misunderstanding_id": 3,
        "clearview_sections": [7],
        "key_terms": [
            {"greek": "τέλειοι", "transliteration": "teleioi", "gloss": "complete, mature, whole — loving without partiality, not sinless perfection"}
        ],
        "verified": True,
    },
    "Matthew 6:25–34": {
        "arc_phase": "invitation",
        "audiences": ["disciples", "crowds"],
        "misunderstanding_id": 8,
        "clearview_sections": [7],
        "key_terms": [
            {"greek": "μεριμνᾶτε", "transliteration": "merimnate", "gloss": "do not be anxious / divided in mind — forbids anxious distrust, not prudent planning"}
        ],
        "verified": True,
    },
    "Matthew 7:1–5": {
        "arc_phase": "invitation",
        "audiences": ["disciples", "crowds"],
        "misunderstanding_id": 1,
        "clearview_sections": [7],
        "key_terms": [
            {"greek": "κρίνετε", "transliteration": "krinete", "gloss": "judge/condemn; here paired with hypocritical blind spots, followed by a command to see clearly and help your brother"}
        ],
        "verified": True,
    },
    "Matthew 9:12–13": {
        "arc_phase": "invitation",
        "audiences": ["religious_leaders"],
        "clearview_sections": [7, 8],
        "ot_echo": {
            "reference": "Hosea 6:6",
            "note": "'I desire mercy, not sacrifice' — Jesus sends religious experts back to Hosea to learn what God actually values.",
        },
        "verified": True,
    },
    "Matthew 10:26–31": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "clearview_sections": [3, 6],
        "key_terms": [
            {"greek": "Γέεννα", "transliteration": "Geenna", "gloss": "Valley of Hinnom outside Jerusalem — imagery of consuming destruction ('destroy both soul and body'), not medieval torture"}
        ],
        "verified": True,
    },
    "Matthew 10:34–39": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "misunderstanding_id": 10,
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Micah 7:6",
            "note": "Quotes Micah's household-division warning verbatim: the 'sword' is relational fracture over allegiance, not literal violence.",
        },
        "verified": True,
    },
    "Matthew 12:39–42": {
        "arc_phase": "urgency",
        "audiences": ["religious_leaders"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Jonah 1:17; 1 Kings 10:1",
            "note": "Claims to be 'greater than Jonah' and 'greater than Solomon' — casting His own death and resurrection as the one public sign.",
        },
        "verified": True,
    },
    "Matthew 13:11–17": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Isaiah 6:9–10",
            "note": "Explains why parables both reveal and conceal: they expose the posture of the hearer's heart.",
        },
        "verified": True,
    },
    "Matthew 15:16–20": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "clearview_sections": [8],
        "verified": True,
    },
    "Matthew 18:18–20": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "misunderstanding_id": 2,
        "clearview_sections": [7],
        "verified": True,
    },
    "Matthew 19:4–6": {
        "arc_phase": "urgency",
        "audiences": ["religious_leaders"],
        "clearview_sections": [10],
        "ot_echo": {
            "reference": "Genesis 1:27; 2:24",
            "note": "Bypasses rabbinic loopholes by appealing directly to creation's original design.",
        },
        "verified": True,
    },
    "Matthew 19:23–26": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "misunderstanding_id": 5,
        "clearview_sections": [7],
        "verified": True,
    },
    "Matthew 19:28–30": {
        "arc_phase": "urgency",
        "audiences": ["disciples"],
        "clearview_sections": [4, 12],
        "key_terms": [
            {"greek": "παλιγγενεσίᾳ", "transliteration": "palingenesia", "gloss": "regeneration / renewal of all things — the rebirth of creation itself, not its disposal"}
        ],
        "verified": True,
    },
    "Matthew 21:13": {
        "arc_phase": "grief",
        "audiences": ["crowds", "religious_leaders"],
        "ot_echo": {
            "reference": "Isaiah 56:7; Jeremiah 7:11",
            "note": "Fuses Isaiah's vision of a house of prayer for all nations with Jeremiah's indictment of a 'den of robbers' — announcing judgment on temple corruption.",
        },
        "verified": True,
    },
    "Matthew 22:18–21": {
        "arc_phase": "grief",
        "audiences": ["religious_leaders"],
        "misunderstanding_id": 9,
        "clearview_sections": [7, 10],
        "verified": True,
    },
    "Matthew 22:29–32": {
        "arc_phase": "grief",
        "audiences": ["religious_leaders"],
        "clearview_sections": [3, 4],
        "ot_echo": {
            "reference": "Exodus 3:6",
            "note": "Grounds bodily resurrection in God's burning-bush covenant name: 'I am the God of Abraham, Isaac, and Jacob' — God of the living, not the dead.",
        },
        "verified": True,
    },
    "Matthew 22:37–40": {
        "arc_phase": "grief",
        "audiences": ["religious_leaders"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Deuteronomy 6:5; Leviticus 19:18",
            "note": "Fuses the Shema (love God wholly) with Leviticus (love neighbor as self) as the load-bearing hinge of the entire Law and Prophets.",
        },
        "verified": True,
    },
    "Matthew 22:42–45": {
        "arc_phase": "grief",
        "audiences": ["religious_leaders"],
        "ot_echo": {
            "reference": "Psalm 110:1",
            "note": "Asks how the Messiah can be both David's son and David's Lord — pointing straight to divine identity.",
        },
        "verified": True,
    },
    "Matthew 24:36–44": {
        "arc_phase": "grief",
        "audiences": ["disciples"],
        "misunderstanding_id": 11,
        "clearview_sections": [7],
        "verified": True,
    },
    "Matthew 25:31–40": {
        "arc_phase": "grief",
        "audiences": ["disciples"],
        "clearview_sections": [6, 7],
        "verified": True,
    },
    "Matthew 26:31–32": {
        "arc_phase": "grief",
        "audiences": ["disciples"],
        "ot_echo": {
            "reference": "Zechariah 13:7",
            "note": "'Strike the shepherd, and the sheep will be scattered' — framing the arrest as prophetic necessity, not defeat.",
        },
        "verified": True,
    },
    "Matthew 26:64": {
        "arc_phase": "grief",
        "audiences": ["religious_leaders"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Daniel 7:13; Psalm 110:1",
            "note": "Combines the heavenly 'Son of Man coming on the clouds' with Psalm 110's right hand of Power — the explicit claim that triggers the blasphemy charge.",
        },
        "verified": True,
    },
    "Matthew 27:46": {
        "arc_phase": "grief",
        "audiences": ["father"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Psalm 22:1",
            "note": "Opening line of a psalm of anguish that moves from dereliction to global vindication ('all the ends of the earth shall remember and turn to the LORD').",
        },
        "verified": True,
    },
    "Mark 14:62": {
        "arc_phase": "grief",
        "audiences": ["religious_leaders"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Daniel 7:13; Psalm 110:1",
            "note": "Unqualified 'I am' paired with Daniel 7's Son of Man on the clouds of heaven.",
        },
    },
    "Luke 4:18–21": {
        "arc_phase": "invitation",
        "audiences": ["crowds"],
        "clearview_sections": [7],
        "ot_echo": {
            "reference": "Isaiah 61:1–2",
            "note": "Jesus reads the Jubilee liberation scroll and stops mid-sentence right before 'the day of vengeance of our God,' announcing the arrival of the Kingdom's grace.",
        },
    },
    "Luke 16:19–31": {
        "arc_phase": "urgency",
        "audiences": ["religious_leaders", "disciples"],
        "clearview_sections": [3, 5, 6],
    },
    "Luke 17:20–21": {
        "arc_phase": "urgency",
        "audiences": ["religious_leaders"],
        "misunderstanding_id": 6,
        "clearview_sections": [7],
        "key_terms": [
            {"greek": "ἐντὸς ὑμῶν", "transliteration": "entos hymōn", "gloss": "in your midst / among you — spoken to Pharisees standing directly in front of the King"}
        ],
    },
    "Luke 22:42": {
        "arc_phase": "grief",
        "audiences": ["father"],
        "clearview_sections": [7],
    },
    "Luke 23:43": {
        "arc_phase": "grief",
        "audiences": ["individuals"],
        "clearview_sections": [3, 5],
    },
    "Luke 23:46": {
        "arc_phase": "grief",
        "audiences": ["father"],
        "ot_echo": {
            "reference": "Psalm 31:5",
            "note": "'Into your hands I commit my spirit' — a devout Jewish evening prayer of trust spoken at the moment of death.",
        },
    },
    "John 3:3–21": {
        "arc_phase": "invitation",
        "audiences": ["individuals", "religious_leaders"],
        "misunderstanding_id": 4,
        "clearview_sections": [7],
        "key_terms": [
            {"greek": "οὕτως", "transliteration": "houtōs", "gloss": "in this way / in this manner — pointing to the act of giving, not merely emotional intensity"}
        ],
        "ot_echo": {
            "reference": "Numbers 21:8–9",
            "note": "Links the bronze serpent lifted up in the wilderness to the Son of Man being lifted up on the cross.",
        },
    },
    "John 8:58": {
        "arc_phase": "urgency",
        "audiences": ["religious_leaders"],
        "clearview_sections": [1, 7],
        "key_terms": [
            {"greek": "ἐγώ εἰμι", "transliteration": "egō eimi", "gloss": "I AM — echoes God's covenant name in Exodus 3:14, which is why the crowd immediately picks up stones"}
        ],
        "ot_echo": {
            "reference": "Exodus 3:14",
            "note": "Claims pre-existence and the divine self-designation 'I AM' — leaving no room for 'merely a moral teacher.'",
        },
    },
    "John 14:1–6": {
        "arc_phase": "grief",
        "audiences": ["disciples"],
        "clearview_sections": [1, 2, 4, 7],
    },
}


def load_jsonl(path: pathlib.Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"ERROR: {path}:{lineno}: invalid JSON: {exc}")
            if not isinstance(obj, dict):
                raise SystemExit(f"ERROR: {path}:{lineno}: expected JSON object")
            rows.append(obj)
    return rows


def infer_arc_phase(passage: dict) -> str:
    """Canonical ministry movement mapping (docs/one-thing.md §6)."""
    book = passage["book"]
    ch = passage["chapter"]
    if book in ("Acts", "Revelation"):
        return "ascended"
    if book == "Matthew":
        if ch <= 9:
            return "invitation"
        if ch <= 20:
            return "urgency"
        if ch <= 27:
            return "grief"
        return "tenderness"
    if book == "Mark":
        if ch <= 3:
            return "invitation"
        if ch <= 10:
            return "urgency"
        if ch <= 15:
            return "grief"
        return "tenderness"
    if book == "Luke":
        if ch <= 8:
            return "invitation"
        if ch <= 18:
            return "urgency"
        if ch <= 23:
            return "grief"
        return "tenderness"
    if book == "John":
        if ch <= 6:
            return "invitation"
        if ch <= 11:
            return "urgency"
        if ch <= 19:
            return "grief"
        return "tenderness"
    return "invitation"


def infer_audiences(passage: dict) -> list[str]:
    """Infer who was in the room from the audited 1-sentence context field."""
    book = passage["book"]
    ch = passage["chapter"]
    ctx = (passage.get("context") or "").lower()
    out: list[str] = []

    if book == "Revelation" and ch in (2, 3):
        return ["churches"]
    if book == "Revelation":
        return ["individuals", "churches"]
    if any(k in ctx for k in ("pharisee", "scribe", "sadducee", "sanhedrin", "chief priest", "lawyer", "herodian", "religious leader", "high priest", "elder")):
        out.append("religious_leaders")
    if any(k in ctx for k in ("disciple", "twelve", "apostle", "peter", "james", "john", "thomas", "philip", "judas", "upper room", "olivet", "last supper", "farewell")):
        out.append("disciples")
    if any(k in ctx for k in ("crowd", "multitude", "synagogue", "sermon", "people", "galilee", "mountain", "plain", "temple", "public")):
        out.append("crowds")
    if any(k in ctx for k in ("prays to the father", "prayer", "gethsemane", "cries out", "cross", "father")):
        if any(k in ctx for k in ("pray", "gethsemane", "cross", "cries out", "high priestly")):
            out.append("father")
    if any(k in ctx for k in ("devil", "satan", "demon", "unclean spirit", "storm", "wind", "sea", "fig tree")):
        out.append("demons_or_nature")
    if any(k in ctx for k in ("nicodemus", "zacchaeus", "woman", "samaritan", "blind", "leper", "paralytic", "centurion", "rich young", "martha", "mary", "lazarus", "pilate", "criminal", "thief", "saul", "paul", "john", "man", "father of")):
        if "individuals" not in out:
            out.append("individuals")

    if not out:
        out.append("disciples" if book == "John" and ch >= 13 else "crowds")
    return out


def derive_spoken_text(mod: str, has_narr: bool) -> str | None:
    if not has_narr:
        return mod
    m = SIMPLE_LEAD_RE.match(mod.strip())
    if m:
        return m.group(1).strip()
    return None


def load_overrides(valid_refs: set[str]) -> dict[str, dict]:
    if not OVERRIDES_PATH.exists():
        return {}
    raw = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise SystemExit(f"ERROR: {OVERRIDES_PATH} must be a JSON object keyed by reference")
    unknown = sorted(set(raw.keys()) - valid_refs)
    if unknown:
        raise SystemExit(f"ERROR: {OVERRIDES_PATH} contains unknown reference(s): {unknown}")
    return raw


def scaffold_row(passage: dict, overrides: dict[str, dict]) -> dict:
    mod = passage.get("modern_english", "")
    has_narr_detected = bool(NARRATOR_RE.search(mod))
    has_elision = ("..." in mod) or ("…" in mod)
    seed = dict(CURATED_SEEDS.get(passage["reference"], {}))
    override = overrides.get(passage["reference"], {})
    seed.update(override)

    has_narr = bool(seed["has_narrator_framing"]) if "has_narrator_framing" in seed else has_narr_detected
    audiences = list(seed["audiences"]) if "audiences" in seed else infer_audiences(passage)
    arc_phase = seed["arc_phase"] if "arc_phase" in seed else infer_arc_phase(passage)
    spoken = seed.get("spoken_text", derive_spoken_text(mod, has_narr))
    is_verified = bool(seed.get("verified")) and bool(spoken)

    return {
        "passage_id": passage["id"],
        "reference": passage["reference"],
        "arc_phase": arc_phase,
        "audiences": audiences,
        "spoken_text": spoken,
        "has_narrator_framing": has_narr,
        "has_elision": has_elision,
        "misunderstanding_id": seed.get("misunderstanding_id"),
        "clearview_sections": list(seed.get("clearview_sections", [])),
        "key_terms": list(seed.get("key_terms", [])),
        "ot_echo": seed.get("ot_echo"),
        "status": "verified" if is_verified else "draft",
    }


def cmd_init(args: argparse.Namespace) -> int:
    passages = load_jsonl(PASSAGES_PATH)
    valid_refs = {p["reference"] for p in passages}
    overrides = load_overrides(valid_refs)
    existing: dict[str, dict] = {}
    if ENRICHMENTS_PATH.exists() and not args.force:
        for row in load_jsonl(ENRICHMENTS_PATH):
            existing[row["passage_id"]] = row

    out_rows: list[dict] = []
    preserved = 0
    created = 0
    for p in passages:
        pid = p["id"]
        if pid in existing and existing[pid].get("status") == "verified":
            out_rows.append(existing[pid])
            preserved += 1
        else:
            out_rows.append(scaffold_row(p, overrides))
            created += 1

    with ENRICHMENTS_PATH.open("w", encoding="utf-8", newline="\n") as fh:
        for row in out_rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"Wrote {len(out_rows)} rows to {ENRICHMENTS_PATH.relative_to(ROOT)} "
          f"({created} curated/updated, {preserved} verified preserved).")
    return 0


def validate_row(row: dict, idx: int, passage: dict) -> list[str]:
    errs: list[str] = []
    prefix = f"line {idx} ({row.get('reference', '?')})"

    keys = set(row.keys())
    if keys != REQUIRED_KEYS:
        missing = sorted(REQUIRED_KEYS - keys)
        extra = sorted(keys - REQUIRED_KEYS)
        errs.append(f"{prefix}: key mismatch (missing={missing}, extra={extra})")
        return errs

    if not isinstance(row["passage_id"], str) or not UUID_RE.match(row["passage_id"]):
        errs.append(f"{prefix}: invalid passage_id UUID")
    if row["reference"] != passage["reference"]:
        errs.append(f"{prefix}: reference {row['reference']!r} != passages.jsonl {passage['reference']!r}")
    if row["arc_phase"] not in VALID_ARC_PHASES:
        errs.append(f"{prefix}: invalid arc_phase {row['arc_phase']!r}")
    if not isinstance(row["audiences"], list) or any(a not in VALID_AUDIENCES for a in row["audiences"]):
        errs.append(f"{prefix}: invalid audiences {row['audiences']!r}")
    if len(row["audiences"]) != len(set(row["audiences"])):
        errs.append(f"{prefix}: duplicate entries in audiences")
    if row["spoken_text"] is not None and not isinstance(row["spoken_text"], str):
        errs.append(f"{prefix}: spoken_text must be string or null")
    if not isinstance(row["has_narrator_framing"], bool):
        errs.append(f"{prefix}: has_narrator_framing must be boolean")
    if not isinstance(row["has_elision"], bool):
        errs.append(f"{prefix}: has_elision must be boolean")

    mid = row["misunderstanding_id"]
    if mid is not None and (not isinstance(mid, int) or isinstance(mid, bool) or not 1 <= mid <= 12):
        errs.append(f"{prefix}: misunderstanding_id must be null or int 1..12")

    cv = row["clearview_sections"]
    if not isinstance(cv, list) or any(not isinstance(s, int) or isinstance(s, bool) or not 1 <= s <= 19 for s in cv):
        errs.append(f"{prefix}: clearview_sections must be list of ints 1..19")
    if len(cv) != len(set(cv)):
        errs.append(f"{prefix}: duplicate entries in clearview_sections")

    kt = row["key_terms"]
    if not isinstance(kt, list):
        errs.append(f"{prefix}: key_terms must be list")
    else:
        for item in kt:
            if not isinstance(item, dict) or set(item.keys()) != {"greek", "transliteration", "gloss"}:
                errs.append(f"{prefix}: malformed key_term {item!r}")
            elif any(not isinstance(v, str) or not v.strip() for v in item.values()):
                errs.append(f"{prefix}: empty field in key_term {item!r}")

    ot = row["ot_echo"]
    if ot is not None:
        if not isinstance(ot, dict) or set(ot.keys()) != {"reference", "note"}:
            errs.append(f"{prefix}: malformed ot_echo {ot!r}")
        elif any(not isinstance(v, str) or not v.strip() for v in ot.values()):
            errs.append(f"{prefix}: empty field in ot_echo {ot!r}")

    status = row["status"]
    if status not in VALID_STATUSES:
        errs.append(f"{prefix}: invalid status {status!r}")
    if status == "verified":
        if row["arc_phase"] is None:
            errs.append(f"{prefix}: verified row must set arc_phase")
        if not row["audiences"]:
            errs.append(f"{prefix}: verified row must set at least one audience")
        if not row["spoken_text"] or not row["spoken_text"].strip():
            errs.append(f"{prefix}: verified row must have non-empty spoken_text")

    return errs


def cmd_validate(_: argparse.Namespace) -> int:
    if not ENRICHMENTS_PATH.exists():
        print(f"FAIL: {ENRICHMENTS_PATH} does not exist. Run `python3 tools/enrich.py init` first.", file=sys.stderr)
        return 1

    passages = load_jsonl(PASSAGES_PATH)
    passages_by_id = {p["id"]: p for p in passages}
    enrichments = load_jsonl(ENRICHMENTS_PATH)

    errors: list[str] = []
    seen_ids: set[str] = set()
    for idx, row in enumerate(enrichments, 1):
        pid = row.get("passage_id")
        if pid in seen_ids:
            errors.append(f"line {idx}: duplicate passage_id {pid}")
            continue
        seen_ids.add(pid)
        passage = passages_by_id.get(pid)
        if passage is None:
            errors.append(f"line {idx}: passage_id {pid!r} not found in data/passages.jsonl")
            continue
        errors.extend(validate_row(row, idx, passage))

    missing_ids = set(passages_by_id.keys()) - seen_ids
    if missing_ids:
        errors.append(f"missing {len(missing_ids)} passage_id(s) from data/enrichments.jsonl")

    if errors:
        print(f"FAIL: {len(errors)} validation error(s):", file=sys.stderr)
        for e in errors[:25]:
            print(f"  - {e}", file=sys.stderr)
        if len(errors) > 25:
            print(f"  ... and {len(errors) - 25} more", file=sys.stderr)
        return 1

    print(f"OK: {len(enrichments)}/{len(passages)} enrichment records valid and bound 1:1 to data/passages.jsonl.")
    return 0


def cmd_stats(_: argparse.Namespace) -> int:
    if not ENRICHMENTS_PATH.exists():
        print(f"No {ENRICHMENTS_PATH.relative_to(ROOT)} yet. Run `python3 tools/enrich.py init`.", file=sys.stderr)
        return 1

    rows = load_jsonl(ENRICHMENTS_PATH)
    statuses = collections.Counter(r["status"] for r in rows)
    arcs = collections.Counter(r["arc_phase"] or "unassigned" for r in rows)
    auds = collections.Counter(a for r in rows for a in r["audiences"])
    need_spoken = sum(1 for r in rows if not r["spoken_text"])
    has_narr = sum(1 for r in rows if r["has_narrator_framing"])
    has_elision = sum(1 for r in rows if r["has_elision"])
    misunderstandings = sum(1 for r in rows if r["misunderstanding_id"] is not None)
    ot_echoes = sum(1 for r in rows if r["ot_echo"] is not None)
    cv_links = sum(1 for r in rows if r["clearview_sections"])

    print(f"Total enrichments: {len(rows)}")
    print(f"Status:            {dict(statuses)}")
    print(f"Arc phases:        {dict(arcs)}")
    print(f"Audiences:         {dict(auds)}")
    print(f"Narrator framing:  {has_narr} (still needs manual spoken_text: {need_spoken})")
    print(f"Dialogue elisions: {has_elision}")
    print(f"Misunderstandings: {misunderstandings}/12 linked")
    print(f"OT echoes:         {ot_echoes} linked")
    print(f"ClearView links:   {cv_links} passages linked")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage WordsOfJesus data/enrichments.jsonl")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Scaffold or update data/enrichments.jsonl")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing verified rows")
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate", help="Fail-closed validation against passages.jsonl")
    p_val.set_defaults(func=cmd_validate)

    p_stats = sub.add_parser("stats", help="Print enrichment progress summary")
    p_stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
