"""
A district: places, the people in them, and what binds them.

`feeding_scene.py` draws one victim and one site and throws them away.
`coterie.py` builds the crew of Kindred. Neither produces what a chronicle
about a *place* actually needs, which is a standing cast that outlives the
scene -- mostly mortal, anchored to somewhere, and connected to each other.

Two constraints shape this, and they are the same constraint from two sides.

**Most of the cast are not vampires.** The default is twelve mortals to three
Kindred. In a chronicle about the lowly end of a city, the Kindred are a
minority who need the mortals, not a court with servants -- so the mortals come
first in the output and carry the detail.

**The Kindred here have no institutional handle.** No sect, no status, no
Mawla, no prince. `coterie.py` already filters Ambitions and Convictions that
name a sect and this keeps that default; nothing here adds a hierarchy back.
What replaces sect politics as the source of pressure is the web below.

## What is real and what is invented

Phase 3's rule is that anything mechanical must trace to a printed rule and
anything invented must be visibly invented. A relationship web is invention by
nature, so the interesting question was how much of it could avoid being one.

More than expected, because **Resonance is printed on both sides**. Every
Toolkit victim carries one and so does every Toolkit site, and the
Resonance-to-Discipline map is a verified table. That makes three of the links
here readable rather than made up:

  * a mortal is placed at a site whose Resonance matches their own;
  * a Kindred hunts where the Resonance feeds a Discipline they actually have;
  * what that blood is worth is the printed feeding rule.

The social obligations -- who owes whom, who informs on whom -- are invented,
and the render prints them under a heading that says so. They are also not
random noise: each one consumes real drawn data, and they are laid out as a
chain of dependency rather than a scatter, because the point of the genre is
that the pressure comes from above and the top of the chain is replaceable.

Run:  python3 neighbourhood.py
      python3 neighbourhood.py --mortals 16 --kindred 2 --seed 7
      python3 neighbourhood.py --check 200
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter

import v5data as D
import coterie as C

# Twelve to three. Not a rule from any book -- a reading of the brief, and the
# reason it is a default rather than a constant is that it is a judgement.
DEFAULT_MORTALS = 12
DEFAULT_KINDRED = 3

# How many places a district needs before the same corner starts repeating.
DEFAULT_PLACES = 6


def places(rng: random.Random, n: int) -> list[dict]:
    """Sites to hang the district on.

    Only sites with a printed Resonance are eligible, because Resonance is the
    thing every other link in this file is built from. That drops a handful of
    the hundred rather than inventing one for them.
    """
    pool = [s for s in D.sites() if s["resonance"]]
    if len(pool) < n:
        raise D.MissingData(
            f"only {len(pool)} sites carry a printed Resonance, {n} requested; "
            "run phase-1-extraction/parse_toolkit.py")
    return rng.sample(pool, n)


# Words that describe no particular job. 'Sanitation Worker' and 'Sex Worker'
# are different people; 'worker' alone would put either in any site whose cast
# mentions workers at all.
GENERIC_ROLE_WORDS = {"worker", "person", "people", "type", "staff"}


def _variants(word: str) -> set[str]:
    """A word and its plural, both directions. Sites print 'pickpockets'."""
    w = word.lower()
    out = {w, w + "s", w + "es"}
    if w.endswith("ies"):
        out.add(w[:-3] + "y")
    if w.endswith("es"):
        out.add(w[:-2])
    if w.endswith("s"):
        out.add(w[:-1])
    return out


def cast_term(victim: dict, site: dict) -> str | None:
    """The word by which a site's printed cast names this victim's trade.

    A victim's `name` is an occupation ('Bartender', 'Car Thief') and a site's
    `supporting_cast` is printed prose about who is standing there ('a lurking
    mugger', 'flight attendants power-napping'). When one names the other, the
    two printed facts describe the same person and the placement is read rather
    than invented.

    Match on the head noun, not on every word. 'Car Thief' against Gas Station
    hit on *car*, which says nothing about who is there; the head noun is the
    trade and the modifier only qualifies it. Head-noun matching drops 27 of
    180 pairs and every one it drops was of that kind.
    """
    cast = (site.get("supporting_cast") or "").lower()
    if not cast:
        return None
    words = [w for w in re.findall(r"[a-z']+", victim["name"].lower()) if len(w) > 2]
    if not words:
        return None
    if victim["name"].lower() in cast:
        return victim["name"].lower()
    head = words[-1]
    if head in GENERIC_ROLE_WORDS and len(words) > 1:
        head = words[-2]
    tokens = set(re.findall(r"[a-z']+", cast))
    return head if _variants(head) & tokens else None


def place_mortals(rng: random.Random, mortals: list[dict],
                  sites: list[dict]) -> list[dict]:
    """Put each mortal somewhere, preferring links both records print.

    This is the one link that would otherwise be pure invention, and it does
    not have to be. Two printed signals are available, and they are not equally
    good:

      * the site's **supporting cast** names the victim's trade -- a bartender
        placed in a bar whose printed cast says 'bartender'; and
      * the site's **Resonance** matches the victim's.

    Resonance alone was the original rule and it reported itself a success: a
    16-mortal district came out 16/16 'grounded'. It was not. There are four
    humours and a hundred victims, so a match means almost nothing, and eleven
    of those sixteen went to the single site carrying Choleric. The supporting
    cast is the sharper signal because it names an occupation rather than a
    temperament, so it is tried first and Resonance is the fallback.

    Even so, matching alone is not enough, for the reason the first run showed:
    Railway Station prints four Resonances and Diner prints one, so the station
    matched almost every mortal and took five of twelve while two sites stood
    empty. A site became a magnet purely by being broad. So within whichever
    tier applies, the least crowded site wins -- a district is people spread
    across places, not a queue at the widest one.

    Where nothing matches, the mortal is placed anyway and the record says on
    what basis, because silently pretending a grounded link exists is worse
    than an honest arbitrary one.
    """
    out: list[dict] = []
    load: Counter = Counter()
    for m in mortals:
        want = set(m["resonance"])
        terms = {s["name"]: cast_term(m, s) for s in sites}
        by_cast = [s for s in sites if terms[s["name"]]]
        by_res = [s for s in sites if want & set(s["resonance"])]
        both = [s for s in by_cast if want & set(s["resonance"])]

        for pool, basis in ((both, "cast+resonance"), (by_cast, "cast"),
                            (by_res, "resonance"), (sites, "arbitrary")):
            if pool:
                break
        fewest = min(load[s["name"]] for s in pool)
        site = rng.choice([s for s in pool if load[s["name"]] == fewest])
        load[site["name"]] += 1
        out.append({
            "person": m,
            "site": site,
            "placed_by": basis,
            "cast_term": terms[site["name"]],
            # kept because it is a different claim from `placed_by`: a mortal
            # placed on the cast link may match the Resonance too.
            "resonance_matched": bool(want & set(site["resonance"])),
            "shared": sorted(want & set(site["resonance"])),
        })
    return out


def predator_term(char: dict, site: dict) -> str | None:
    """The word by which this Kindred's predator type names this kind of place.

    A Grim Reaper "seeks out hospice care facilities, assisted living homes and
    shelters" (Player's Guide p.108), so putting one in a homeless shelter is
    reading the book rather than guessing. `v5data` holds the terms with the
    printed sentence each paraphrases, and `check_sources()` re-reads that
    sentence off the page.

    Matched against the site's printed **name** as whole words, not against its
    supporting-cast prose. Matching the prose too was tried and thrown away: a
    hundred short descriptions share enough ordinary English that a Siren linked
    to 61 of the 100 sites on words like "through" and "many" -- the same
    failure as `Car Thief` matching Gas Station on *car*.
    """
    spec = D.predator_hunting_grounds().get(char.get("predator_type") or "")
    if not spec:
        return None
    name = site["name"].lower()
    tokens = set(re.findall(r"[a-z']+", name))
    for term in spec["terms"]:
        if " " in term:
            if term in name:
                return term
        elif _variants(term) & tokens:
            return term
    return None


def hunting_ground(rng: random.Random, char: dict, sites: list[dict]) -> dict:
    """Where this Kindred feeds, by what their predator type hunts and what the
    blood is worth.

    Two printed signals, and as with the mortals they are not equally good:

      * the **predator type** names this kind of place -- a Grim Reaper at a
        shelter, a Graverobber at a morgue; and
      * the site's **Resonance** feeds a Discipline this character has, which
        is a printed mechanical benefit (core p.227).

    Resonance alone was the original rule, and it is why The Kettle sent two
    Grim Reapers to a tattoo parlour: Resonance says what the blood is worth
    once you are there and nothing about who hunts where. The predator type is
    the sharper signal because it names a place rather than a temperament, so
    it goes first and Resonance is the fallback.

    **Only six of the sixteen predator types name a place in print**, so most
    characters still land on Resonance, and the tier is reported rather than
    averaged into one flattering "grounded" count -- the mistake the mortal
    placement made and this file now avoids twice.
    """
    res_map, citation = D.resonance_disciplines()
    mine = set(char["disciplines"])
    wanted = {res for res, discs in res_map.items() if mine & set(discs)}

    terms = {s["name"]: predator_term(char, s) for s in sites}
    by_pred = [s for s in sites if terms[s["name"]]]
    by_res = [s for s in sites if wanted & set(s["resonance"])]
    both = [s for s in by_pred if wanted & set(s["resonance"])]

    for pool, basis in ((both, "predator+resonance"), (by_pred, "predator"),
                        (by_res, "resonance"), (sites, "arbitrary")):
        if pool:
            break
    site = rng.choice(pool)
    feeds = bool(wanted & set(site["resonance"]))
    spec = D.predator_hunting_grounds().get(char.get("predator_type") or "")

    if terms[site["name"]]:
        why = (f"a {char['predator_type']} hunts here — the type's own entry "
               f"says \"{terms[site['name']]}\" ({spec['citation']})")
        if feeds:
            why += (f"; and {'/'.join(site['resonance'])} blood feeds a "
                    f"Discipline they have ({citation})")
    elif feeds:
        why = (f"{'/'.join(site['resonance'])} blood feeds "
               f"{', '.join(sorted(d for d in mine if d in sum(res_map.values(), [])))}"
               f" ({citation})")
    else:
        why = "no site here matches their predator type or carries a Resonance they can use"

    return {
        "site": site,
        "chosen_by": basis,
        "predator_term": terms[site["name"]],
        "predator_citation": spec["citation"] if spec else None,
        "resonance_feeds_discipline": feeds,
        "why": why,
        "citation": citation,
    }


# The invented half. Each line consumes drawn data -- a name, a place, a want
# -- but the obligation itself is made up, and `render` prints these under a
# heading that says so. They are ordered as a chain rather than a scatter: the
# genre's point is that pressure arrives from above and the person above is
# replaceable too.
CHAIN = [
    "{lower} works {lower_site} and hands the take to {upper}.",
    "{upper} decides who is allowed to work {lower_site}, and {lower} is allowed this month.",
    "{lower} owes {upper} for something that happened at {lower_site} and is not paying it down.",
    "{upper} has {lower}'s name written somewhere {lower} has not seen.",
    "{lower} tells {upper} what happens at {lower_site}; {upper} tells someone else.",
]

LATERAL = [
    # Not "both want X": that asserts something about {b} which is usually
    # false -- it produced 'Bastiano Ybarra and Jie Lin both want to close
    # this case', where Jie Lin is a valet with no case. An invented tie may
    # invent the *obligation*; it may not invent a drawn character's motive,
    # because that motive is printed and citable and now contradicted.
    "{a} wants {a_want}, and {b} is in the way of it.",
    "{a} covers for {b} at {b_site}, and has started keeping count.",
    "{b} knew {a} before, and has not mentioned it to anyone at {a_site}.",
    "{a} is the reason {b} can still work {b_site}.",
]

PREDATION = [
    "{v} feeds at {v_site}, where {m} works, and does not know {m}'s name.",
    "{m} has started noticing that people go quiet after {v} has been through {v_site}.",
    "{v} keeps {m} fed and housed, and calls it looking after them.",
    "{m} is the closest thing {v} has to a reason not to go further.",
]


def web(rng: random.Random, placed: list[dict], kindred: list[dict]) -> dict:
    """The invented connections, as a chain plus a few lateral ties."""
    order = list(placed)
    rng.shuffle(order)

    # Draw templates without replacement, reshuffling when the deck runs out.
    # `rng.choice` per link gave five identical "tells X what happens at Y"
    # lines out of eleven, which reads as a generator rather than a district.
    def dealer(options: list[str]):
        deck: list[str] = []
        while True:
            if not deck:
                deck = list(options)
                rng.shuffle(deck)
            yield deck.pop()

    chain_deck = dealer(CHAIN)
    chain = []
    for lower, upper in zip(order, order[1:]):
        chain.append(next(chain_deck).format(
            lower=lower["person"]["names"][0],
            upper=upper["person"]["names"][0],
            lower_site=lower["site"]["name"]))

    lateral_deck = dealer(LATERAL)
    lateral = []
    if len(order) >= 2:
        for _ in range(min(3, len(order) // 3)):
            a, b = rng.sample(order, 2)
            want = a["person"]["wants"].split(";")[0].strip().rstrip(".")
            lateral.append(next(lateral_deck).format(
                a=a["person"]["names"][0], b=b["person"]["names"][0],
                a_want=want[:1].lower() + want[1:],
                a_site=a["site"]["name"], b_site=b["site"]["name"]))

    predation = []
    for k in kindred:
        near = [p for p in placed
                if p["site"]["name"] == k["hunting"]["site"]["name"]] or placed
        m = rng.choice(near)
        predation.append(rng.choice(PREDATION).format(
            v=k["char"]["street_name"], m=m["person"]["names"][0],
            v_site=k["hunting"]["site"]["name"]))

    return {"chain": chain, "lateral": lateral, "predation": predation}


def street_level_npcs() -> list[dict]:
    """The published NPCs a nobody could plausibly resemble.

    `coterie.py` borrows Ambitions and Convictions from published characters,
    which is right -- they are better than anything this file could write and
    they carry a page. But borrowing from *all* 434 hands a thin-blood living
    behind a bus station the ambition 'Be the final decider on the Lasombra
    proposal', which is a clan-politics line from an elder. The sect filter
    does not catch it because Lasombra is a clan, not a sect.

    Standing, not vocabulary, is the thing to filter on: borrow only from
    characters of comparable footing. Thin-bloods, Caitiff, Blood Potency 1 or
    less, or 12th generation and higher -- which is 99 of the 434, and a pool
    whose ambitions are about surviving a city rather than running one.
    """
    out = []
    for n in D.npcs():
        f = n.get("fields") or {}
        clan = str(f.get("clan", "")).lower()
        def num(key):
            m = re.search(r"\d+", str(f.get(key) or ""))
            return int(m.group()) if m else None
        bp, gen = num("blood_potency"), num("generation")
        if ("thin" in clan or "caitiff" in clan
                or (bp is not None and bp <= 1)
                or (gen is not None and gen >= 12)):
            out.append(n)
    if len(out) < 20:
        raise D.MissingData(
            f"only {len(out)} street-level NPCs to borrow from; "
            "run phase-1-extraction/extract_statblocks.py")
    return out


def district(rng: random.Random, n_mortals: int = DEFAULT_MORTALS,
             n_kindred: int = DEFAULT_KINDRED, n_places: int = DEFAULT_PLACES,
             sect_free: bool = True) -> dict:
    sites = places(rng, n_places)
    mortals = rng.sample(D.victims(), n_mortals)
    placed = place_mortals(rng, mortals, sites)

    npc_pool = street_level_npcs()
    # Shared across the district so two of three Kindred do not end up with the
    # same borrowed Ambition, which happened and reads as a bug even though
    # each line is individually fine.
    used: set[str] = set()
    kindred = []
    for _ in range(n_kindred):
        kind = rng.choice(C.KINDS)
        ch = C.character(rng, kind, npc_pool, sect_free=sect_free, used=used)
        kindred.append({"char": ch, "hunting": hunting_ground(rng, ch, sites)})

    return {
        "places": sites,
        "mortals": placed,
        "kindred": kindred,
        "web": web(rng, placed, kindred),
    }


def render(d: dict) -> str:
    out: list[str] = []
    n_m, n_k = len(d["mortals"]), len(d["kindred"])
    out.append(f"A DISTRICT — {len(d['places'])} places, {n_m} mortals, "
               f"{n_k} Kindred")
    out.append("")

    out.append("PLACES")
    for s in d["places"]:
        res = "/".join(s["resonance"]) or "—"
        out.append(f"  {s['name']}  [{res}]   "
                   f"({s['book']}, p.{s['printed_page']})")
        if s.get("supporting_cast"):
            out.append(f"      who is around: {s['supporting_cast']}")
    out.append("")

    out.append("PEOPLE  (mortal — these are the cast, not the scenery)")
    for p in d["mortals"]:
        m, s = p["person"], p["site"]
        tag = {
            "cast+resonance": f"   [its printed cast names a {p['cast_term']}; Resonance agrees]",
            "cast": f"   [its printed cast names a {p['cast_term']}]",
            "resonance": "   [Resonance match only]",
            "arbitrary": "   [placed arbitrarily]",
        }[p["placed_by"]]
        out.append(f"  {m['names'][0]} — {m['name'].lower()}, at {s['name']}{tag}")
        out.append(f"      {m['who']}")
        out.append(f"      wants: {m['wants']}")
        out.append(f"      blood: {'/'.join(m['resonance'])}"
                   + (f" ({m['resonance_note']})" if m.get("resonance_note") else "")
                   + f"   ({m['book']}, p.{m['printed_page']})")
    out.append("")

    out.append("KINDRED  (no sect, no status, no one above them that they know of)")
    for k in d["kindred"]:
        c, h = k["char"], k["hunting"]
        discs = ", ".join(f"{n} {v}" for n, v in sorted(c["disciplines"].items()))
        out.append(f"  {c['street_name']} — {c['clan']}, {c['kind']}, "
                   f"{c['generation']}th gen, BP {c['blood_potency']}, "
                   f"Humanity {c['humanity']}")
        out.append(f"      {c['predator_type']} — feeds at {h['site']['name']}")
        out.append(f"      {discs or 'no Disciplines'}")
        out.append(f"      why there: {h['why']}")
        if c.get("ambition"):
            out.append(f"      ambition: {c['ambition']}  ({c['ambition_source']})")
        errs = [f for f in c.get("findings", []) if f.get("level") == "error"]
        if errs:
            out.append(f"      !! {len(errs)} legality error(s): "
                       + "; ".join(e["message"] for e in errs))
    out.append("")

    out.append("HOW THEY ARE TIED  — invented. Nothing below is from a book.")
    out.append("  The chain (each answers to the next, and the last is not the top):")
    for line in d["web"]["chain"]:
        out.append(f"    - {line}")
    if d["web"]["lateral"]:
        out.append("  Sideways:")
        for line in d["web"]["lateral"]:
            out.append(f"    - {line}")
    if d["web"]["predation"]:
        out.append("  Where the Kindred touch it:")
        for line in d["web"]["predation"]:
            out.append(f"    - {line}")
    out.append("")
    # Report the bases separately. A single 'grounded' count read 16/16 on a
    # district where eleven of the sixteen were in one room: with four humours
    # and a hundred victims, a Resonance match is nearly free, and lumping it
    # in with the cast link made the weaker signal borrow the stronger one's
    # credit.
    by = Counter(p["placed_by"] for p in d["mortals"])
    fed = sum(1 for k in d["kindred"] if k["hunting"]["resonance_feeds_discipline"])
    pred = sum(1 for k in d["kindred"] if k["hunting"]["predator_term"])
    out.append(
        f"Mortals placed: {by['cast+resonance']} by printed supporting cast with "
        f"Resonance agreeing, {by['cast']} by supporting cast alone, "
        f"{by['resonance']} by Resonance alone, {by['arbitrary']} arbitrarily "
        f"(of {n_m}). {pred}/{n_k} Kindred hunting where their predator type "
        f"says they hunt, {fed}/{n_k} where the Resonance feeds a Discipline "
        f"they have.")
    spread = Counter(p["site"]["name"] for p in d["mortals"])
    out.append(f"Spread across {len(spread)}/{len(d['places'])} places; "
               f"fullest holds {max(spread.values())}.")
    return "\n".join(out)


def check(rng: random.Random, n: int) -> int:
    """Generate N districts and validate every Kindred in them.

    The generators' standing habit: a run that never exercises its error paths
    cannot tell a clean corpus from a broken check.
    """
    total = errors = 0
    unmatched = Counter()
    basis = Counter()
    hunt = Counter()
    fullest = Counter()
    for _ in range(n):
        d = district(rng)
        for k in d["kindred"]:
            total += 1
            hunt[k["hunting"]["chosen_by"]] += 1
            errs = [f for f in k["char"].get("findings", [])
                    if f.get("level") == "error"]
            errors += len(errs)
            for e in errs:
                unmatched[e["message"][:70]] += 1
        for p in d["mortals"]:
            basis[p["placed_by"]] += 1
        spread = Counter(p["site"]["name"] for p in d["mortals"])
        fullest[max(spread.values())] += 1
    print(f"districts={n} kindred={total} with_errors={errors}")
    placed = sum(basis.values())
    for b in ("cast+resonance", "cast", "resonance", "arbitrary"):
        print(f"  placed by {b:16} {basis[b]:6}  ({basis[b] / placed:5.1%})")
    # How badly the district clumps: the size of its busiest site. Resonance
    # alone routinely put most of a district in one room, so this is the number
    # the change was made to move.
    worst = sum(k * v for k, v in fullest.items()) / max(1, sum(fullest.values()))
    print(f"  mean occupancy of the fullest site: {worst:.2f}")
    # The same honesty the mortal placement needed: four bases, reported apart.
    # Only six of the sixteen predator types name a place in print, so this
    # column is expected to be small -- and quoting it merged with the
    # Resonance one would let the weaker signal borrow the stronger's credit.
    for b in ("predator+resonance", "predator", "resonance", "arbitrary"):
        print(f"  hunting ground by {b:18} {hunt[b]:6}  ({hunt[b] / max(1, total):5.1%})")
    for msg, c in unmatched.most_common(8):
        print(f"  {c:5}  {msg}")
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
    ap.add_argument("--mortals", type=int, default=DEFAULT_MORTALS)
    ap.add_argument("--kindred", type=int, default=DEFAULT_KINDRED)
    ap.add_argument("--places", type=int, default=DEFAULT_PLACES)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--allow-sect", action="store_true",
                    help="keep borrowed lines that name a sect, prince or elder")
    ap.add_argument("--check", type=int, metavar="N",
                    help="generate N districts and validate every Kindred")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv[1:])

    rng = random.Random(a.seed)
    try:
        if a.check:
            return check(rng, a.check)
        d = district(rng, a.mortals, a.kindred, a.places,
                     sect_free=not a.allow_sect)
    except D.MissingData as e:
        print(f"missing data: {e}", file=sys.stderr)
        return 1

    print(json.dumps(d, indent=2, ensure_ascii=False, default=str)
          if a.json else render(d))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
