"""
The typed records Phase 3 generates from, and the printed rules it obeys.

Every generator here shares one constraint: **whatever it produces has to be
checkable against a printed rule.** A generator that invents a mechanic is
worse than no generator, for exactly the reason the retrieval side treats a
plausible wrong answer as worse than a missing one -- output that looks
mechanically valid gets used at the table without being checked.

So nothing in this module is a constant I chose. The Resonance-to-Discipline
map, the random temperament table and the feeding table are read out of
`out/tables_verified.json`, which was transcribed from the printed pages and
checked by hand. The clan Disciplines, predator types, creation limits, victims
and sites are read out of the Phase 1 record files. Where a rule is prose and
has no table -- the effects of temperament, the Toolkit's own intensity roll --
it is written here as a short constant *with the phrase it paraphrases*, and
`check_sources()` fails if that phrase is no longer on the page it cites.

That last part is the point. A hardcoded rule with a citation next to it is
still an assertion; a hardcoded rule that stops the program when the corpus
stops containing it is a check. Run:

    python3 v5data.py        # loads everything and verifies it against the corpus
"""

from __future__ import annotations

import sys

import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(os.path.dirname(HERE), "phase-1-extraction", "out")

CORE = "Vampire: The Masquerade 5th Edition (Core)"


class MissingData(Exception):
    """A Phase 1 output this depends on has not been built.

    Raised rather than defaulted. A generator that silently falls back on a
    smaller set of clans, or on no predator types at all, still produces
    confident-looking characters -- and the missing constraint is invisible in
    the output.
    """


def _load(name: str, produced_by: str):
    path = os.path.join(CORPUS, name)
    if not os.path.exists(path):
        raise MissingData(f"{path} not found; run phase-1-extraction/{produced_by}")
    return json.load(open(path, encoding="utf-8"))


# ------------------------------------------------------------------ records

def clans() -> list[dict]:
    return _load("clans.json", "parse_clans.py")


def clan_disciplines() -> dict[str, list[str]]:
    """clan name -> its in-clan Disciplines. The one constraint that makes a
    vampire stat block legal rather than merely plausible."""
    return {c["clan"]: [d["name"] for d in c["disciplines"]] for c in clans()}


def predator_types() -> list[dict]:
    return _load("predator_types.json", "parse_chargen.py")


def coterie_types(no_sect_standing: bool = False) -> list[dict]:
    """The 21 printed coterie types, Player's Guide pp.158-168.

    `no_sect_standing` keeps only the types whose printed prerequisites do not
    require Status or Mawla. That is the filter the chronicle brief asks for --
    a crew with no sect contact cannot buy rank inside a sect or a patron
    within one -- and it is read off the prerequisites rather than judged by
    me, so the reason survives in the record. It leaves 13 of the 21.
    """
    recs = _load("coterie_types.json", "parse_coteries.py")
    return [r for r in recs if not (no_sect_standing and r["needs_sect_standing"])]


def creation_limits() -> dict:
    return _load("character_creation.json", "parse_chargen.py")


def skills() -> list[dict]:
    """The 27 Skills, hand-transcribed and cross-checked against the summary
    sheet at Player's Guide p.62."""
    return _load("skills.json", "parse_chargen.py")


def skill_names() -> dict[str, list[str]]:
    """category -> Skill names. What a character sheet spreads its dots over."""
    out: dict[str, list[str]] = {}
    for s in skills():
        out.setdefault(s["category"], []).append(s["name"])
    return {k: sorted(v) for k, v in out.items()}


def thin_blood_traits() -> list[dict]:
    """The 16 thin-blood Merits and Flaws. They carry no dot value and do not
    count against the Advantage budget -- see the source markdown."""
    return _load("thin_blood_merits_flaws.json", "parse_chargen.py")


def victims() -> list[dict]:
    return _load("toolkit_victims.json", "parse_toolkit.py")


def sites() -> list[dict]:
    return _load("toolkit_sites.json", "parse_toolkit.py")


def npcs(clean_only: bool = True) -> list[dict]:
    """Every extracted NPC stat block, across all books.

    These are the validator's test set rather than input to a generator: a
    validator that calls a published Chicago by Night character illegal is
    wrong about the rules, which is what makes them a test that can fail.
    """
    out = []
    for path in sorted(glob.glob(os.path.join(CORPUS, "*.statblocks.json"))):
        for r in json.load(open(path, encoding="utf-8")):
            if r["kind"] != "npc":
                continue
            if clean_only and r.get("needs_review"):
                continue
            out.append(r)
    if not out:
        raise MissingData("no stat blocks; run phase-1-extraction/extract_statblocks.py")
    return out


# ------------------------------------------------------------- verified tables

def _tables() -> dict[str, dict]:
    return {t["title"]: t for t in _load("tables_verified.json", "build_tables.py")
            if t["status"] == "table"}


def table(title: str) -> dict:
    t = _tables().get(title)
    if t is None:
        raise MissingData(f"no hand-verified table titled {title!r}")
    return t


def cite(t: dict) -> str:
    return f"{t['book']}, p.{t['printed_page']}"


def resonance_disciplines() -> tuple[dict[str, list[str]], str]:
    """Resonance -> the two Disciplines its blood empowers. Core p.227."""
    t = table("Resonance and Disciplines")
    return ({r[0]: [d.strip() for d in r[1].split(",")] for r in t["rows"][1:]},
            cite(t))


def discipline_resonance() -> dict[str, str]:
    """The same table read backwards: 'I want Potence' -> 'find Choleric blood'."""
    out = {}
    for res, discs in resonance_disciplines()[0].items():
        for d in discs:
            out[d] = res
    return out


def _ranges(cells: list[str]) -> list[tuple[int, int, str]]:
    """['1-5: Well-balanced', '6-8: Fleeting'] -> [(1,5,'Well-balanced'), ...].

    A d10 is read 1-9 then 0 for ten, so '9-0' is the range 9..10.
    """
    out = []
    for cell in cells:
        m = re.match(r"^\s*(\d)\s*-\s*(\d)\s*:\s*(.+)$", cell)
        if not m:
            continue
        lo, hi = int(m.group(1)), int(m.group(2)) or 10
        out.append((lo, hi, m.group(3).strip()))
    return out


def random_resonance_table() -> tuple[list[tuple[int, int, str]], str]:
    """The d10 Resonance table, core p.228, derived from the verified rows."""
    t = table("Random Temperament and Random Resonance")
    return _ranges([r[1] for r in t["rows"][1:] if len(r) > 1]), cite(t)


def random_temperament_table() -> tuple[list[tuple[int, int, str]], str]:
    t = table("Random Temperament and Random Resonance")
    return _ranges([r[0] for r in t["rows"][1:]]), cite(t)


def human_feeding_rows() -> tuple[list[dict], str]:
    """What a drink from a human vessel slakes. Core p.212."""
    t = table("Feeding — Hunger Slaked by Source")
    rows = [{"source": r[0], "hunger": r[1], "time": r[2], "notes": r[3]}
            for r in t["rows"][1:] if "human" in r[0].lower()]
    return rows, cite(t)


def blood_potency_rows() -> tuple[dict[int, dict], str]:
    """Blood Potency -> its printed effects. Core p.216."""
    t = table("Blood Potency")
    head = [h.lower().replace(" ", "_") for h in t["rows"][0]]
    out = {}
    for r in t["rows"][1:]:
        row = dict(zip(head, r))
        out[int(row["blood_potency"])] = row
    return out, cite(t)


# --------------------------------------------------- rules that are not tables

# Core p.228, 'Effects of Temperament' and 'Tapping a Dyscrasia'. Prose, so
# there is no verified table to read; the `evidence` string is the phrase each
# summary paraphrases and `check_sources()` requires it to still be on p.228.
TEMPERAMENT_EFFECTS = {
    "Fleeting": {
        "effect": "No mechanical effect, except as a Thin-Blood Alchemy ingredient.",
        "evidence": "no immediate mechanical effect except as Thin-blood Alchemy ingredients",
    },
    "Intense": {
        "effect": ("One extra die on dice pools using a Discipline that "
                   "corresponds to the Resonance, until the next drink dilutes "
                   "it or Hunger reaches 5."),
        "evidence": "one additional die for dice pools involving a discipline",
    },
    "Acute": {
        "effect": ("The same extra die as Intense, plus a Dyscrasia — usually "
                   "tapped only by draining the vessel or feeding from them "
                   "across three nights."),
        "evidence": "provide the same Discipline bonus as an intense Resonance",
    },
    "Well-balanced": {
        "effect": "Negligible Resonance; no Discipline bonus.",
        "evidence": "Well-balanced, negligible Resonance",
    },
}
TEMPERAMENT_SOURCE = (CORE, 228)

# Where a predator type hunts, for the types whose printed description names a
# *kind of place*. Same shape as TEMPERAMENT_EFFECTS and for the same reason:
# this is prose with no table behind it, so each entry carries the phrase it
# paraphrases and `check_sources()` fails if that phrase leaves the page.
#
# **Six of sixteen. The gap is the finding, not an omission.** Most predator
# types describe a *method* rather than a location -- a Cleaver feeds on their
# own family, a Blood Leech on other vampires, a Pursuer on whoever will not be
# missed -- and none of those names a place a district could contain. Inventing
# a site preference for them would be exactly the plausible-looking assertion
# this phase exists to avoid, so they have no entry and fall back to Resonance.
#
# `terms` are matched against a Toolkit site's printed *name* only, as whole
# words. Matching the site's supporting-cast prose as well was tried and
# abandoned: a hundred short descriptions share enough ordinary English that a
# Siren linked to 61 of the 100 sites on words like "through" and "many". A
# term here is a word the book itself uses for a place, and the generator
# prints which word made the link so the Storyteller can overrule it.
PREDATOR_HUNTING_GROUNDS = {
    "Bagger": {
        "terms": ["hospital", "market"],
        "evidence": "Perhaps you still work the night shift at the hospital",
    },
    "Farmer": {
        "terms": ["animal"],
        "evidence": "You only feed from animals",
    },
    "Osiris": {
        "terms": ["church"],
        "evidence": "you run a cult, a church, or something similar",
    },
    "Graverobber": {
        "terms": ["church", "hospital", "morgue"],
        "evidence": "maintain connections to a church, hospital, or morgue",
    },
    "Grim Reaper": {
        # 'shelter' also matches Animal Shelter, which is wrong and is left
        # visible rather than special-cased: the generator names the linking
        # word, and a wrong link the Storyteller can see is better than a
        # hand-maintained exception list nothing checks.
        "terms": ["hospice", "shelter", "home"],
        "evidence": "You seek out hospice care facilities, assisted living homes and shelters",
    },
    "Trapdoor": {
        "terms": ["amusement park", "bath"],
        "evidence": "you may lurk in an amusement park dark ride or a steamy Turkish bath",
    },
}

# The Toolkit prints its own intensity roll for its hundred victims (p.8), and
# it is not the core book's: it has no 'well-balanced' band, because none of
# its victims are well-balanced. Both are in print, so the generator says which
# one it rolled on rather than quietly averaging them.
TOOLKIT_TEMPERAMENT = [(1, 6, "Fleeting"), (7, 9, "Intense"), (10, 10, "Acute")]
TOOLKIT_TEMPERAMENT_EVIDENCE = "1-6: Fleeting; 7-9: Intense"
TOOLKIT_SOURCE = ("Storyteller's Toolkit", 8)


_BOOK_SLUG = {
    "Vampire: The Masquerade 5th Edition": "vampire-the-masquerade-5th-edition",
    "Player's Guide": "player-s-guide",
}


def predator_hunting_grounds() -> dict[str, dict]:
    """Predator type -> the place terms its own entry prints, with a citation.

    The page comes from the predator type record rather than from a constant
    here, so a re-transcription that moves a type to another page moves this
    citation with it -- and `check_sources()` then re-reads the new page.
    """
    by_name = {p["name"]: p for p in predator_types()}
    out = {}
    for name, spec in PREDATOR_HUNTING_GROUNDS.items():
        pt = by_name.get(name)
        if pt is None:
            raise MissingData(
                f"{name!r} has printed hunting grounds recorded but is not a "
                "predator type; run phase-1-extraction/parse_chargen.py")
        book, page = pt["source"].rsplit(", p.", 1)
        out[name] = {**spec, "book": book.strip(), "page": int(page),
                     "citation": pt["source"]}
    return out


def roll_on(table_rows, die: int) -> str | None:
    for lo, hi, label in table_rows:
        if lo <= die <= hi:
            return label
    return None


# ------------------------------------------------------------- self-checking

def _page_text(book_slug: str, page: int) -> str:
    path = os.path.join(CORPUS, f"{book_slug}.chunks.jsonl")
    if not os.path.exists(path):
        return ""
    out = []
    for line in open(path, encoding="utf-8"):
        c = json.loads(line)
        if c["printed_page"] <= page <= c.get("printed_page_end", c["printed_page"]):
            out.append(c["text"])
    return " ".join(out)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def page_contains(book_slug: str, page: int, phrase: str) -> bool | None:
    """Is this phrase still printed on this page? None if the book is missing.

    The public form of the trick this module is built on: a rule written into
    code as a sentence stays honest only if something re-reads the page it came
    from. Punctuation and spacing are ignored, so de-hyphenation and column
    breaks do not produce false alarms.
    """
    hay = _norm(_page_text(book_slug, page))
    return _norm(phrase) in hay if hay else None


def check_sources() -> list[str]:
    """Every rule this module states must still be on the page it cites."""
    problems: list[str] = []

    for name, spec in TEMPERAMENT_EFFECTS.items():
        found = page_contains("vampire-the-masquerade-5th-edition",
                              TEMPERAMENT_SOURCE[1], spec["evidence"])
        if found is None:
            problems.append("core p.228 chunks not found; run chunk_book.py")
            break
        if not found:
            problems.append(
                f"{name}: {spec['evidence']!r} is no longer on "
                f"{TEMPERAMENT_SOURCE[0]} p.{TEMPERAMENT_SOURCE[1]}")

    if page_contains("storyteller-s-toolkit", TOOLKIT_SOURCE[1],
                     TOOLKIT_TEMPERAMENT_EVIDENCE) is False:
        problems.append(
            f"the Toolkit's intensity roll {TOOLKIT_TEMPERAMENT_EVIDENCE!r} is no "
            f"longer on p.{TOOLKIT_SOURCE[1]}")

    # The two Resonance vocabularies have to agree, or a victim's Resonance
    # cannot be looked up in the Discipline table at all. This is the check
    # that would catch `parse_toolkit` normalising to 'Melancholic' while the
    # verified table says 'Melancholy'.
    res, res_cite = resonance_disciplines()
    used = {r for v in victims() + sites() for r in v["resonance"]}
    for name in sorted(used - set(res)):
        problems.append(f"Resonance {name!r} is not in the table at {res_cite}")

    # Predator types grant Disciplines; those have to be Disciplines some clan
    # actually has, or the generator can hand out a power that does not exist.
    known = {d for ds in clan_disciplines().values() for d in ds}
    known |= {"Thin-Blood Alchemy"}
    for p in predator_types():
        for d in p.get("discipline", []):
            bare = re.sub(r"\s*\(.*?\)\s*", "", d).strip()
            if bare not in known:
                problems.append(f"predator type {p['name']}: {bare!r} is no clan's Discipline")

    # Each predator type's hunting ground is a paraphrase of one printed
    # sentence, so the sentence has to still be on the page the record cites.
    # This is the check that catches the mapping drifting away from the book --
    # without it, `PREDATOR_HUNTING_GROUNDS` is just an assertion in a dict.
    for name, spec in predator_hunting_grounds().items():
        slug = _BOOK_SLUG.get(spec["book"])
        if slug is None:
            problems.append(f"{name}: no chunk file known for book {spec['book']!r}")
            continue
        found = page_contains(slug, spec["page"], spec["evidence"])
        if found is None:
            problems.append(f"{spec['book']} p.{spec['page']} chunks not found; "
                            "run chunk_book.py")
        elif not found:
            problems.append(
                f"{name}: {spec['evidence']!r} is no longer on {spec['citation']}")

    # A coterie type's Domain traits are the three the core prints at p.196.
    # Anything else means the parse ran into neighbouring text -- the same
    # closed-set check parse_coteries makes, repeated here because Phase 3
    # reads the file rather than the parser.
    for c in coterie_types():
        for trait in c["domain"]:
            if trait not in ("chasse", "lien", "portillon"):
                problems.append(f"coterie type {c['name']}: {trait!r} is not a Domain trait")
        if c["needs_sect_standing"] and not c["requirements"]:
            problems.append(f"coterie type {c['name']}: needs sect standing but has no requirements")

    for lo, hi, _ in random_temperament_table()[0] + random_resonance_table()[0]:
        if not 1 <= lo <= hi <= 10:
            problems.append(f"random table range {lo}-{hi} is not a d10 range")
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

    problems = check_sources()
    counts = {
        "clans": len(clans()),
        "predator types": len(predator_types()),
        "coterie types": len(coterie_types()),
        "victims": len(victims()),
        "sites": len(sites()),
        "npc stat blocks": len(npcs()),
        "verified tables": len(_tables()),
    }
    print(" ".join(f"{k.replace(' ', '_')}={v}" for k, v in counts.items()),
          f"problems={len(problems)}")
    for p in problems:
        print(f"  ! {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
