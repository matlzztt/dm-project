"""
Predator types and character-creation limits -> typed records.

Unlike everything else in Phase 1, the input here is not a PDF. Those pages are
prose -- a paragraph and a bullet list per predator type -- so there is nothing
for a style-driven extractor to key on, and the roadmap's assumption that they
were tables was simply wrong. They were transcribed from the printed books by
hand instead, and `out/predator_types.md` and `out/character_creation.md` are
*source*: nothing regenerates them.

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


def bare_discipline(option: str) -> str:
    """'Blood Sorcery (Tremere only)' -> 'Blood Sorcery'."""
    return re.sub(r"\s*\(.*?\)\s*", "", option).strip()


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
    src = os.path.join(OUT, "predator_types.md")
    if not os.path.exists(src):
        print("out/predator_types.md not found", file=sys.stderr)
        return 1

    recs, summary = parse_predators(src)
    problems = verify(recs, summary)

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
          f"problems={len(problems)}")
    for p in problems:
        print(f"  ! {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
