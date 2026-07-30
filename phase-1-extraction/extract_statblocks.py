"""
Generic, book-agnostic stat block extraction.

`parse_disciplines.py` is a chapter-specific state machine. This module instead
finds stat blocks *anywhere* in *any* V5 book by looking for clusters of known
field labels, and classifies each cluster by which vocabulary it uses:

  power  Cost / System / Duration / Dice Pools / Ingredients / Process ...
  npc    Clan / Sire / Embraced / Attributes / Skills / Disciplines ...

Requiring at least two labels from a known vocabulary is what makes this safe.
V5 books are full of colon-led lines that are not fields at all -- dialogue
('Zhang: ...', 'Subject 23: ...'), running heads and TOC entries -- and none of
those cluster with real field names.

Run:  python3 extract_statblocks.py ["Book Name.pdf" ...]
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict

import fitz

import v5extract as V

# ---------------------------------------------------------------- vocabularies

POWER_FIELDS = {
    "amalgam": "amalgam",
    "prerequisite": "prerequisites",
    "prerequisites": "prerequisites",
    "prerequisite power": "prerequisites",
    "prerequisite powers": "prerequisites",
    "dice pool": "dice_pools",
    "dice pools": "dice_pools",
    "cost": "cost",
    "activation cost": "cost",
    "system": "system",
    "duration": "duration",
    "ingredients": "ingredients",
    "process": "process",
    "general difficulty": "difficulty",
    "general difficulties": "difficulty",
    "special": "special",
    "possible extras": "extras",
    "additional rolls": "additional_rolls",
    "possible rewards": "rewards",
    "rewards": "rewards",
    "possible consequences": "consequences",
    "athanor": "athanor",
    "preferred resonances": "resonance",
    "resonance": "resonance",
    "blood resonance": "resonance",
    "type": "type",
    "masquerade threat": "masquerade_threat",
}

NPC_FIELDS = {
    "clan": "clan",
    "sire": "sire",
    "embraced": "embraced",
    "generation": "generation",
    "ambition": "ambition",
    "desire": "desire",
    "convictions": "convictions",
    "conviction": "convictions",
    "touchstones": "touchstones",
    "touchstone": "touchstones",
    "attributes": "attributes",
    "secondary attributes": "secondary_attributes",
    "skills": "skills",
    "disciplines": "disciplines",
    "disciplines and powers": "disciplines",
    "blood potency": "blood_potency",
    "humanity": "humanity",
    "standard dice pools": "standard_dice_pools",
    "exceptional dice pools": "exceptional_dice_pools",
    "equipment": "equipment",
    "quote": "quote",
    "predator type": "predator_type",
    "notable traits": "notable_traits",
    "advantages": "advantages",
    "flaws": "flaws",
    "merits": "merits",
    "true age": "true_age",
    "apparent age": "apparent_age",
}

ALL_FIELDS = {**POWER_FIELDS, **NPC_FIELDS}

# Minimum recognised labels for a cluster to count as a stat block.
MIN_FIELDS = 2
# A cluster is broken by this many consecutive non-label items.
MAX_GAP = 3

LEVEL_RE = re.compile(r"^Level\s+([1-5])\b", re.I)

# V5's long character write-ups are divided by all-caps section markers --
# 'MORTAL DAYS: SELFIES AND BRUNCH', 'KINDRED NIGHTS: ...', 'PLOTS AND
# SCHEMES:', 'DOMAIN AND HAVEN:'. The stat block sits at the end of the
# write-up, so the *nearest* heading is one of these markers rather than the
# character. Naming has to step back past them to reach the actual name.
SECTION_MARKER_RE = re.compile(r"^[A-Z][A-Z0-9 '’&/-]{2,}:")


def pick_name(stack: list[tuple[str, str, int]]) -> tuple[str, str, int] | None:
    """Nearest preceding heading that names something, not a write-up divider."""
    for h in reversed(stack):
        if not SECTION_MARKER_RE.match(h[0].strip()):
            return h
    return stack[-1] if stack else None


_ALL_LABEL_RE = re.compile(
    r"^(" + "|".join(re.escape(k) for k in sorted(ALL_FIELDS, key=len, reverse=True))
    + r")\s*:\s",
    re.I,
)


def norm_key(raw: str) -> str:
    return re.sub(r"\s+", " ", raw.strip().lower())


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ---------------------------------------------------------------- extraction


def statblocks(doc: fitz.Document, prof: V.BookProfile, book_title: str) -> tuple[list[dict], dict]:
    items = V.merge_headings(list(V.iter_items(doc, prof, 1, len(doc) + 1)), prof.real_compounds)
    # Sidebar titles name their sidebar's stat block, so they count as headings
    # here; what matters is that they no longer split main-flow blocks.
    items = V.mark_asides(items, V.font_family(prof.body[0]))

    chapter = None
    section = None
    level = None
    headings: list[tuple[str, str, int]] = []   # recent (text, role, page)
    clusters: list[dict] = []

    cur: dict | None = None
    gap = 0

    def close():
        nonlocal cur, gap
        if cur and len(cur["fields"]) >= MIN_FIELDS:
            clusters.append(cur)
        cur, gap = None, 0

    for it in items:
        role, text = it.role, it.text
        if role == "body" and _ALL_LABEL_RE.match(text):
            role = "label"

        if role == "aside":
            role = "body"
        if role in ("h_chapter", "h_section", "h_runin", "aside_title"):
            close()
            m = LEVEL_RE.match(text)
            if m:
                level = int(m.group(1))
            else:
                if role == "h_chapter":
                    chapter, section, level = text, None, None
                elif role == "h_section":
                    section, level = text, None
                headings.append((text, role, it.printed_page))
                del headings[:-8]   # only the local neighbourhood can name a block
            continue

        if role == "label":
            key, _, val = text.partition(":")
            k = norm_key(key)
            if k not in ALL_FIELDS:
                # unknown colon-led line: tolerate inside a block, else ignore
                if cur:
                    gap += 1
                    if gap > MAX_GAP:
                        close()
                continue
            if cur is None:
                named = pick_name(headings)
                cur = {
                    "name": named[0] if named else None,
                    "name_role": named[1] if named else None,
                    "chapter": chapter,
                    "section": section,
                    "level": level,
                    "printed_page": it.printed_page,
                    "pdf_page": it.pdf_page,
                    "fields": {},
                    "order": [],
                    "last": None,
                }
            fld = ALL_FIELDS[k]
            v = val.strip()
            cur["fields"][fld] = f"{cur['fields'][fld]} {v}".strip() if fld in cur["fields"] else v
            cur["order"].append(k)
            cur["last"] = fld
            gap = 0
            continue

        # body / italic
        if cur is not None:
            # Continuation of the previous field, which may have wrapped across
            # a column break. Test for the key's presence, not truthiness: a
            # label whose value starts on the next line arrives as an empty
            # string, and `if value` would drop the continuation entirely.
            if cur["last"] is not None and cur["last"] in cur["fields"]:
                cur["fields"][cur["last"]] = V.join_lines(
                    [cur["fields"][cur["last"]], text], prof.real_compounds
                ).strip()
            gap += 1
            if gap > MAX_GAP:
                close()
        continue

    close()
    clusters = _merge_split_sheets(clusters, prof)

    # ---------------- classify, score and shape ----------------
    records: list[dict] = []
    for c in clusters:
        pw = sum(1 for k in c["order"] if k in POWER_FIELDS)
        np_ = sum(1 for k in c["order"] if k in NPC_FIELDS)
        outcome = sum(1 for k in c["order"] if ALL_FIELDS.get(k) in
                      ("rewards", "consequences", "additional_rolls", "extras"))
        if outcome and outcome >= max(pw - outcome, np_):
            kind = "outcome_table"
        elif np_ > pw:
            kind = "npc"
        else:
            kind = "power"

        name = (c["name"] or "").strip()
        problems = name_problems(name)
        empty = sum(1 for v in c["fields"].values() if not str(v).strip())
        if c["fields"] and empty / len(c["fields"]) > 0.4:
            problems.append(f"{empty}/{len(c['fields'])} fields empty")
        cut = [k for k, v in c["fields"].items() if truncated(str(v))]
        if cut:
            problems.append("field(s) cut mid-word: " + ", ".join(sorted(cut)))

        rec = {
            "id": f"{slug(book_title)}.{kind}.{slug(name) or 'unnamed'}.p{c['printed_page']}",
            "book": book_title,
            "kind": kind,
            "name": V.title_case(name) if name.islower() else name,
            "chapter": c["chapter"],
            "section": c["section"],
            "level": c["level"],
            "printed_page": c["printed_page"],
            "pdf_page": c["pdf_page"],
            "fields": c["fields"],
            "field_count": len(c["fields"]),
            "needs_review": bool(problems),
            "review_reasons": problems,
        }
        records.append(rec)

    # A real name identifies one thing. When several blocks in a book share a
    # name, the parser has fallen back on something generic -- a chapter title
    # or a running head -- rather than finding each block's own heading. This
    # is the check that catches names which look plausible in isolation: 14
    # Blood Sigils blocks were once all called 'Vampire: The Masquerade'.
    name_counts = Counter(r["name"] for r in records if r["name"])
    for r in records:
        n = name_counts.get(r["name"], 0)
        if n > 2:
            r["review_reasons"].append(f"name shared by {n} blocks; likely not its own")
            r["needs_review"] = True

    stats = {
        "items": len(items),
        "clusters": len(clusters),
        "kinds": dict(Counter(r["kind"] for r in records)),
        "unnamed": sum(1 for r in records if not r["name"]),
        "needs_review": sum(1 for r in records if r["needs_review"]),
        "clean": sum(1 for r in records if not r["needs_review"]),
    }
    return records, stats


def _merge_split_sheets(clusters: list[dict], prof: V.BookProfile) -> list[dict]:
    """Rejoin an NPC sheet that was cut in two by a column break.

    A character sheet lists each field once, so two adjacent clusters on the
    same page whose recognised fields do not overlap are one sheet that got
    split -- not two characters. Overlapping fields mean two real sheets, and
    those are left alone. The surviving name is the first non-empty one, since
    the sheet's heading precedes its fields.
    """
    out: list[dict] = []
    for c in clusters:
        prev = out[-1] if out else None
        if (
            prev
            and prev["printed_page"] == c["printed_page"]
            and not (set(prev["fields"]) & set(c["fields"]))
            and sum(1 for k in prev["order"] if k in NPC_FIELDS) >= 1
            and sum(1 for k in c["order"] if k in NPC_FIELDS) >= 1
        ):
            prev["fields"].update(c["fields"])
            prev["order"].extend(c["order"])
            prev["last"] = c["last"]
            continue
        out.append(c)
    return out


# A heading that named a stat block should look like a title. These checks
# quarantine records whose name was picked up from body text or table data
# instead, so that bad records are visible rather than silently wrong.
_SENTENCE_END = re.compile(r"[.!?]\s*$")
_LOOKS_LIKE_DATA = re.compile(r"\b\d+\s*,|\b(Health|Willpower)\s+\d", re.I)


def truncated(value: str) -> bool:
    """True if a field value looks cut off mid-word at a column break.

    'Strength 3, Dexterity 3, Stamina 4; Cha' -- the trailing fragment is not a
    word, so the rest of the value is sitting in the next column and was never
    picked up.
    """
    v = value.rstrip().rstrip(",;:")
    if not v or v.endswith((".", "!", "?", ")", '"', "”")):
        return False
    last = re.sub(r"[^\w']", "", v.split()[-1]) if v.split() else ""
    if not last or last.isdigit() or len(last) > 5:
        return False
    if last.lower() in ("a", "i", "an", "the", "of", "or", "and", "to", "in", "st", "nd", "rd", "th"):
        return False
    from wordfreq import zipf_frequency
    return zipf_frequency(last.lower(), "en") < 1.5


def name_problems(name: str) -> list[str]:
    out: list[str] = []
    if not name:
        out.append("no name found")
        return out
    if len(name) > 60:
        out.append("name too long to be a heading")
    if _SENTENCE_END.search(name):
        out.append("name ends like a sentence")
    if _LOOKS_LIKE_DATA.search(name):
        out.append("name looks like stat data")
    if name[:1].isdigit():
        out.append("name starts with a digit")
    return out


def run(pdf_dir: str, books: list[str], out_dir: str) -> int:
    os.makedirs(out_dir, exist_ok=True)
    summary = []
    for bk in books:
        path = os.path.join(pdf_dir, bk)
        if not os.path.exists(path):
            print(f"  skip (not found): {bk}", file=sys.stderr)
            continue
        doc = fitz.open(path)
        title = re.sub(r"\s*-\s*V5E\.pdf$", "", bk)
        title = re.sub(r"^(SOURCE|CORE|STORY)\s*-\s*", "", title)
        prof = V.profile_book(doc)
        recs, stats = statblocks(doc, prof, title)

        name = slug(title)
        with open(os.path.join(out_dir, f"{name}.statblocks.json"), "w", encoding="utf-8") as fh:
            json.dump(recs, fh, indent=2, ensure_ascii=False)

        fieldc = Counter()
        for r in recs:
            fieldc.update(r["fields"].keys())
        summary.append({
            "book": title, "pages": len(doc), "body": f"{prof.body[0]} {prof.body[1]}pt",
            "offset": prof.page_offset, **stats, "top_fields": fieldc.most_common(8),
        })
        print(f"{title[:34]:36} pages={len(doc):4} blocks={len(recs):4} "
              f"clean={stats['clean']:4} review={stats['needs_review']:4} {stats['kinds']}")
        doc.close()

    lines = ["# Generic stat block extraction", "",
             "Label-cluster detection applied across books with no per-book code.", "",
             "| Book | Pages | Blocks | Clean | Needs review | Kinds | Body style | Offset |",
             "|---|---|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(f"| {s['book']} | {s['pages']} | {s['clusters']} | {s['clean']} | "
                     f"{s['needs_review']} | {s['kinds']} | {s['body']} | {s['offset']} |")
    lines += ["", "## Most common fields per book", ""]
    for s in summary:
        lines.append(f"- **{s['book']}**: " + ", ".join(f"`{k}`×{v}" for k, v in s["top_fields"]))
    with open(os.path.join(out_dir, "statblocks_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return 0


DEFAULT_BOOKS = [
    "SOURCE - Player's Guide - V5E.pdf",
    "SOURCE - Blood Sigils - V5E.pdf",
    "SOURCE - Cults of the Blood Gods - V5E.pdf",
    "SOURCE - VtM Companion - V5E.pdf",
]


def main(argv: list[str]) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(here), "pdfs", "V5E - All Official Assets"
    )
    books = argv[1:] or DEFAULT_BOOKS
    return run(pdf_dir, books, os.path.join(here, "out"))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
