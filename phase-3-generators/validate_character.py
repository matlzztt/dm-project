"""
Character legality: reports, never enforces.

Roadmap step 4. The distinction in the first line is the whole design. Only
about 70% of published NPCs' Discipline mentions are in-clan, because
out-of-clan Disciplines are legal and common -- so a validator that treats
"not in-clan" as an error is wrong about the rules, and would be wrong about
several hundred printed characters.

Findings therefore come in two severities:

  error   contradicts a rule that is printed and unambiguous -- a Humanity of
          12, a thin-blood with Blood Potency 2. If this fires on a published
          NPC, *this file is probably wrong*, and the finding is a bug report
          against itself.
  note    legal, and worth knowing. Out-of-clan Disciplines, an unknown clan,
          a Caitiff's free choice.

`--npcs` runs it over all 434 extracted NPC stat blocks, which is the point:
they are a test set that can fail rather than a rubber stamp. A validator with
no test set says only what its author believed.

Creation-time limits (the attribute spread, the skill distribution, two clan
Disciplines at 2 and 1) are checked **only** when `at_creation=True`. Published
NPCs are built with decades of experience on top of creation and do not satisfy
them; applying those checks to the 434 would produce hundreds of false errors,
which is the same mistake in a different place.

Run:
    python3 validate_character.py --npcs        # the test set, and a report
    python3 validate_character.py --json '{"clan": "Brujah", ...}'
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys

import v5data as D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

ERROR, NOTE = "error", "note"

CORE = "Vampire: The Masquerade 5th Edition (Core)"

# Blood Potency's range is read straight off the verified table at core p.216,
# whose rows are 0 through 10.
BLOOD_POTENCY_RANGE = (0, 10)

# Humanity's is not, and the check is why this is written the way it is. The
# obvious citation is the verified Humanity table at p.241 -- and that table
# prints rows for 9 down to 1 only. Humanity 0 and 10 are both real states and
# both described in prose elsewhere, so the bound is right and the citation was
# wrong. `check_bounds()` caught it on its first run.
HUMANITY_RANGE = (0, 10)
HUMANITY_EVIDENCE = [
    (236, "Humanity 10 vampires can appear human"),
    (241, "loses their last point of Humanity, from 1 to 0"),
]


def check_bounds() -> list[str]:
    """The two hardcoded ranges, against the pages they claim to come from."""
    problems = []
    rows, cite = D.blood_potency_rows()
    if (min(rows), max(rows)) != BLOOD_POTENCY_RANGE:
        problems.append(f"Blood Potency runs {min(rows)}-{max(rows)} at {cite}, "
                        f"not {BLOOD_POTENCY_RANGE}")
    for page, phrase in HUMANITY_EVIDENCE:
        if D.page_contains("vampire-the-masquerade-5th-edition", page, phrase) is False:
            problems.append(f"Humanity {HUMANITY_RANGE}: {phrase!r} is no longer "
                            f"on {CORE} p.{page}")
    return problems


def _max_discipline_level() -> int:
    """5, derived rather than asserted: it is the deepest level any extracted
    Discipline power has. If the corpus ever contains a level 6 power, this
    check should stop failing on it rather than be right by declaration."""
    try:
        powers = json.load(open(os.path.join(D.CORPUS, "powers.json"), encoding="utf-8"))
    except OSError:
        return 5
    return max((int(p["level"]) for p in powers if str(p.get("level", "")).isdigit()),
               default=5)


def finding(severity: str, code: str, message: str, rule: str = "") -> dict:
    return {"severity": severity, "code": code, "message": message, "rule": rule}


# ------------------------------------------------------------------ parsing

def parse_ratings(value: str) -> dict[str, tuple[int, int]]:
    """'Auspex 3, Blood Sorcery 4' -> {'Auspex': (3, 3), 'Blood Sorcery': (4, 4)}.

    Ranges are real and common: templates print 'Thin-Blood Alchemy 1-2' and
    'Blood Potency 1-3' because they describe a kind of character rather than
    one. A range is kept as a range so a check only fires when the *whole*
    range is illegal.
    """
    out: dict[str, tuple[int, int]] = {}
    # Parentheticals go first. Roughly a sixth of the blocks name the powers
    # taken -- 'Celerity 2 (Cat's Grace, Fleetness), Presence 1 (Awe)' -- and
    # the commas inside them split the value in the wrong places, which cost 17
    # records their Disciplines entirely. That showed up as a disagreement with
    # the 125 recorded in CLAUDE.md, which is the only reason it was noticed.
    value = re.sub(r"\([^)]*\)", "", value or "")
    # 'or' as well as 'and': the Blood Sigils templates offer a choice
    # ('Auspex or Celerity 2'), and reading that as one Discipline named
    # 'Auspex or Celerity' reports a Discipline that does not exist.
    for part in re.split(r"[,;]| and | or ", value):
        m = re.match(r"\s*([A-Za-z' \-]+?)\s+(\d+)\s*(?:[-–]\s*(\d+))?\s*$", part)
        if not m:
            continue
        lo = int(m.group(2))
        hi = int(m.group(3)) if m.group(3) else lo
        out[" ".join(m.group(1).split())] = (min(lo, hi), max(lo, hi))
    return out


def parse_number(value) -> tuple[int, int] | None:
    """'12th' -> (12, 12); '2+' -> (2, 10); 'Usually 2-4' -> (2, 4)."""
    if isinstance(value, int):
        return value, value
    m = re.search(r"(\d+)\s*(?:[-–]\s*(\d+)|(\+))?", str(value or ""))
    if not m:
        return None
    lo = int(m.group(1))
    if m.group(2):
        return min(lo, int(m.group(2))), max(lo, int(m.group(2)))
    if m.group(3):
        return lo, 10
    return lo, lo


def from_statblock(rec: dict) -> dict:
    """An extracted NPC stat block -> the character shape this file checks."""
    f = rec["fields"]
    clan = (f.get("clan") or "").strip()
    # 'Ventrue (Clan Bane: ...)' and 'Brujah antitribu' both happen; the clan
    # is the leading run of words, and anything trailing is reported as an
    # unknown clan rather than guessed at.
    clan = re.split(r"[,(;]| -- ", clan)[0].strip()
    # Purely orthographic: Chicago by Night prints 'The Ministry' where the
    # Player's Guide's clan chapter -- and so clans.json -- says 'Ministry'.
    # Nothing else is normalised. 'Caitiff?' and 'Unknown' are printed exactly
    # like that and are reported as unknown clans, which is what they are.
    clan = re.sub(r"^The\s+", "", clan)
    return {
        "name": rec["name"],
        "clan": clan,
        "disciplines": parse_ratings(f.get("disciplines", "")),
        "generation": parse_number(f.get("generation")),
        "blood_potency": parse_number(f.get("blood_potency")),
        "humanity": parse_number(f.get("humanity")),
        "source": f"{rec['book']}, p.{rec['printed_page']}",
    }


# --------------------------------------------------------------- the checks

def validate(char: dict, at_creation: bool = False) -> list[dict]:
    out: list[dict] = []
    clans = D.clan_disciplines()
    max_level = _max_discipline_level()
    all_disciplines = {d for ds in clans.values() for d in ds} | {"Thin-Blood Alchemy"}

    clan = (char.get("clan") or "").strip()
    match = next((c for c in clans if c.lower() == clan.lower()), None)
    if clan and not match:
        out.append(finding(NOTE, "unknown-clan",
                           f"{clan!r} is not one of the 16 extracted clans, so "
                           f"in-clan Disciplines cannot be checked",
                           "phase-1-extraction/out/clans.json"))
    elif not clan:
        out.append(finding(NOTE, "no-clan", "no clan given; nothing to check "
                                            "Disciplines against"))

    thin_blood = bool(match and match.lower().startswith("thin"))
    caitiff = bool(match and match.lower() == "caitiff")

    gen = char.get("generation")
    bp = char.get("blood_potency")
    hum = char.get("humanity")

    lo_h, hi_h = HUMANITY_RANGE
    if hum and not (lo_h <= hum[0] <= hi_h and lo_h <= hum[1] <= hi_h):
        out.append(finding(ERROR, "humanity-range",
                           f"Humanity {hum[0]}–{hum[1]} is outside "
                           f"{lo_h}–{hi_h}",
                           f"{CORE}, p.241"))
    lo_b, hi_b = BLOOD_POTENCY_RANGE
    if bp and not (lo_b <= bp[0] <= hi_b and lo_b <= bp[1] <= hi_b):
        out.append(finding(ERROR, "blood-potency-range",
                           f"Blood Potency {bp[0]}–{bp[1]} is outside "
                           f"{lo_b}–{hi_b}",
                           f"{CORE}, p.216"))

    # A note, and it started life as an error. Core p.215 says thin-bloods
    # 'can never increase their Blood Potency unless they diablerize their way
    # to 13th Generation or above', and the creation limits put a thin-blood at
    # generation 14-16 with Blood Potency 0 -- so a thin-blood at Blood Potency
    # 1 reads like a contradiction.
    #
    # Three published characters print exactly that: ELENA MATHERS (Chicago by
    # Night p.306, 14th generation, Blood Potency 1), MAGGIE RICHARDS (Let the
    # Streets Run Red p.245) and MARLENE DRAKE (Cults p.266). All three were
    # checked against the text layer of their printed pages, so this is what
    # the books say, not what extraction made of them. Two are at 13th
    # generation or better, which p.215 explicitly allows; one is not.
    #
    # The rule the validator is built on decides it: an error against a printed
    # character means this file is wrong. Demoted to a note, and the creation
    # limit is checked where it actually applies -- at creation.
    if thin_blood and bp and bp[0] >= 1:
        out.append(finding(NOTE, "thin-blood-blood-potency",
                           f"a thin-blood at Blood Potency {bp[0]}: creation "
                           f"puts thin-bloods at 0, and p.215 allows a rise "
                           f"only by diablerie to 13th generation or above. "
                           f"Three published NPCs print this anyway.",
                           f"{CORE}, p.215"))
    elif gen and bp and gen[0] >= 14 and bp[0] >= 1:
        out.append(finding(NOTE, "thin-blood-blood-potency",
                           f"{gen[0]}th generation at Blood Potency {bp[0]}: "
                           f"14th generation and higher is thin-blood territory, "
                           f"where Blood Potency 0 is the printed default",
                           f"{CORE}, p.215"))

    if caitiff and char.get("disciplines"):
        out.append(finding(NOTE, "caitiff-discipline",
                           f"a Caitiff may take any Disciplines; "
                           f"{', '.join(sorted(char['disciplines']))} are all "
                           f"legal for one", f"{CORE}, p.107"))

    for name, (lo, hi) in (char.get("disciplines") or {}).items():
        if hi > max_level or lo < 1:
            out.append(finding(ERROR, "discipline-rating",
                               f"{name} {lo}–{hi}: Disciplines run 1–{max_level}",
                               "phase-1-extraction/out/powers.json"))
        if name not in all_disciplines:
            out.append(finding(NOTE, "unknown-discipline",
                               f"{name!r} is not one of the {len(all_disciplines)} "
                               f"Disciplines any clan has",
                               "phase-1-extraction/out/clans.json"))
            continue
        if thin_blood and name != "Thin-Blood Alchemy":
            out.append(finding(NOTE, "thin-blood-discipline",
                               f"a thin-blood with {name}: thin-bloods have no "
                               f"in-clan Disciplines, though the Thin-Blood "
                               f"Alchemy Merit and rare cases exist",
                               "Player's Guide, p.62"))
        elif caitiff:
            pass          # reported once above, not once per Discipline
        elif match and name not in clans[match]:
            out.append(finding(NOTE, "out-of-clan-discipline",
                               f"{name} is out of clan for a {match} "
                               f"(in-clan: {', '.join(clans[match])}). Legal and "
                               f"common — about 70% of published NPCs' "
                               f"Discipline mentions are in-clan.",
                               f"{CORE}, p.215"))

    if at_creation:
        out += _creation_checks(char, match, clans)
    return out


def _creation_checks(char: dict, clan: str | None, clans: dict) -> list[dict]:
    """The limits that apply to a character being *made*, not one in print."""
    out: list[dict] = []
    limits = D.creation_limits()
    src = limits.get("source", "Player's Guide, p.62")

    attrs = char.get("attributes") or {}
    if attrs:
        want = {int(k): v for k, v in limits["attribute_spread"].items()}
        got: dict[int, int] = {}
        for v in attrs.values():
            got[v] = got.get(v, 0) + 1
        if got != want:
            out.append(finding(ERROR, "attribute-spread",
                               f"attributes are {dict(sorted(got.items(), reverse=True))}, "
                               f"the creation spread is "
                               f"{dict(sorted(want.items(), reverse=True))}", src))

    skills = char.get("skills") or {}
    if skills:
        got = {}
        for v in skills.values():
            if v:
                got[v] = got.get(v, 0) + 1
        options = {k: {int(a): b for a, b in v.items()}
                   for k, v in limits["skill_distributions"].items()}
        if not any(got == want for want in options.values()):
            out.append(finding(ERROR, "skill-distribution",
                               f"skills are {dict(sorted(got.items(), reverse=True))}, "
                               f"which is none of the three printed spreads "
                               f"({', '.join(options)})", src))

    # The dots the player bought, not the total. A predator type grants a free
    # Discipline dot which is routinely out of clan -- an Alleycat Nosferatu
    # takes Celerity or Potence, neither of them in-clan -- so checking the
    # total against the creation limits would call a legal character illegal
    # roughly half the time. A caller that has no such split passes the total,
    # which is right for a character built without a predator type.
    disc = char.get("starting_disciplines")
    if disc is None:
        disc = char.get("disciplines") or {}
    dots = sorted((hi for _lo, hi in disc.values()), reverse=True)
    if clan == "Thin-blood":
        # Thin-bloods are the exception the summary sheet spells out: 'no
        # intrinsic Disciplines; one dot of Thin-Blood Alchemy if the character
        # takes the Thin-Blood Alchemist Merit'. Checking them against the 2+1
        # rule called every generated thin-blood illegal -- 61 errors in a
        # 300-character run, which is how this was found.
        # Discipline Affinity is the printed exception, and this check was
        # written before the thin-blood Merits were transcribed, so it did not
        # know about it: the Merit grants "a dot in this Discipline" and lets
        # the holder "learn and retain additional dots in it through experience
        # expenditures, as if you were a normal vampire" (core p.184). A
        # thin-blood holding it legally has one Discipline that is not
        # Thin-Blood Alchemy. Second time the test set has corrected this rule.
        affinity = "Discipline Affinity" in (char.get("thin_blood_merits") or [])
        stray = [d for d in disc if d != "Thin-Blood Alchemy"]
        if stray and affinity and len(stray) == 1 and disc.get(stray[0], (0, 0))[1] <= 1:
            stray = []
        if stray:
            out.append(finding(ERROR, "thin-blood-discipline-at-creation",
                               f"a thin-blood created with {', '.join(stray)}: "
                               f"thin-bloods have no Disciplines but Thin-Blood "
                               f"Alchemy, and that only with the Merit", src))
        else:
            # One dot per granting Merit and no more. Thin-Blood Alchemist
            # grants a dot of Alchemy; Discipline Affinity grants a dot of
            # something else. Holding both is legal and gives [1, 1], which
            # the previous form of this check rejected because it was written
            # when Alchemy was the only dot a thin-blood could have.
            allowed = 1 + (1 if affinity else 0)
            if len(dots) > allowed or any(d > 1 for d in dots):
                out.append(finding(ERROR, "discipline-dots",
                                   f"a thin-blood with Disciplines {dots}: "
                                   f"each granting Merit gives exactly one dot",
                                   src))
    elif dots and dots != [2, 1]:
        out.append(finding(ERROR, "discipline-dots",
                           f"starting Disciplines are {dots}: a new character "
                           f"takes two dots in one and one in another", src))
    if clan and clan not in ("Caitiff", "Thin-blood") and disc:
        outside = [d for d in disc if d not in clans.get(clan, [])]
        if outside:
            out.append(finding(ERROR, "out-of-clan-at-creation",
                               f"{', '.join(outside)} at character creation: the "
                               f"starting dots must be in-clan "
                               f"({', '.join(clans.get(clan, []))})", src))

    bp = char.get("blood_potency")
    if clan == "Thin-blood" and bp and bp[0] >= 1:
        out.append(finding(ERROR, "thin-blood-blood-potency-at-creation",
                           f"a thin-blood created at Blood Potency {bp[0]}: the "
                           f"summary sheet puts thin-blood childer at 0", src))

    pt = char.get("predator_type")
    if pt:
        known = {p["name"].lower() for p in D.predator_types()}
        if pt.lower() not in known:
            out.append(finding(ERROR, "unknown-predator-type",
                               f"{pt!r} is not one of the 16 predator types",
                               "phase-1-extraction/out/predator_types.json"))
    return out


# ---------------------------------------------------------------- self-test

# Characters that are illegal in one specific way each, with the code that has
# to fire. This exists because the interesting number this file produces is
# *zero errors over 434 published NPCs*, and a zero is only worth reading if
# the check could have returned something else. Without this, an error path
# that silently stopped working would look exactly like a clean corpus.
ILLEGAL = [
    ("Humanity above the scale",
     {"clan": "Brujah", "humanity": 12}, "humanity-range", False),
    ("Blood Potency above the table",
     {"clan": "Ventrue", "blood_potency": 11}, "blood-potency-range", False),
    ("a Discipline above level 5",
     {"clan": "Tremere", "disciplines": {"Blood Sorcery": 7}},
     "discipline-rating", False),
    ("a Discipline no clan has",
     {"clan": "Nosferatu", "disciplines": {"Necromancy": 2}},
     "unknown-discipline", False),
    ("a clan that does not exist",
     {"clan": "Baali"}, "unknown-clan", False),
    ("out-of-clan starting Disciplines",
     {"clan": "Brujah", "disciplines": {"Auspex": 2, "Dominate": 1},
      "predator_type": "Alleycat"}, "out-of-clan-at-creation", True),
    ("starting Discipline dots that are not 2 and 1",
     {"clan": "Brujah", "disciplines": {"Potence": 3, "Celerity": 3},
      "predator_type": "Alleycat"}, "discipline-dots", True),
    ("an attribute spread that is not the printed one",
     {"clan": "Brujah", "attributes": {f"A{i}": 3 for i in range(9)}},
     "attribute-spread", True),
    ("a predator type that is not one of the sixteen",
     {"clan": "Brujah", "predator_type": "Wallflower"},
     "unknown-predator-type", True),
    ("a thin-blood created with Blood Potency",
     {"clan": "Thin-blood", "blood_potency": 2},
     "thin-blood-blood-potency-at-creation", True),
    ("a thin-blood created with a Discipline",
     {"clan": "Thin-blood", "disciplines": {"Auspex": 1}},
     "thin-blood-discipline-at-creation", True),
]


def self_test() -> list[str]:
    """Every error check, shown to fire on a character that breaks it."""
    failures = []
    for label, char, code, at_creation in ILLEGAL:
        c = dict(char)
        if "disciplines" in c:
            c["disciplines"] = {k: (v, v) for k, v in c["disciplines"].items()}
        for k in ("humanity", "blood_potency", "generation"):
            if k in c:
                c[k] = (c[k], c[k])
        codes = [f["code"] for f in validate(c, at_creation=at_creation)]
        if code not in codes:
            failures.append(f"{label}: expected {code!r}, got {codes or 'nothing'}")
    return failures


# --------------------------------------------------------------- the test set

def run_npcs() -> tuple[list[dict], list[str]]:
    rows = []
    for rec in D.npcs():
        char = from_statblock(rec)
        # Nothing to check: no clan, no Disciplines, no numbers.
        if not any((char["clan"], char["disciplines"], char["generation"],
                    char["blood_potency"], char["humanity"])):
            continue
        rows.append({"char": char, "findings": validate(char)})
    return rows, check_bounds()


def report(rows: list[dict]) -> str:
    from collections import Counter
    errors = [r for r in rows if any(f["severity"] == ERROR for f in r["findings"])]
    codes = Counter(f["code"] for r in rows for f in r["findings"])
    checkable = [r for r in rows if r["char"]["clan"] and r["char"]["disciplines"]]

    # Two populations, and they give different answers. A Caitiff has no clan
    # Disciplines at all, so calling their Auspex 'out of clan' is a category
    # error rather than a statistic -- but counting it that way is where the
    # 69% recorded in CLAUDE.md comes from. Both are reported, because the
    # difference between them is the whole point: 69% is 'how often a
    # Discipline mention is in-clan', 76% is 'how often it is in-clan among
    # vampires who have in-clan Disciplines'.
    in_clan = out_clan = clanless = clanless_in = 0
    clans = D.clan_disciplines()
    for r in checkable:
        c = next((c for c in clans if c.lower() == r["char"]["clan"].lower()), None)
        if not c:
            continue
        for d in r["char"]["disciplines"]:
            if c in ("Caitiff", "Thin-blood"):
                clanless += 1
                clanless_in += d in clans[c]
            elif d in clans[c]:
                in_clan += 1
            else:
                out_clan += 1
    rate = 100 * in_clan / (in_clan + out_clan) if in_clan + out_clan else 0
    total = in_clan + out_clan + clanless
    naive = 100 * (in_clan + clanless_in) / total if total else 0

    lines = [
        "# Character legality — the published NPCs as a test set", "",
        f"`{len(rows)}` extracted NPC stat blocks carry something checkable "
        f"(a clan, Disciplines, a generation, a Blood Potency or a Humanity). "
        f"`{len(checkable)}` name both a clan and Disciplines, which is what it "
        f"takes to check in-clan legality at all.", "",
        "**The validator reports; it never enforces.** An `error` claims a "
        "printed rule is contradicted, so an error against a published "
        "character is a bug in this file until shown otherwise. A `note` is "
        "legal and worth knowing.", "",
        f"| | |", "|---|---|",
        f"| Records checked | {len(rows)} |",
        f"| Records with an error | **{len(errors)}** |",
        f"| Discipline mentions in-clan, clanned NPCs only | {in_clan}/"
        f"{in_clan + out_clan} ({rate:.0f}%) |",
        f"| ...counting Caitiff and thin-bloods too | {in_clan + clanless_in}/"
        f"{total} ({naive:.0f}%) |", "",
        "The second row is the 69% this project has quoted since the clan work. "
        "It counts a Caitiff's Disciplines as out-of-clan, which is a category "
        "error rather than a statistic — a Caitiff has no clan Disciplines to "
        "be out of. The first row is the rate among vampires the question "
        "applies to. Both are correct about different populations; neither is "
        "an argument for enforcing anything.", "",
        "## Findings by code", "", "| Code | Severity | Count |", "|---|---|---|",
    ]
    sev = {f["code"]: f["severity"] for r in rows for f in r["findings"]}
    for code, n in codes.most_common():
        lines.append(f"| `{code}` | {sev[code]} | {n} |")

    unknown = sorted({f["message"].split("'")[1] for r in rows for f in r["findings"]
                      if f["code"] in ("unknown-clan", "unknown-discipline")})
    lines += ["", "## Names the books print that the records do not have", "",
              "Not errors — these are the printed strings, and each one is a "
              "place where a book's stat block and the clan chapter disagree "
              "about vocabulary, or where the book itself is unsure.", "",
              "| Printed | |", "|---|---|"]
    for name in unknown:
        who = next(r["char"]["name"] for r in rows for f in r["findings"]
                   if f["code"].startswith("unknown") and f"'{name}'" in f["message"])
        lines.append(f"| `{name}` | first seen on {who} |")

    failures = self_test()
    lines += ["", "## Could this have come out badly?", "",
              f"`{len(ILLEGAL)}` deliberately illegal characters — one per error "
              f"check — are run through `validate()` on every report, and "
              f"`{len(failures)}` of the checks failed to fire. Without that, an "
              f"error path that quietly stopped working would look exactly like "
              f"a clean corpus. Run it alone with `--self-test`.", ""]
    lines += [f"- **not firing**: {f}" for f in failures]

    lines += ["", "## Every error, in full", ""]
    if not errors:
        lines.append("- none")
    for r in errors:
        for f in r["findings"]:
            if f["severity"] == ERROR:
                lines.append(f"- **{r['char']['name']}** ({r['char']['source']}): "
                             f"{f['message']}  \n  rule: {f['rule']}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    # Windows defaults this process's stdout to the ANSI code page, so an em
    # dash goes out as cp1252 0x97 and any UTF-8 consumer -- terminal, pipe,
    # editor -- renders it as a replacement character. The text here is full of
    # em dashes, bullets and curly quotes because the books are, so say UTF-8
    # explicitly rather than letting the locale decide.
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--npcs", action="store_true",
                    help="validate every extracted NPC and write the report")
    ap.add_argument("--json", help="a character as JSON, or - for stdin")
    ap.add_argument("--at-creation", action="store_true",
                    help="also apply the character-creation limits")
    ap.add_argument("--self-test", action="store_true",
                    help="show each error check firing on a character that breaks it")
    args = ap.parse_args(argv)

    if args.self_test:
        failures = self_test()
        print(f"error checks exercised={len(ILLEGAL)} not_firing={len(failures)}")
        for f in failures:
            print(f"  ! {f}")
        return 1 if failures else 0

    if args.json:
        raw = sys.stdin.read() if args.json == "-" else args.json
        char = json.loads(raw)
        if "disciplines" in char and isinstance(char["disciplines"], dict):
            char["disciplines"] = {k: (v, v) if isinstance(v, int) else tuple(v)
                                   for k, v in char["disciplines"].items()}
        for k in ("generation", "blood_potency", "humanity"):
            if k in char and not isinstance(char[k], (list, tuple)):
                char[k] = parse_number(char[k])
        findings = validate(char, at_creation=args.at_creation)
        print(json.dumps(findings, indent=2, ensure_ascii=False))
        return 1 if any(f["severity"] == ERROR for f in findings) else 0

    if not args.npcs:
        ap.print_help()
        return 2

    rows, bounds = run_npcs()
    for b in bounds:
        print(f"  ! {b}")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "validation_report.md"), "w", encoding="utf-8") as fh:
        fh.write(report(rows))
    errors = sum(1 for r in rows if any(f["severity"] == ERROR for f in r["findings"]))
    notes = sum(1 for r in rows for f in r["findings"] if f["severity"] == NOTE)
    print(f"checked={len(rows)} with_errors={errors} notes={notes}")
    for r in rows:
        for f in r["findings"]:
            if f["severity"] == ERROR:
                print(f"  ! {r['char']['name']} ({r['char']['source']}): {f['message']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
