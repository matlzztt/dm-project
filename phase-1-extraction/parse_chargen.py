"""
Predator types and character-creation limits -> typed records.

Unlike everything else in Phase 1, the input here is not a PDF. Those pages are
prose -- a paragraph and a bullet list per predator type -- so there is nothing
for a style-driven extractor to key on, and the roadmap's assumption that they
were tables was simply wrong. They were transcribed from the printed books by
hand instead, and `out/predator_types.md`, `out/character_creation.md` and
`out/thin_blood_merits_flaws.md` are *source*: nothing regenerates them.

The creation *limits* are still constants in this file rather than parsed out
of the markdown -- the markdown documents them. The Skills and the thin-blood
Merits and Flaws genuinely are parsed from it.

That makes verification the interesting part, because a hand transcription can
be wrong in ways a parser cannot see. Two checks do real work:

**The summary sheet is an independent witness.** The Player's Guide prints each
predator type's Discipline pair twice -- once in the detailed entry (p.175-178
in CORE, p.106-109 in the Player's Guide) and once in the summary sheet at
p.62, reprinted at p.230. Those are separate typesettings by separate hands, so
requiring them to agree catches a slip in either. This is the same shape as the
Companion agreeing with the Player's Guide on clan Disciplines: a witness that
can disagree.

**The Discipline vocabulary is closed.** V5 has twelve Disciplines and no more.
Any name outside that set is a transcription error, not a new Discipline.

Run:  python3 parse_chargen.py
"""

from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# The closed vocabulary. Thin-Blood Alchemy is included because the summary
# sheet lists it among the Disciplines, though no predator type grants it.
DISCIPLINES = {
    "Animalism", "Auspex", "Blood Sorcery", "Celerity", "Dominate", "Fortitude",
    "Obfuscate", "Oblivion", "Potence", "Presence", "Protean",
    "Thin-Blood Alchemy",
}

ATTRIBUTES = {
    "mental": ["Intelligence", "Wits", "Resolve"],
    "physical": ["Strength", "Dexterity", "Stamina"],
    "social": ["Charisma", "Manipulation", "Composure"],
}

# The attribute spread, as dots -> how many Attributes take that value.
ATTRIBUTE_SPREAD = {4: 1, 3: 3, 2: 4, 1: 1}

SKILL_DISTRIBUTIONS = {
    "jack of all trades": {3: 1, 2: 8, 1: 10},
    "balanced": {3: 3, 2: 5, 1: 7},
    "specialist": {4: 1, 3: 3, 2: 3, 1: 3},
}

AGE_CATEGORIES = {
    "childer": {"generation": [12, 13], "blood_potency": 1, "experience": 0},
    "childer (thin-blood)": {"generation": [14, 15, 16], "blood_potency": 0,
                             "experience": 0},
    "neonate": {"generation": [12, 13], "blood_potency": 1, "experience": 15},
    "ancilla": {"generation": [10, 11], "blood_potency": 2, "experience": 35,
                "humanity": -1, "extra_advantages": 2, "extra_flaws": 2},
}

CREATION = {
    "attributes": ATTRIBUTES,
    "attribute_spread": ATTRIBUTE_SPREAD,
    "secondary": {"health": "Stamina + 3", "willpower": "Composure + Resolve"},
    "skill_distributions": SKILL_DISTRIBUTIONS,
    "disciplines": {
        "clan": "two clan Disciplines: two dots in one, one dot in the other",
        "caitiff": "any two Disciplines: two dots in one, one dot in the other",
        "thin_blood": ("none intrinsic; one dot of Thin-Blood Alchemy with the "
                       "Thin-Blood Alchemist Merit"),
    },
    "advantage_points": 7,
    "flaw_points": 2,
    "predator_advantages_are_free": True,
    "thin_blood_merits": [1, 3],
    "convictions": [0, 3],
    "humanity_base": 7,
    "age_categories": AGE_CATEGORIES,
    "source": "Player's Guide, p.62 (Vampire Traits and Types Summary Sheet)",
}


# --------------------------------------------------------------- skills
#
# The Skills arrive as a wall of prose, because that is what the chapter is:
# a heading, a paragraph, five dot descriptions and a specialty list, repeated
# 27 times with two sidebars dropped in the middle. Splitting it is done on the
# *known* Skill names rather than on layout, because layout is exactly what the
# transcription lost.
#
# Which is safe only because the names are known independently: the Player's
# Guide summary sheet at p.62 lists all 27 in a different chapter and a
# different typesetting, and that list is transcribed in
# `character_creation.md` as its own section. `verify` requires the two to
# agree. This is the same shape of check as the predator types' Discipline
# pairs, and it is the only reason parsing prose by name-matching is defensible
# here: a name invented by the splitter would have nothing to match against.

SKILL_CATEGORIES = ("Physical", "Social", "Mental")

_SUMMARY_SKILL_RE = re.compile(r"^- ([a-z][a-z ]+):\s*(.+)$")
_CATEGORY_RE = re.compile(r"^#### (Physical|Social|Mental)\s*$")


def parse_skill_summary(text: str) -> dict[str, dict]:
    """The p.62 list: name -> {category, gloss}. The independent witness."""
    out: dict[str, dict] = {}
    section = text.split("### The 27 Skills, as the summary sheet lists them")
    if len(section) < 2:
        return out
    body = section[1].split("\n## ")[0]
    category = None
    for line in body.splitlines():
        m = _CATEGORY_RE.match(line.strip())
        if m:
            category = m.group(1)
            continue
        m = _SUMMARY_SKILL_RE.match(line.strip())
        if m and category:
            out[m.group(1).strip().lower()] = {
                "name": m.group(1).strip().title(),
                "category": category,
                "gloss": m.group(2).strip(),
            }
    return out


def suspect_splits(text: str) -> list[str]:
    """Words the PDF's columns broke and the transcription un-hyphenated.

    'at tempting', 'special ties', 'Un armed', 'Carv ing'. These are **reported,
    not repaired.** The first version of this silently rewrote the source, and
    it was both dangerous and bad at it: the rule was 'fuse if the second
    fragment is not a word', which missed `Un armed` and `Carv ing` outright
    because 'armed' and 'ing' both score as words, and would have had to guess
    on `special ties`, where both halves are real words and only context says
    otherwise.

    Editing a hand transcription is Matheus's call, not the parser's. Listing
    the suspects lets him fix the source, which stays the single origin of the
    data; a silent repair would make the JSON disagree with the markdown it
    claims to derive from.
    """
    from wordfreq import zipf_frequency

    out: list[str] = []
    for m in re.finditer(r"\b([A-Za-z]{2,})\s+([a-z]{2,6})\b", text):
        a, b = m.group(1), m.group(2)
        fused = (a + b).lower()
        if zipf_frequency(fused, "en") < 3.5:
            continue
        # At least one fragment must be implausible on its own, or the pair is
        # just two ordinary words ('Bar Fights', 'Black Market').
        if min(zipf_frequency(a.lower(), "en"), zipf_frequency(b.lower(), "en")) < 2.0:
            out.append(f"{a} {b} -> {a + b}")
    return sorted(set(out))


def parse_skills(text: str, names: list[str]) -> list[dict]:
    """Split the prose on the known Skill names and read each entry."""
    body = text.split("Physical Skills Physical Skills depend")
    if len(body) < 2:
        return []
    body = "Physical Skills " + body[1]

    # Scan forward, in order, rather than taking each name's first mention.
    #
    # First-mention fails, and the way it fails is instructive: the 'ADDING NEW
    # SKILLS' sidebar sits between Firearms and Larceny and name-drops
    # Academics, Performance and Technology while discussing what should be a
    # Skill at all. Anchoring on first mention put those three entries hundreds
    # of characters before their own text, and all three came out with no
    # specialties -- which is what the check caught.
    #
    # The chapter lists Skills in the same order as the summary sheet, so each
    # entry begins at the first mention *after* the previous entry. A mention
    # inside an earlier Skill's prose is then skipped for free, and a Skill the
    # scan cannot find in order is reported rather than silently misplaced.
    ordered: list[tuple[int, str]] = []
    at = 0
    for n in names:
        m = re.compile(r"(?<![A-Za-z])" + re.escape(n) + r"(?![A-Za-z])").search(body, at)
        if not m:
            continue
        ordered.append((m.start(), n))
        at = m.end()

    recs: list[dict] = []
    for i, (pos, name) in enumerate(ordered):
        end = ordered[i + 1][0] if i + 1 < len(ordered) else len(body)
        chunk = body[pos:end]

        spec = re.search(r"Special(?:ties|izations):\s*(.+?)(?:\n|$)", chunk, re.S)
        specialties: list[str] = []
        if spec:
            specialties = [s.strip(" .") for s in spec.group(1).split(",") if s.strip()]

        # The specialty list is printed after the fifth dot with no break, so
        # it lands inside that dot's text unless it is cut off here.
        dots: dict[int, str] = {}
        for d, t in re.findall(r"(•+)\s*([^•]+)", chunk):
            if not 1 <= len(d) <= 5:
                continue
            t = re.split(r"Special(?:ties|izations):", t)[0]
            dots[len(d)] = " ".join(t.split())[:240]

        recs.append({
            "name": name,
            "kind": "skill",
            "specialties": specialties,
            "dots": dots,
            "suspect_splits": suspect_splits(chunk),
        })
    return recs


def parse_predators(path: str) -> list[dict]:
    """Read the hand-verified markdown into records."""
    recs: list[dict] = []
    cur: dict | None = None
    in_table = False
    summary: dict[str, list[str]] = {}

    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip()

        # The cross-check table at the end, not another predator type.
        if line.startswith("| Predator type"):
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                in_table = False
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) == 2 and not set(cells[0]) <= set("-: "):
                names = [d.strip() for d in re.split(r"\bor\b", cells[1])]
                summary[cells[0].lower()] = names
            continue

        if line.startswith("## "):
            title = line[3:].strip()
            # Section headings that are prose, not predator types.
            if title.lower() in ("format", "summary-sheet cross-check",
                                 "thin-bloods"):
                cur = None
                continue
            cur = {"name": title, "kind": "predator_type"}
            recs.append(cur)
            continue

        m = re.match(r"^- ([a-z_]+):\s*(.*)$", line)
        if m and cur is not None:
            key, val = m.group(1), m.group(2).strip()
            if key in ("specialty", "discipline"):
                cur[key] = [v.strip() for v in val.split("|") if v.strip()]
            elif key == "humanity":
                cur[key] = int(val)
            else:
                cur[key] = val

    return recs, summary


def parse_thin_blood(path: str) -> list[dict]:
    """Thin-blood Merits and Flaws from the hand-verified markdown."""
    recs: list[dict] = []
    cur: dict | None = None
    started = False
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip()
        if line.startswith("---"):
            started = True
            continue
        if line.startswith("## "):
            title = line[3:].strip()
            if title.startswith("Repairs made"):
                cur = None
                break
            if not started or title in ("Format", "The rule that makes them different"):
                cur = None
                continue
            cur = {"name": title, "kind": "thin_blood_trait"}
            recs.append(cur)
            continue
        m = re.match(r"^- ([a-z_]+):\s*(.*)$", line)
        if m and cur is not None:
            key, val = m.group(1), m.group(2).strip()
            cur[key] = int(val) if key == "grants_discipline" else val
    return recs


def bare_discipline(option: str) -> str:
    """'Blood Sorcery (Tremere only)' -> 'Blood Sorcery'."""
    return re.sub(r"\s*\(.*?\)\s*", "", option).strip()


def verify_skills(skills: list[dict], summary: dict[str, dict]) -> list[str]:
    """The two printings must name the same 27 Skills."""
    problems: list[str] = []
    if len(summary) != 27:
        problems.append(f"summary sheet lists {len(summary)} Skills, expected 27")

    got = {s["name"].lower() for s in skills}
    want = set(summary)
    for n in sorted(want - got):
        problems.append(f"summary sheet has {n!r} with no detailed entry")
    for n in sorted(got - want):
        problems.append(f"detailed entry {n!r} is not on the summary sheet")

    by_cat: dict[str, int] = {}
    for s in summary.values():
        by_cat[s["category"]] = by_cat.get(s["category"], 0) + 1
    for cat in SKILL_CATEGORIES:
        if by_cat.get(cat) != 9:
            problems.append(f"{cat} has {by_cat.get(cat, 0)} Skills, expected 9")

    for s in skills:
        if not s["specialties"]:
            problems.append(f"{s['name']}: no specialties parsed")
        # Every Skill is printed with five rated descriptions. A gap is a
        # transcription defect, and without this check the parse reported
        # 0 problems while Medicine had no dot 1 (its bullet is missing) and
        # Occult had no dot 2 (printed with one bullet where two belong).
        missing = [d for d in range(1, 6) if d not in s["dots"]]
        if missing:
            problems.append(
                f"{s['name']}: no description for dot(s) "
                + ", ".join(str(d) for d in missing))
    return problems


def verify_thin_blood(traits: list[dict]) -> list[str]:
    problems: list[str] = []
    merits = [t for t in traits if t.get("type") == "merit"]
    flaws = [t for t in traits if t.get("type") == "flaw"]
    if len(merits) != 8:
        problems.append(f"{len(merits)} thin-blood Merits, expected 8")
    if len(flaws) != 8:
        problems.append(f"{len(flaws)} thin-blood Flaws, expected 8")

    names = {t["name"] for t in traits}
    for t in traits:
        if not t.get("text"):
            problems.append(f"{t['name']}: no text")
        for key in ("excludes", "requires"):
            ref = t.get(key)
            # An exclusion naming something that is not on the list is a
            # transcription error, not a rules subtlety.
            if ref and ref not in names:
                problems.append(f"{t['name']}: {key} {ref!r}, which is not a "
                                f"thin-blood Merit or Flaw")
    return problems


def verify(recs: list[dict], summary: dict[str, list[str]]) -> list[str]:
    problems: list[str] = []

    if len(recs) != 16:
        problems.append(f"expected 16 predator types, parsed {len(recs)}")

    for r in recs:
        name = r["name"]
        if "source" not in r:
            problems.append(f"{name}: no source page")
        if "specialty" not in r:
            problems.append(f"{name}: no specialty options")

        opts = [bare_discipline(d) for d in r.get("discipline", [])]
        if not opts:
            problems.append(f"{name}: no Discipline options")
        for d in opts:
            if d not in DISCIPLINES:
                problems.append(f"{name}: {d!r} is not a V5 Discipline")

        # The independent witness.
        want = summary.get(name.lower())
        if want is None:
            problems.append(f"{name}: absent from the summary-sheet table")
        elif sorted(opts) != sorted(want):
            problems.append(
                f"{name}: entry says {opts}, summary sheet says {want}")

    extra = set(summary) - {r["name"].lower() for r in recs}
    for n in sorted(extra):
        problems.append(f"summary sheet lists {n!r} with no detailed entry")

    # Character-creation arithmetic, which is checkable rather than trusted.
    if sum(ATTRIBUTE_SPREAD.values()) != 9:
        problems.append("attribute spread does not cover 9 Attributes")
    if sum(len(v) for v in ATTRIBUTES.values()) != 9:
        problems.append("attribute list is not 9 Attributes")
    for label, dist in SKILL_DISTRIBUTIONS.items():
        if sum(dist.values()) < 10:
            problems.append(f"skill distribution {label!r} looks too small")

    return problems


def main() -> int:
    # Windows defaults this process's stdout to the ANSI code page, so an em
    # dash goes out as cp1252 0x97 and any UTF-8 consumer -- terminal, pipe,
    # editor -- renders it as a replacement character. The text here is full of
    # em dashes, bullets and curly quotes because the books are, so say UTF-8
    # explicitly rather than letting the locale decide.
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    src = os.path.join(OUT, "predator_types.md")
    if not os.path.exists(src):
        print("out/predator_types.md not found", file=sys.stderr)
        return 1

    recs, summary = parse_predators(src)
    problems = verify(recs, summary)

    # Skills and thin-blood traits, both from hand-verified markdown.
    cc_path = os.path.join(OUT, "character_creation.md")
    cc_text = open(cc_path, encoding="utf-8").read()
    skill_summary = parse_skill_summary(cc_text)
    # Summary-sheet order is the chapter's order, which the scan depends on.
    ordered_names = [v["name"] for v in skill_summary.values()]
    skills = parse_skills(cc_text, ordered_names)
    for s in skills:
        s["category"] = skill_summary[s["name"].lower()]["category"]
        s["gloss"] = skill_summary[s["name"].lower()]["gloss"]
    problems += verify_skills(skills, skill_summary)

    tb_path = os.path.join(OUT, "thin_blood_merits_flaws.md")
    traits = parse_thin_blood(tb_path) if os.path.exists(tb_path) else []
    problems += verify_thin_blood(traits)

    CREATION["skills"] = {c: sorted(s["name"] for s in skills
                                    if s["category"] == c)
                          for c in SKILL_CATEGORIES}

    with open(os.path.join(OUT, "skills.json"), "w", encoding="utf-8") as fh:
        json.dump(skills, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "thin_blood_merits_flaws.json"), "w",
              encoding="utf-8") as fh:
        json.dump(traits, fh, indent=2, ensure_ascii=False)

    with open(os.path.join(OUT, "predator_types.json"), "w", encoding="utf-8") as fh:
        json.dump(recs, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "character_creation.json"), "w", encoding="utf-8") as fh:
        json.dump(CREATION, fh, indent=2, ensure_ascii=False)

    by_book: dict[str, int] = {}
    for r in recs:
        book = (r.get("source") or "?").split(",")[0]
        by_book[book] = by_book.get(book, 0) + 1

    lines = ["# Predator types and character creation", "",
             f"**{len(recs)} predator types** parsed from the hand-verified "
             f"`predator_types.md`, and the character-creation limits from "
             f"`character_creation.md`.", "",
             "| Source | Types |", "|---|---|"]
    for b, n in sorted(by_book.items()):
        lines.append(f"| {b} | {n} |")
    lines += ["", "| Predator type | Disciplines | Humanity | Source |",
              "|---|---|---|---|"]
    for r in sorted(recs, key=lambda x: x["name"]):
        disc = " or ".join(r.get("discipline", []))
        hum = r.get("humanity", "")
        hum = f"{hum:+d}" if isinstance(hum, int) else ""
        lines.append(f"| {r['name']} | {disc} | {hum} | {r.get('source','')} |")
    lines += ["", f"## Checks ({len(problems)} problems)", ""]
    lines += [f"- {p}" for p in problems] or ["- none"]
    with open(os.path.join(OUT, "chargen_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"predator_types={len(recs)} summary_rows={len(summary)} "
          f"skills={len(skills)} thin_blood_traits={len(traits)} "
          f"problems={len(problems)}")
    for p in problems:
        print(f"  ! {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
