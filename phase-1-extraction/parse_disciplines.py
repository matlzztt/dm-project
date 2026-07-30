"""
Phase 1 prototype: extract the CORE Disciplines chapter into typed records
plus heading-bounded prose chunks.

Outputs (written to ./out/):
  disciplines.json   one record per Discipline (characteristics + lore)
  powers.json        one record per power / ritual / formula
  prose_chunks.jsonl retrieval chunks for the framing lore
  report.md          extraction statistics and warnings

Run:  python3 parse_disciplines.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict

import fitz

import v5extract as V

BOOK = "CORE - Vampire The Masquerade 5th Edition.pdf"
BOOK_TITLE = "Vampire: The Masquerade 5th Edition (Core)"
CHAPTER = "Disciplines"

# Field labels that belong to a power/ritual/formula stat block.
STAT_FIELDS = {
    "amalgam": "amalgam",
    "prerequisite": "amalgam",
    "prerequisites": "amalgam",
    "dice pools": "dice_pools",
    "dice pool": "dice_pools",
    "cost": "cost",
    "activation cost": "cost",
    "system": "system",
    "duration": "duration",
    "ingredients": "ingredients",
    "process": "process",
}

# Field labels that belong to a Discipline header block.
DISC_FIELDS = {
    "nicknames": "nicknames",
    "type": "type",
    "masquerade threat": "masquerade_threat",
    "blood resonance": "blood_resonance",
}

# Fields whose text can wrap across a column or page break. 'amalgam' is
# excluded deliberately: it is printed *above* the description and its value
# is always short and structured ('Obfuscate 2'), so it must not swallow the
# description that follows it.
CONTINUABLE = {"dice_pools", "cost", "system", "duration", "ingredients", "process"}

LEVEL_RE = re.compile(r"^Level\s+([1-5])\b", re.I)

# Field labels are normally set in a bold face, but V5's typesetting is not
# perfectly consistent (one 'Duration:' in Potence is set in the body font,
# and Blood Sigils sets 'General Difficulty:' in two different fonts). So a
# body line that opens with a known field name is also treated as a label.
_ALL_LABELS = sorted(set(STAT_FIELDS) | set(DISC_FIELDS), key=len, reverse=True)
LABEL_TEXT_RE = re.compile(
    r"^(" + "|".join(re.escape(k) for k in _ALL_LABELS) + r")\s*:\s", re.I
)
# Rituals and Alchemy formulae are levelled but named differently in play.
KIND_BY_GROUP = {"Rituals": "ritual", "Thin-Blood Alchemy": "formula"}
# 'Rituals' is a subsection of Blood Sorcery, not a Discipline of its own.
NOT_A_DISCIPLINE = {"Rituals", "General Rules"}


# Retrieval chunk sizing. Prose is split on paragraph boundaries only, so
# chunks stay semantically whole; a single long paragraph is never cut.
MAX_CHUNK_CHARS = 2400
MIN_CHUNK_CHARS = 120


def split_paragraphs(paras: list[str], limit: int) -> list[str]:
    """Group paragraphs into chunks no larger than `limit` where possible."""
    out: list[str] = []
    cur: list[str] = []
    size = 0
    for p in paras:
        if cur and size + len(p) > limit:
            out.append("\n\n".join(cur))
            cur, size = [], 0
        cur.append(p)
        size += len(p) + 2
    if cur:
        out.append("\n\n".join(cur))
    return out


def norm_key(raw: str) -> str:
    return re.sub(r"\s+", " ", raw.strip().lower())


def split_label(text: str) -> tuple[str, str]:
    key, _, val = text.partition(":")
    return norm_key(key), val.strip()


def _superseded_merge_titles(items, real=None):
    """Superseded by V5extract.merge_headings; kept for reference.

    Both chapter titles ('Thin-Blood' / 'Alchemy') and long run-in names
    ("Warding Circle Against" / "Ghouls") extract as two items. Consecutive
    items of the same heading role on the same page are always one heading:
    a real V5 heading is never immediately followed by another with no body
    text between them.
    """
    out: list[V.Item] = []
    for it in items:
        if (
            out
            and it.role in ("h_chapter", "h_runin")
            and out[-1].role == it.role
            and out[-1].pdf_page == it.pdf_page
        ):
            # join_lines so a name broken as "Wake with Evening's Fresh-" +
            # "ness" comes back as one word rather than two
            merged = V.join_lines([out[-1].text, it.text], real)
            out[-1] = V.Item(it.role, merged, it.pdf_page, it.printed_page)
        else:
            out.append(it)
    return out


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(here), "pdfs", "V5E - All Official Assets"
    )
    path = os.path.join(pdf_dir, BOOK)
    if not os.path.exists(path):
        print(f"cannot find {path}", file=sys.stderr)
        return 1

    doc = fitz.open(path)
    prof = V.profile_book(doc)
    start, end = V.chapter_range(doc, CHAPTER)
    toc_groups = [t[0] for t in V.subsections(doc, start, end)]

    items = V.merge_headings(list(V.iter_items(doc, prof, start, end)), prof.real_compounds)
    items = V.mark_asides(items, V.font_family(prof.body[0]))
    # Sidebars are separate content, not part of any power's stat block.
    asides = [it for it in items if it.role in ("aside_title", "aside")]
    items = [it for it in items if it.role not in ("aside_title", "aside")]

    disciplines: dict[str, dict] = {}
    powers: list[dict] = []
    chunks: list[dict] = []
    warnings: list[str] = []

    group = None          # current Discipline / Rituals / Alchemy heading
    level = None
    cur_power: dict | None = None
    section = None         # current h_section within a group
    prose: list[str] = []  # accumulating prose for the current section
    prose_ctx = None
    prose_runins: list[tuple[int, str, str | None]] = []

    def flush_power():
        nonlocal cur_power
        if cur_power:
            desc = V.join_lines(cur_power.pop("_desc"), prof.real_compounds)
            cur_power.pop("_last_field", None)
            cur_power["description"] = desc
            powers.append(cur_power)
            cur_power = None

    def flush_prose():
        nonlocal prose, prose_ctx
        if prose and prose_ctx:
            paras = [p for p in prose if p.strip()]
            for part in split_paragraphs(paras, MAX_CHUNK_CHARS):
                if len(part) >= MIN_CHUNK_CHARS:
                    chunks.append({**prose_ctx, "text": part})
        prose, prose_ctx = [], None

    def open_prose(grp, sec, page):
        nonlocal prose_ctx
        prose_ctx = {
            "book": BOOK_TITLE,
            "chapter": CHAPTER,
            "section": grp,
            "subsection": sec,
            "printed_page": page,
            "kind": "prose",
        }

    for it in items:
        role, text = it.role, it.text
        # font-independent label recovery (see LABEL_TEXT_RE)
        if role == "body" and LABEL_TEXT_RE.match(text):
            role = "label"

        if role == "h_chapter":
            if text.strip().lower() == CHAPTER.lower():
                continue  # the chapter title page itself
            flush_power()
            flush_prose()
            group = V.title_case(text) if text.islower() else text.strip()
            level, section = None, None
            if group not in NOT_A_DISCIPLINE:
                disciplines.setdefault(
                    group,
                    {
                        "book": BOOK_TITLE,
                        "chapter": CHAPTER,
                        "name": group,
                        "printed_page": it.printed_page,
                        "nicknames": None,
                        "type": None,
                        "masquerade_threat": None,
                        "blood_resonance": None,
                        "characteristics": None,
                        "lore": [],
                    },
                )
            open_prose(group, None, it.printed_page)
            continue

        if role == "h_section":
            flush_power()
            m = LEVEL_RE.match(text)
            if m:
                flush_prose()
                level = int(m.group(1))
                section = text
            else:
                flush_prose()
                section = text
                open_prose(group, section, it.printed_page)
            continue

        if role == "h_runin":
            # Inside a levelled block a run-in heading names a power.
            if group and level:
                flush_power()
                flush_prose()
                kind = KIND_BY_GROUP.get(group, "power")
                cur_power = {
                    "id": None,
                    "book": BOOK_TITLE,
                    "chapter": CHAPTER,
                    "discipline": "Blood Sorcery" if group == "Rituals" else group,
                    "kind": kind,
                    "level": level,
                    "name": V.title_case(text),
                    "amalgam": None,
                    "dice_pools": None,
                    "cost": None,
                    "system": None,
                    "duration": None,
                    "ingredients": None,
                    "process": None,
                    "extra": {},
                    "description": "",
                    "printed_page": it.printed_page,
                    "pdf_page": it.pdf_page,
                    "_desc": [],
                }
            else:
                # A run-in heading outside a levelled block is a prose
                # sub-heading ('learning disciplines', 'warding circles',
                # the Alchemy distillation methods), not a power.
                prose_runins.append((it.printed_page, V.title_case(text), group))
                prose.append(f"**{V.title_case(text)}**")
            continue

        if role == "label":
            key, val = split_label(text)
            if cur_power is not None and key in STAT_FIELDS:
                fld = STAT_FIELDS[key]
                cur_power[fld] = f"{cur_power[fld]} {val}".strip() if cur_power[fld] else val
                if fld in CONTINUABLE:
                    cur_power["_last_field"] = fld
                continue
            if group in disciplines and key in DISC_FIELDS:
                disciplines[group][DISC_FIELDS[key]] = val
                continue
            if cur_power is not None:
                cur_power["extra"][key] = val
            else:
                prose.append(f"**{text}**")
            continue

        # body / italic
        if cur_power is not None:
            # V5 lays out a power as description first, then its bulleted
            # fields. So once any field has been seen, further body text is a
            # continuation of that field which wrapped across a column or page
            # break -- not part of the description.
            lf = cur_power.get("_last_field")
            if lf:
                prev = cur_power[lf] or ""
                # join_lines resolves a hyphen left dangling at the break
                cur_power[lf] = V.join_lines([prev, text], prof.real_compounds)
            else:
                cur_power["_desc"].append(text)
        else:
            if group in disciplines and section == "Characteristics":
                d = disciplines[group]
                d["characteristics"] = f"{d['characteristics']} {text}".strip() if d["characteristics"] else text
            elif group in disciplines and section is None:
                disciplines[group]["lore"].append(text)
            prose.append(text)

    flush_power()
    flush_prose()

    # ---------------- post-processing ----------------
    for p in powers:
        slug = re.sub(r"[^a-z0-9]+", "-", p["name"].lower()).strip("-")
        dslug = re.sub(r"[^a-z0-9]+", "-", p["discipline"].lower()).strip("-")
        p["id"] = f"core.{dslug}.{p['kind']}.{p['level']}.{slug}"

    for d in disciplines.values():
        d["lore"] = "\n\n".join(d["lore"]).strip() or None

    # ---------------- validation ----------------
    by_group = defaultdict(list)
    for p in powers:
        by_group[(p["discipline"], p["kind"])].append(p)

    for p in powers:
        if p["kind"] == "power" and not p["system"]:
            warnings.append(f"power missing System: {p['id']} (p.{p['printed_page']})")
        if p["kind"] == "power" and not p["cost"]:
            warnings.append(f"power missing Cost: {p['id']} (p.{p['printed_page']})")
        if len(p["description"]) < 30:
            warnings.append(f"suspiciously short description: {p['id']} (p.{p['printed_page']})")
    # Thin-Blood Alchemy genuinely has no 'Type:' line in the book -- verified
    # against printed p.282. Absence there is a source fact, not a parse miss.
    KNOWN_ABSENT = {("Thin-Blood Alchemy", "type"),
                    ("Thin-Blood Alchemy", "masquerade_threat")}
    for name, d in disciplines.items():
        for f in ("type", "blood_resonance", "masquerade_threat"):
            if not d[f] and (name, f) not in KNOWN_ABSENT:
                warnings.append(f"discipline missing {f}: {name}")

    seen = set()
    for p in powers:
        if p["id"] in seen:
            warnings.append(f"duplicate id: {p['id']}")
        seen.add(p["id"])

    # ---------------- write ----------------
    out = os.path.join(here, "out")
    os.makedirs(out, exist_ok=True)

    with open(os.path.join(out, "powers.json"), "w", encoding="utf-8") as fh:
        json.dump(powers, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "disciplines.json"), "w", encoding="utf-8") as fh:
        json.dump(list(disciplines.values()), fh, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "prose_chunks.jsonl"), "w", encoding="utf-8") as fh:
        for c in chunks:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")

    lines = [
        "# Disciplines extraction report",
        "",
        f"- Source: `{BOOK}`",
        f"- Chapter: {CHAPTER}, PDF pages {start}-{end - 1} "
        f"(printed {start - prof.page_offset}-{end - 1 - prof.page_offset})",
        f"- Body style: `{prof.body[0]}` {prof.body[1]}pt; page offset {prof.page_offset}",
        f"- TOC subsections: {len(toc_groups)} -> {', '.join(toc_groups)}",
        "",
        f"**{len(powers)} stat records** across {len(by_group)} groups; "
        f"**{len(disciplines)} Disciplines**; **{len(chunks)} prose chunks**.",
        "",
        "| Group | Kind | Records | Levels present |",
        "|---|---|---|---|",
    ]
    for (disc, kind), ps in sorted(by_group.items()):
        lv = sorted({p["level"] for p in ps})
        lines.append(f"| {disc} | {kind} | {len(ps)} | {', '.join(map(str, lv))} |")

    cover = {
        f: sum(1 for p in powers if p[f]) for f in
        ("dice_pools", "cost", "system", "duration", "amalgam", "ingredients", "process")
    }
    lines += ["", "## Field coverage", "", "| Field | Records with value | % |", "|---|---|---|"]
    for f, c in cover.items():
        lines.append(f"| {f} | {c} | {100 * c / max(len(powers), 1):.0f}% |")

    total_runins = sum(1 for it in items if it.role == "h_runin")
    lines += [
        "",
        "## Heading reconciliation",
        "",
        "Every run-in heading in the chapter is accounted for, so nothing was "
        "silently dropped:",
        "",
        f"- {total_runins} run-in headings found in the chapter",
        f"- {len(powers)} became stat records (inside a `Level N` block)",
        f"- {len(prose_runins)} are prose sub-headings, correctly not treated as powers:",
    ]
    for pg, name, grp in prose_runins:
        lines.append(f"    - p.{pg} {grp or '-'}: {name}")
    if total_runins != len(powers) + len(prose_runins):
        lines.append(
            f"- **MISMATCH**: {total_runins} != {len(powers)} + {len(prose_runins)}"
        )

    lines += ["", f"## Warnings ({len(warnings)})", ""]
    lines += [f"- {w}" for w in warnings] or ["- none"]

    with open(os.path.join(out, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"powers={len(powers)} disciplines={len(disciplines)} chunks={len(chunks)} warnings={len(warnings)}")
    for w in warnings[:15]:
        print("  !", w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
