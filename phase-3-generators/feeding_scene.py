"""
A feeding scene, drawn from the Storyteller's Toolkit and priced by the rules.

Roadmap step 1, and the cheapest genuinely useful thing in Phase 3: the data
was already in the corpus. The Toolkit prints a hundred victims (names, who
they are, what they want, Resonance) and a hundred sites (supporting cast,
Resonance, a mechanical modifier). `parse_toolkit.py` made them typed records;
this draws from them and attaches the mechanics the Storyteller would otherwise
look up mid-scene:

  * the temperament, rolled on a printed table rather than chosen;
  * what that temperament is worth -- the Discipline die, or nothing;
  * which two Disciplines the blood empowers (core p.227);
  * what a drink slakes, and what it costs the vessel (core p.212).

**Everything printed carries the page it came from.** Not decoration: the
Storyteller is expected to overrule any of it, and overruling a rule requires
knowing which rule it was. The one thing this deliberately does *not* do is
assign a hunting Difficulty to a site -- the table at core p.308 is indexed by
neighbourhood, not by venue, and mapping a hundred sites onto its five rows
would be my invention wearing a citation. The site's own printed modifier is
shown instead.

Run:
    python3 feeding_scene.py                        # one scene
    python3 feeding_scene.py --count 3 --seed 42    # three, reproducibly
    python3 feeding_scene.py --discipline Potence   # blood that boosts Potence
    python3 feeding_scene.py --resonance melancholy
    python3 feeding_scene.py --site alley           # a named site
    python3 feeding_scene.py --temperament core     # roll on core p.228 instead
    python3 feeding_scene.py --json
"""

from __future__ import annotations

import argparse
import json
import random
import sys

import v5data as D


def pick_temperament(rng: random.Random, which: str) -> tuple[str, str, int]:
    """Roll a temperament, and say which printed table it was rolled on.

    Two are in print and they disagree. The core book's (p.228) has a
    well-balanced band covering half the die, because it is rolled for any
    passer-by. The Toolkit's (p.8) has none, because it is rolled for one of
    its hundred victims and it says outright that none of them are
    well-balanced. Defaulting to the Toolkit's is not a preference: the victim
    being drawn *is* one of that hundred.
    """
    die = rng.randint(1, 10)
    if which == "toolkit":
        label = D.roll_on(D.TOOLKIT_TEMPERAMENT, die)
        return label, f"{D.TOOLKIT_SOURCE[0]}, p.{D.TOOLKIT_SOURCE[1]} (d10={die})", die

    rows, cite = D.random_temperament_table()
    label = D.roll_on(rows, die) or ""
    detail = f"{cite} (d10={die})"
    # '9-0: Intense, potentially acute: roll again below'
    if "roll again" in label.lower():
        second = rng.randint(1, 10)
        label = "Acute" if second >= 9 else "Intense"
        detail = f"{cite} (d10={die}, then {second})"
    elif label.lower().startswith("well-balanced"):
        label = "Well-balanced"
    return label.split(",")[0].strip().capitalize(), detail, die


def temperament_effect(label: str) -> tuple[str, str]:
    spec = D.TEMPERAMENT_EFFECTS.get(label)
    cite = f"{D.TEMPERAMENT_SOURCE[0]}, p.{D.TEMPERAMENT_SOURCE[1]}"
    if not spec:
        return "", cite
    return spec["effect"], cite


def choose(rng: random.Random, records: list[dict], resonance: str | None,
           name: str | None, what: str) -> dict:
    pool = records
    if name:
        needle = name.lower()
        pool = [r for r in pool if needle in r["name"].lower()]
        if not pool:
            raise SystemExit(f"no {what} whose name contains {name!r}")
    if resonance:
        pool = [r for r in pool if resonance in r["resonance"]]
        if not pool:
            raise SystemExit(f"no {what} with {resonance} Resonance"
                             + (f" and a name containing {name!r}" if name else ""))
    return rng.choice(pool)


def scene(rng: random.Random, resonance: str | None = None,
          victim_name: str | None = None, site_name: str | None = None,
          temperament_table: str = "toolkit") -> dict:
    victim = choose(rng, D.victims(), resonance, victim_name, "victim")
    # The site is drawn to match the victim's Resonance where one exists, since
    # the Toolkit's sites carry the Resonance of the people in them -- a
    # Choleric victim in a Choleric site is one scene rather than two. When
    # nothing matches, the site is drawn freely and the mismatch is shown
    # rather than hidden; a Phlegmatic librarian in a Choleric bar is a scene
    # too, and the Storyteller can see that it is one.
    res = victim["resonance"][0] if victim["resonance"] else None
    matching = [s for s in D.sites() if res and res in s["resonance"]]
    if site_name or not matching:
        site = choose(rng, D.sites(), None, site_name, "site")
    else:
        site = rng.choice(matching)

    label, roll_cite, _die = pick_temperament(rng, temperament_table)
    effect, effect_cite = temperament_effect(label)
    res_map, res_cite = D.resonance_disciplines()
    feeding, feed_cite = D.human_feeding_rows()

    return {
        "victim": victim,
        "site": site,
        "resonance": res,
        "resonance_disciplines": res_map.get(res or "", []),
        "resonance_citation": res_cite,
        "temperament": label,
        "temperament_roll": roll_cite,
        "temperament_effect": effect,
        "temperament_citation": effect_cite,
        "site_matches_victim": bool(res and res in site["resonance"]),
        "feeding": feeding,
        "feeding_citation": feed_cite,
    }


def render(s: dict) -> str:
    v, site = s["victim"], s["site"]
    out: list[str] = []
    out.append(f"{', '.join(v['names'])} — {v['name'].lower()}")
    out.append(f"  {v['who']}")
    out.append(f"  Wants: {v['wants']}")
    out.append(f"  [{v['book']}, p.{v['printed_page']}]")
    out.append("")
    out.append(f"Where: {site['name']}  [{site['book']}, p.{site['printed_page']}]")
    out.append(f"  Also here: {site['supporting_cast']}")
    if site["other_systems"]:
        out.append(f"  At this site: {site['other_systems']}")
    if not s["site_matches_victim"]:
        out.append("  (site drawn without matching the victim's Resonance)")
    out.append("")

    res = s["resonance"] or "none printed"
    note = f" — {v['resonance_note']}" if v.get("resonance_note") else ""
    out.append(f"Blood: {res}, {s['temperament'].lower()}{note}")
    out.append(f"  Rolled on {s['temperament_roll']}")
    if s["resonance_disciplines"]:
        out.append(f"  Empowers {' and '.join(s['resonance_disciplines'])}"
                   f"  [{s['resonance_citation']}]")
    if s["temperament_effect"]:
        out.append(f"  {s['temperament_effect']}  [{s['temperament_citation']}]")
    out.append("")
    out.append(f"A drink  [{s['feeding_citation']}]")
    for row in s["feeding"]:
        out.append(f"  {row['hunger']:>3} Hunger  {row['source']} ({row['time']})")
    return "\n".join(out)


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
    ap.add_argument("--count", type=int, default=1)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--resonance", help="Choleric, Melancholy, Phlegmatic, Sanguine")
    ap.add_argument("--discipline", help="draw blood that empowers this Discipline")
    ap.add_argument("--victim", help="a victim whose name contains this")
    ap.add_argument("--site", help="a site whose name contains this")
    ap.add_argument("--temperament", choices=("toolkit", "core"), default="toolkit",
                    help="which printed table to roll temperament on")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    rng = random.Random(args.seed)

    resonance = None
    if args.resonance:
        res_map, _ = D.resonance_disciplines()
        matches = [r for r in res_map if r.lower().startswith(args.resonance.lower())]
        if not matches:
            print(f"unknown Resonance {args.resonance!r}; the printed four are "
                  f"{', '.join(r for r in res_map if r != 'Animal Blood')}",
                  file=sys.stderr)
            return 1
        resonance = matches[0]
    if args.discipline:
        back = D.discipline_resonance()
        hit = [d for d in back if d.lower() == args.discipline.lower()]
        if not hit:
            print(f"no Resonance empowers {args.discipline!r}. The printed pairs "
                  f"are: " + "; ".join(f"{r} -> {', '.join(ds)}" for r, ds
                                       in D.resonance_disciplines()[0].items()),
                  file=sys.stderr)
            return 1
        if resonance and back[hit[0]] != resonance:
            print(f"{args.discipline} is empowered by {back[hit[0]]} blood, not "
                  f"{resonance}", file=sys.stderr)
            return 1
        resonance = back[hit[0]]

    scenes = [scene(rng, resonance, args.victim, args.site, args.temperament)
              for _ in range(max(1, args.count))]
    if args.json:
        print(json.dumps(scenes, indent=2, ensure_ascii=False))
        return 0
    print(("\n" + "-" * 68 + "\n\n").join(render(s) for s in scenes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
