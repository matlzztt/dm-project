"""
A street coterie: thin-bloods, Caitiff and neonates, with a web between them.

Roadmap step 5, written against the chronicle actually being run — street
level, unsired or barely sired, no sect contact, nobody important. So this
generates nothing above Blood Potency 1 and no Discipline above two dots, which
is not a restriction it has to impose: those *are* the creation limits, and a
character built to them is exactly what the brief asks for.

Three things it does that a name-and-clan roller does not:

**It obeys the printed limits and then checks itself.** Attributes come out of
the verified spread, Disciplines are two in-clan dots plus one, the predator
type's Discipline dot is free and may be out of clan. Every character is then
run through `validate_character.validate(..., at_creation=True)` and any
finding is printed with the character. A generator that grades its own homework
is worth having only if the marker was written to fail it.

**It draws from the books rather than from me.** Touchstones are Toolkit
victims; feeding grounds are Toolkit sites with their printed modifiers;
Ambitions and Convictions are lifted from published NPC stat blocks, with the
page they came from. Where something is invented it is the *relationships*, and
those are labelled as prompts rather than dressed up as rules.

**It connects them.** The brief is *The Wire*: every piece connected, everyone
replaceable. Each member owes, watches or feeds off another, so the crew is a
graph rather than four sheets in a stack.

What it does not do: skills. There is no hand-verified list of V5's Skills in
the corpus — `character_creation.md` records the three distributions but not
the 27 Skills they distribute over — and inventing the list to fill in a
character sheet is exactly the kind of plausible-looking wrong output this
project exists to avoid. The predator type's Skill specialties are printed
instead, which is what the books actually specify.

Run:
    python3 coterie.py                       # four of them
    python3 coterie.py --size 3 --seed 12
    python3 coterie.py --thin-bloods 2       # how many are Duskborn
    python3 coterie.py --check 200           # generate 200 and validate every one
    python3 coterie.py --json
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter

import v5data as D
import validate_character as VC

# The three shapes of character this chronicle uses, drawn from the age
# categories in `character_creation.json` rather than chosen here. Anything
# older is deliberately absent: an ancilla has Blood Potency 2 and 35 points of
# experience, and the brief has no elders in it.
KINDS = ("thin-blood", "caitiff", "neonate")


def age_category(kind: str) -> str:
    return "childer (thin-blood)" if kind == "thin-blood" else "neonate"


def predator_allowed(pt: dict, clan: str, blood_potency: int) -> tuple[bool, str]:
    """Read the printed restriction, and refuse what it cannot read.

    `restrictions` is a sentence, not a field ('Ventrue may not pick this
    Predator type; cannot be picked at Blood Potency 3 or higher'). Two
    patterns cover both restrictions currently in the data. Anything else is
    treated as a reason to skip the type and is reported, rather than assumed
    harmless -- a restriction this cannot parse is one it would otherwise
    silently break.
    """
    text = (pt.get("restrictions") or "").strip()
    if not text:
        return True, ""
    for clause in re.split(r"[;.]", text):
        clause = clause.strip()
        if not clause:
            continue
        m = re.match(r"^([A-Z][A-Za-z' -]+?) may not pick", clause)
        if m:
            if m.group(1).lower() == clan.lower():
                return False, f"{clan} may not pick {pt['name']}"
            continue
        m = re.match(r"^cannot be picked at Blood Potency (\d+) or higher", clause)
        if m:
            if blood_potency >= int(m.group(1)):
                return False, f"Blood Potency {blood_potency} is too high for {pt['name']}"
            continue
        return False, f"unparsed restriction on {pt['name']}: {clause!r}"
    return True, ""


def pick_predator(rng: random.Random, clan: str, blood_potency: int,
                  kind: str) -> tuple[dict, list[str]]:
    notes: list[str] = []
    pool = []
    for pt in D.predator_types():
        ok, why = predator_allowed(pt, clan, blood_potency)
        if not ok:
            if why.startswith("unparsed"):
                notes.append(why)
            continue
        # Blood Leech's printed advantage is 'Blood Potency +1', and a
        # thin-blood sits at 0 by definition. Rather than generate the
        # contradiction and let the validator catch it, it is excluded here
        # with the reason stated -- the validator is the check, not the design.
        if kind == "thin-blood" and "Blood Potency" in (pt.get("advantages") or ""):
            continue
        pool.append(pt)
    return rng.choice(pool), notes


def discipline_options(pt: dict, clan: str) -> list[str]:
    """The predator type's Discipline dot, minus options this clan cannot take."""
    out = []
    for option in pt.get("discipline", []):
        m = re.match(r"^(.*?)\s*\((.*?)\s+only\)$", option)
        if m:
            if m.group(2).lower() != clan.lower():
                continue
            out.append(m.group(1).strip())
        else:
            out.append(option.strip())
    return out


def skills(rng: random.Random) -> tuple[dict[str, int], str]:
    """Spread a printed distribution over the 27 printed Skills.

    This was the one thing `coterie.py` could not do, and the blocker was data
    rather than code: the corpus had the three dot distributions and not the
    Skills they distribute over, so filling a sheet meant inventing the list.
    Both halves are now transcribed and cross-checked, so neither is invented
    here -- the distribution is read from `character_creation.json` and the
    names from `skills.json`.
    """
    limits = D.creation_limits()
    label = rng.choice(sorted(limits["skill_distributions"]))
    dist = limits["skill_distributions"][label]

    names = [n for group in D.skill_names().values() for n in group]
    rng.shuffle(names)
    out: dict[str, int] = {}
    i = 0
    for dots, count in sorted(((int(d), c) for d, c in dist.items()), reverse=True):
        for _ in range(count):
            if i < len(names):
                out[names[i]] = dots
                i += 1
    return out, label


def thin_blood_traits(rng: random.Random) -> tuple[list[dict], list[dict]]:
    """Between one and three Merits and an equal number of Flaws.

    The count is the printed rule; the exclusions are printed too, and are
    obeyed rather than checked afterwards -- Dead Flesh and Lifelike cannot be
    held together, and a generator that produces the pair and lets a validator
    complain has produced a character nobody can play.
    """
    limits = D.creation_limits()
    lo, hi = limits["thin_blood_merits"]
    n = rng.randint(lo, hi)

    pool = D.thin_blood_traits()
    merits = [t for t in pool if t["type"] == "merit"]
    flaws = [t for t in pool if t["type"] == "flaw"]

    def draw(source: list[dict], count: int, taken: list[dict]) -> list[dict]:
        chosen: list[dict] = []
        banned = {t.get("excludes") for t in taken if t.get("excludes")}
        for cand in rng.sample(source, len(source)):
            if len(chosen) == count:
                break
            if cand["name"] in banned:
                continue
            if cand.get("excludes") in {c["name"] for c in chosen + taken}:
                continue
            chosen.append(cand)
            if cand.get("excludes"):
                banned.add(cand["excludes"])
        return chosen

    got_flaws = draw(flaws, n, [])
    got_merits = draw(merits, n, got_flaws)
    return got_merits, got_flaws


def attributes(rng: random.Random) -> dict[str, int]:
    limits = D.creation_limits()
    names = [n for group in limits["attributes"].values() for n in group]
    dots = [int(v) for v, count in limits["attribute_spread"].items()
            for _ in range(count)]
    rng.shuffle(names)
    return dict(zip(names, dots))


# The chronicle's characters are unsired or barely sired and ideally do not
# know the sects exist, so a borrowed Ambition like 'Launch a devastating
# attack that humiliates the Camarilla' is off-brief however well-cited it is.
# Filtering is on by default and `--allow-sect` turns it off; the filter is a
# word list rather than a judgement, so it is easy to see what it drops.
# Plurals matter, and the missing `s?` was a real hole: `\banarch\b` does not
# match 'Anarchs', so 'Forge a permanent place for the Anarchs in Chicago' was
# passing a filter written to stop exactly that. Found by printing what the
# filter kept rather than by trusting that it worked.
SECT_WORDS = re.compile(
    r"\b(camarilla|anarchs?|sabbat|princes?|primogen|sheriffs?|barons?|"
    r"justicars?|archons?|elders?|methuselahs?|antediluvians?|"
    r"inner circle|courts?)\b", re.I)

# Naming a sect is the obvious tell. The one that slipped past it is *scale*:
# 'See a permanent temple of Set established in Kharkiv' and 'Work to unite all
# Kindred' name no sect and are still an elder's goals, which a nobody living
# behind a bus station does not hold.
#
# This deliberately does not filter every mention of an institution. 'Be my own
# man outside the Nosferatu's grasp' names a clan and is exactly the right
# scale, because its subject is getting out from under one rather than running
# one. What is filtered is the verb: founding, uniting, ruling, deciding for
# everybody.
#
# A bare `establish\w*` was the first attempt and it was too greedy: it threw
# away 'To establish a place for herself in society', which is precisely the
# right size of goal. The verb only signals scale when its object is an
# institution, so the object is required.
# Two tests rather than one regex, because the two orders a sentence can put
# them in defeated a single pattern: 'establish a temple' is verb-then-noun and
# 'a permanent temple of Set established' is noun-then-verb, and requiring
# either order in one expression is unreadable and was wrong once already.
GRAND_SCALE = re.compile(
    r"\b(unite|uniting|all kindred|final decider|praxis|throne|reign|"
    r"dynasty|seat of|take over the|entire city)\b", re.I)
INSTITUTION = re.compile(r"\b(temple|cult|coven|dynasty|domain|chantry)\b", re.I)
BUILDING = re.compile(r"\b(establish\w*|found\w*|build\w*|rebuild\w*|restore\w*)\b", re.I)


def grand_scale(text: str) -> bool:
    """Is this an elder's goal rather than a nobody's?"""
    if GRAND_SCALE.search(text):
        return True
    return bool(INSTITUTION.search(text) and BUILDING.search(text))


def borrow(rng: random.Random, field: str, pool: list[dict],
           sect_free: bool = True, used: set | None = None) -> tuple[str, str]:
    """A published NPC's Ambition or Conviction, with the page it is printed on.

    Better than anything this file could write, and checkable: it is V5's own
    voice, and the citation says whose.
    """
    # 'None' is a value some stat blocks print for Convictions, and it makes a
    # useless character sheet line. Anything under four words is either that or
    # a fragment the extractor cut, so it is skipped rather than shown.
    candidates = [r for r in pool if len((r["fields"].get(field) or "").split()) >= 4]
    if sect_free:
        candidates = [r for r in candidates
                      if not SECT_WORDS.search(r["fields"][field])
                      and not grand_scale(r["fields"][field])]
    # `used` lets a caller building several characters at once avoid handing
    # two of them the same ambition, which reads as a bug even though each
    # line on its own is fine.
    if used:
        fresh = [r for r in candidates
                 if " ".join(r["fields"][field].split()) not in used]
        candidates = fresh or candidates
    r = rng.choice(candidates)
    value = " ".join(r["fields"][field].split())
    return value.rstrip("."), f"after {r['name'].title()}, {r['book']}, p.{r['printed_page']}"


def character(rng: random.Random, kind: str, npc_pool: list[dict],
              sect_free: bool = True, used: set | None = None) -> dict:
    limits = D.creation_limits()
    age = limits["age_categories"][age_category(kind)]
    clans = D.clan_disciplines()

    if kind == "thin-blood":
        clan = "Thin-blood"
    elif kind == "caitiff":
        clan = "Caitiff"
    else:
        clan = rng.choice([c for c in clans if c not in ("Caitiff", "Thin-blood")])

    generation = rng.choice(age["generation"])
    blood_potency = age["blood_potency"]

    # Starting Disciplines: two dots in one, one in another. Caitiff choose
    # from everything, which is the whole of their clan entry; thin-bloods have
    # none, and take Thin-Blood Alchemy only with the Merit.
    starting: dict[str, int] = {}
    if kind == "caitiff":
        options = sorted({d for ds in clans.values() for d in ds
                          if d != "Thin-Blood Alchemy"})
    else:
        options = list(clans.get(clan, []))
    # Which thin-blood Merits and Flaws this character holds is decided before
    # the Disciplines, because two of the Merits grant one. This replaces a
    # coin flip -- `alchemist = rng.random() < 0.5` -- with the printed rule:
    # a thin-blood has Thin-Blood Alchemy exactly when they took the Merit
    # that grants it (core p.184), and Discipline Affinity likewise grants a
    # dot in a Discipline of choice. Both were invented or absent before the
    # Merit list was transcribed.
    tb_merits, tb_flaws = (thin_blood_traits(rng) if kind == "thin-blood"
                           else ([], []))
    held = {t["name"] for t in tb_merits}
    alchemist = "Thin-blood Alchemist" in held
    if kind == "thin-blood":
        if alchemist:
            starting["Thin-Blood Alchemy"] = 1
        if "Discipline Affinity" in held:
            affinity = rng.choice(sorted(
                {d for ds in clans.values() for d in ds
                 if d != "Thin-Blood Alchemy"}))
            starting[affinity] = starting.get(affinity, 0) + 1
    elif len(options) >= 2:
        two, one = rng.sample(options, 2)
        starting = {two: 2, one: 1}

    pt, notes = pick_predator(rng, clan, blood_potency, kind)
    granted = discipline_options(pt, clan)
    disciplines = dict(starting)
    predator_dot = ""
    if kind == "thin-blood":
        # A thin-blood takes a predator type -- how they feed is the whole
        # point of one -- but not its Discipline dot: thin-bloods have no
        # Disciplines beyond Thin-Blood Alchemy. Granting it produced legal
        # -looking characters with Auspex 1, which the validator called out.
        granted = []
    if granted:
        predator_dot = rng.choice(granted)
        disciplines[predator_dot] = disciplines.get(predator_dot, 0) + 1

    victim = rng.choice(D.victims())
    site = rng.choice([s for s in D.sites() if s["resonance"]])
    ambition, ambition_src = borrow(rng, "ambition", npc_pool, sect_free, used)
    conviction, conviction_src = borrow(rng, "convictions", npc_pool, sect_free, used)
    if used is not None:
        used.update({ambition, conviction})

    skill_dots, skill_spread = skills(rng)

    char = {
        "street_name": victim_name(rng),
        "skills": skill_dots,
        "skill_spread": skill_spread,
        "thin_blood_merits": [t["name"] for t in tb_merits],
        "thin_blood_flaws": [t["name"] for t in tb_flaws],
        "kind": kind,
        "clan": clan,
        "generation": generation,
        "blood_potency": blood_potency,
        "humanity": limits["humanity_base"] + (pt.get("humanity") or 0),
        "attributes": attributes(rng),
        "starting_disciplines": starting,
        "disciplines": disciplines,
        "predator_type": pt["name"],
        "predator_discipline": predator_dot,
        "predator_specialty": rng.choice(pt.get("specialty", [""])),
        "predator_advantages": pt.get("advantages", ""),
        "predator_source": pt.get("source", ""),
        "thin_blood_alchemist": alchemist,
        "touchstone": victim,
        "feeding_ground": site,
        "ambition": ambition,
        "ambition_source": ambition_src,
        "conviction": conviction,
        "conviction_source": conviction_src,
        "notes": notes,
    }
    char["findings"] = VC.validate(_for_validation(char), at_creation=True)
    return char


def _for_validation(char: dict) -> dict:
    """The character in the shape the validator checks.

    `starting_disciplines` is passed separately because the creation limits
    apply to the three dots the player buys, not to the free dot the predator
    type grants -- and that free dot is routinely out of clan (an Alleycat
    Nosferatu takes Celerity or Potence, neither of them Nosferatu). Handing
    the validator the total would make it call every second legal character
    illegal.
    """
    out = dict(char)
    out["disciplines"] = {k: (v, v) for k, v in char["disciplines"].items()}
    out["starting_disciplines"] = {k: (v, v) for k, v in char["starting_disciplines"].items()}
    for k in ("generation", "blood_potency", "humanity"):
        out[k] = (char[k], char[k])
    return out


# Street names, assembled from the Toolkit's own victim names so the crew reads
# like the city it is drawn from rather than like a fantasy name generator.
def victim_name(rng: random.Random) -> str:
    a, b = rng.sample(D.victims(), 2)
    first = rng.choice(a["names"]).split()[0]
    last = rng.choice(b["names"]).split()[-1]
    return f"{first} {last}"


# The connections. These are prompts, not mechanics: every one of them consumes
# real drawn data (a Touchstone's name, a site, a predator type) but the
# obligation itself is invented, and the render says so.
TIES = [
    "{a} owes {b} for the night the {a_pred} went wrong at {a_site}.",
    "{b} hunts {a}'s feeding ground, {a_site}, when the herd there is thin.",
    "{a}'s Touchstone, {a_touch}, works where {b} feeds — {b_site}.",
    "{b} knows what {a} did to {a_touch}, and has not said so.",
    "{a} fences through {b}, who has never explained where the money goes.",
    "{b} sired nobody, but {a} believes otherwise and is waiting to be told.",
    "{a} and {b} both feed on the same kind of prey; there is not enough of it.",
]


def tie(rng: random.Random, a: dict, b: dict) -> str:
    return rng.choice(TIES).format(
        a=a["street_name"], b=b["street_name"],
        a_pred=a["predator_type"].lower(),
        a_site=a["feeding_ground"]["name"], b_site=b["feeding_ground"]["name"],
        a_touch=a["touchstone"]["names"][0])


def coterie(rng: random.Random, size: int = 4, thin_bloods: int | None = None,
            sect_free: bool = True) -> dict:
    npc_pool = D.npcs()
    if thin_bloods is None:
        # Street level: mostly Duskborn and Caitiff, because that is who has
        # nobody. Not a rule, a default, and `--thin-bloods` overrides it.
        kinds = [rng.choices(KINDS, weights=(4, 3, 3))[0] for _ in range(size)]
    else:
        thin_bloods = max(0, min(size, thin_bloods))
        kinds = ["thin-blood"] * thin_bloods
        kinds += [rng.choice(("caitiff", "neonate")) for _ in range(size - thin_bloods)]
        rng.shuffle(kinds)

    members = [character(rng, k, npc_pool, sect_free) for k in kinds]
    ties = []
    for i, a in enumerate(members):
        b = members[(i + 1) % len(members)]
        if a is not b:
            ties.append(tie(rng, a, b))
    return {"members": members, "ties": ties,
            "type": coterie_type(rng, members, sect_free)}


def coterie_type(rng: random.Random, members: list[dict],
                 sect_free: bool = True) -> dict:
    """A printed reason the crew exists, and what it costs them together.

    Until now a crew was four individually-legal characters with nothing at the
    group level, which is the one part of a V5 coterie the books actually give
    mechanics for: a shared Domain and a set of Backgrounds bought out of a
    common pool.

    When `sect_free`, only types whose printed prerequisites name neither
    Status nor Mawla are eligible -- 13 of the 21. That is the brief's "no sect
    contact" read off the page rather than decided here: Status is rank inside
    a sect and Mawla is a patron within one, so a type requiring either assumes
    somebody in the hierarchy knows the crew exists.

    Two printed constraints are checked rather than assumed, because a type is
    a set of prerequisites and a street crew cannot always meet them:

      * **Day Watch requires every member to be a thin-blood** with the Day
        Drinker Merit (core p.198), so it is dropped unless they all are.
      * **Blood Cult prefers a mixed membership** of Kindred and thin-bloods.

    Anything the crew cannot satisfy is reported beside the type instead of
    being silently ignored -- the coterie pool is the player's to spend, and a
    generator that hides an unmet prerequisite produces a crew that is illegal
    in a way nobody can see.
    """
    types = D.coterie_types(no_sect_standing=sect_free)
    kinds = {m["kind"] for m in members}
    if kinds != {"thin-blood"}:
        types = [t for t in types if t["name"] != "Day Watch"]
    if not types:
        raise D.MissingData("no coterie type is available to this crew")

    t = rng.choice(types)
    unmet = []
    if t["name"] == "Blood Cult" and len(kinds) == 1:
        unmet.append("Blood Cults usually mix Kindred and thin-bloods; this "
                     "crew is all one kind")
    return {
        "name": t["name"],
        "source": t["source"],
        "also_in_core": t.get("also_in", {}).get("printed_page"),
        "quote": t["quote"],
        "domain": t["domain"],
        "domain_printed": t["domain_printed"],
        "requirements": t["requirements"],
        "possible_extras": t["possible_extras"],
        "preferred_resonances": t["preferred_resonances"],
        "unmet": unmet,
    }


def render(c: dict) -> str:
    out: list[str] = []
    t = c.get("type")
    if t:
        out.append(f"THE CREW  —  {t['name']}   [{t['source']}"
                   + (f"; core p.{t['also_in_core']}" if t["also_in_core"] else "")
                   + "]")
        if t["quote"]:
            out.append(f"  {t['quote']}")
        dom = ", ".join(f"{k.title()} {v}" for k, v in sorted(t["domain"].items())) \
            or (t["domain_printed"] or "none printed")
        out.append(f"  Domain: {dom}")
        reqs = ", ".join(r["printed"] for r in t["requirements"])
        out.append(f"  Also buys, from the shared coterie pool: {reqs or '—'}")
        if t["preferred_resonances"]:
            out.append(f"  Preferred Resonances: {t['preferred_resonances']}")
        for u in t["unmet"]:
            out.append(f"  !! {u}")
        out.append("")
    for m in c["members"]:
        label = m["clan"] if m["kind"] in ("caitiff", "thin-blood") \
            else f"{m['clan']} {m['kind']}"
        out.append(f"{m['street_name'].upper()}  —  {label}")
        out.append(f"  Generation {m['generation']}, Blood Potency "
                   f"{m['blood_potency']}, Humanity {m['humanity']}")
        attrs = m["attributes"]
        out.append("  " + ", ".join(f"{k} {v}" for k, v in
                                    sorted(attrs.items(), key=lambda kv: -kv[1])))
        if m["disciplines"]:
            parts = []
            for name, dots in sorted(m["disciplines"].items()):
                base = m["starting_disciplines"].get(name)
                if name == m["predator_discipline"]:
                    # Say where the dots came from. A starting character at
                    # three dots looks like a mistake until you can see that
                    # two were bought and one was the predator type's.
                    tag = f" ({base} + 1 predator)" if base else " (predator)"
                else:
                    tag = ""
                parts.append(f"{name} {dots}{tag}")
            out.append("  Disciplines: " + ", ".join(parts))
        if m.get("skills"):
            by_dots: dict[int, list[str]] = {}
            for n, d in sorted(m["skills"].items()):
                by_dots.setdefault(d, []).append(n)
            out.append(f"  Skills ({m['skill_spread']}): " + "; ".join(
                f"{d} — " + ", ".join(names)
                for d, names in sorted(by_dots.items(), reverse=True)))
        if m.get("thin_blood_merits") or m.get("thin_blood_flaws"):
            out.append("  Thin-blood Merits: " + ", ".join(m["thin_blood_merits"]))
            out.append("  Thin-blood Flaws:  " + ", ".join(m["thin_blood_flaws"]))
        elif m["kind"] == "thin-blood":
            out.append("  Disciplines: none — no Thin-Blood Alchemist Merit")
        out.append(f"  Predator type: {m['predator_type']} — "
                   f"{m['predator_specialty']}"
                   + (f"; {m['predator_advantages']}" if m["predator_advantages"] else "")
                   + f"  [{m['predator_source']}]")
        out.append(f"  Ambition: {m['ambition']}  [{m['ambition_source']}]")
        out.append(f"  Conviction: {m['conviction']}  [{m['conviction_source']}]")
        t = m["touchstone"]
        out.append(f"  Touchstone: {t['names'][0]}, {t['name'].lower()} — "
                   f"{t['who'][:90]}  [{t['book']}, p.{t['printed_page']}]")
        s = m["feeding_ground"]
        out.append(f"  Feeds at: {s['name']} ({'/'.join(s['resonance'])}) — "
                   f"{s['other_systems'][:140]}  [{s['book']}, p.{s['printed_page']}]")
        for f in m["findings"]:
            out.append(f"  {f['severity'].upper()}: {f['message']}")
        for n in m["notes"]:
            out.append(f"  NOTE: {n}")
        out.append("")

    out.append("The web  (invented — these are prompts, not rules)")
    for t in c["ties"]:
        out.append(f"  - {t}")
    return "\n".join(out)


def check(rng: random.Random, n: int) -> int:
    """Generate n characters and validate every one. A check that can fail."""
    npc_pool = D.npcs()
    errors: list[str] = []
    notes: list[str] = []
    for i in range(n):
        m = character(rng, KINDS[i % len(KINDS)], npc_pool)
        for f in m["findings"]:
            (errors if f["severity"] == VC.ERROR else notes).append(
                f"{m['clan']} {m['kind']} / {m['predator_type']}: {f['message']}")
        notes += [f"{m['predator_type']}: {x}" for x in m["notes"]]

    # The coterie type is a group-level constraint, so it needs its own pass:
    # a crew is what carries one. Both rules checked here are printed, and
    # both can fail -- Day Watch requires every member to be a thin-blood
    # (core p.198), and a sect-free crew may not take a type whose printed
    # prerequisites name Status or Mawla.
    crews = max(1, n // 10)
    illegal = 0
    picked: Counter = Counter()
    for _ in range(crews):
        c = coterie(rng, size=4)
        t = c["type"]
        picked[t["name"]] += 1
        if t["name"] == "Day Watch" and {m["kind"] for m in c["members"]} != {"thin-blood"}:
            illegal += 1
            errors.append(f"Day Watch given to a crew that is not all thin-bloods")
        sect = [r["trait"] for r in t["requirements"]
                if r["trait"] in ("status", "mawla")]
        if sect:
            illegal += 1
            errors.append(f"{t['name']} requires {sect} but the crew has no sect contact")

    print(f"generated={n} with_errors={len(errors)} notes={len(notes)}")
    print(f"crews={crews} coterie_types_used={len(picked)} illegal_types={illegal}")
    for e in sorted(set(errors))[:20]:
        print(f"  ! {e}")
    for x in sorted(set(notes))[:10]:
        print(f"  ~ {x}")
    return 1 if errors else 0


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
    ap.add_argument("--size", type=int, default=4)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--thin-bloods", type=int,
                    help="how many of the crew are thin-bloods")
    ap.add_argument("--check", type=int, metavar="N",
                    help="generate N characters and validate each")
    ap.add_argument("--allow-sect", action="store_true",
                    help="allow borrowed Ambitions that name sects, princes "
                         "or elders; off by default for this chronicle")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    rng = random.Random(args.seed)
    if args.check:
        return check(rng, args.check)

    c = coterie(rng, max(1, args.size), args.thin_bloods, not args.allow_sect)
    if args.json:
        print(json.dumps(c, indent=2, ensure_ascii=False))
        return 0
    print(render(c))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
