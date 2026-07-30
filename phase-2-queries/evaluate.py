"""
Retrieval evaluation.

A fixed set of questions a Storyteller would actually ask mid-session, each
with the answer's location taken from the books rather than from whatever the
index happens to return. Reports hit@1 / @3 / @5 so changes to scoring can be
judged instead of eyeballed.

Two groups are scored separately and on purpose:

  keyword     the question shares vocabulary with the answer
  paraphrase  it does not ('how do I calm a frenzying vampire' -> Quell the
              Beast). This is where lexical retrieval is expected to fail, and
              measuring it is how we know whether embeddings are worth adding.

Run:  python3 evaluate.py [-v]
"""

from __future__ import annotations

import argparse
import sys

import v5index

# (question, group, expectation) where expectation matches a result if any
# 'name' substring matches case-insensitively, or the page is in 'pages'.
CASES = [
    ("how does hunger frenzy work", "keyword",
     {"name": ["frenzy"], "pages": [220]}),
    ("what does a Rouse Check do", "keyword",
     {"name": ["rousing the blood", "rouse"], "pages": [211, 212, 213]}),
    ("Tremere clan bane", "keyword", {"name": ["tremere"], "pages": []}),
    ("weapon damage values broadsword", "keyword",
     {"name": ["weapon damage"], "pages": [304]}),
    ("experience cost to raise a clan discipline", "keyword",
     {"name": ["trait costs", "experience"], "pages": [151]}),
    ("quell the beast", "keyword", {"name": ["quell the beast"], "pages": []}),
    ("blood potency feeding penalty", "keyword",
     {"name": ["blood potency"], "pages": [216, 215]}),
    ("warding circle against ghouls", "keyword",
     {"name": ["warding circle against ghouls"], "pages": []}),
    ("thin-blood alchemy distillation", "keyword",
     {"name": ["alchemy", "distillation"], "pages": []}),
    ("difficulty number for a straightforward action", "keyword",
     {"name": ["difficulty of action"], "pages": [119]}),
    ("torpor length by humanity", "keyword",
     {"name": ["humanity"], "pages": [241]}),
    ("what is a coterie", "keyword", {"name": ["coterie"], "pages": []}),
    ("second inquisition hunters", "keyword",
     {"name": ["second inquisition", "inquisition"], "pages": []}),
    ("diablerie rules", "keyword", {"name": ["diablerie"], "pages": []}),
    ("how many dots do disciplines have", "keyword",
     {"name": ["general rules", "disciplines"], "pages": [244, 243]}),

    ("how do I calm down a vampire who is frenzying", "paraphrase",
     {"name": ["quell the beast", "frenzy"], "pages": [220, 246]}),
    ("what stops a vampire from being burned by the sun", "paraphrase",
     {"name": ["fortitude", "sun", "fire"], "pages": []}),
    ("can I make someone forget they saw me", "paraphrase",
     {"name": ["cloud memory", "forgetful mind", "dominate"], "pages": []}),
    ("rules for drinking from a person without killing them", "paraphrase",
     {"name": ["feeding", "hunger slaked", "slaking"], "pages": [212, 226]}),
    ("what happens if I lose all my humanity", "paraphrase",
     {"name": ["humanity", "wight", "degeneration"], "pages": [238, 239, 240, 241]}),
]

# ---------------------------------------------------------------- held out
#
# The 20 cases above are a *tuning* set: NAME_BOOST, PHRASE_BOOST, PREFIX_BOOST
# and SEMANTIC_WEIGHT were all chosen by watching them move. Reporting those
# same numbers as the quality of the tool overstates it -- with 20 questions,
# one question is five percentage points, and a weight picked to rescue a
# single case looks exactly like a real improvement.
#
# These 18 were written afterwards and never used to choose a parameter. Each
# answer's location was found by searching the extracted corpus text directly
# for the defining passage, then reading it to confirm it defines the thing
# rather than merely mentioning it -- not by looking at what the ranker
# returned, which would make the set agree with the tool by construction.
#
# Deliberately more paraphrase than the tuning set (9 of 18 against 5 of 20),
# because paraphrase is the weakness the semantic pass exists to address and
# five questions is too few to tell a fix from noise.
HELDOUT = [
    ("messy critical", "keyword", {"name": ["messy critical"], "pages": [207]}),
    ("bestial failure hunger dice", "keyword",
     {"name": ["bestial failure"], "pages": [207]}),
    ("blood bond system", "keyword", {"name": ["blood bond"], "pages": [233, 234]}),
    ("spending willpower", "keyword", {"name": ["willpower"], "pages": [157, 158]}),
    ("blood surge", "keyword", {"name": ["blood surge"], "pages": [218]}),
    ("vampiric mending superficial damage", "keyword",
     {"name": ["mending"], "pages": [218, 219]}),
    ("resonance and disciplines", "keyword",
     {"name": ["resonance"], "pages": [226, 227]}),
    ("predator types", "keyword", {"name": ["predator type"], "pages": [175]}),
    ("obfuscate", "keyword", {"name": ["obfuscate"], "pages": [260]}),

    ("what happens when a ten comes up on a hunger die and I win the roll",
     "paraphrase", {"name": ["messy critical"], "pages": [207]}),
    ("my character is hurt and needs to patch themselves up", "paraphrase",
     {"name": ["mending", "healing"], "pages": [218, 219]}),
    ("how do I make a mortal servant loyal by giving them my blood",
     "paraphrase", {"name": ["blood bond", "ghoul"], "pages": [233, 234]}),
    ("a kindred has been asleep for a hundred years, what state are they in",
     "paraphrase", {"name": ["torpor"], "pages": [223]}),
    ("I want to move through a room without anyone noticing me", "paraphrase",
     {"name": ["obfuscate", "cloak"], "pages": [260, 261]}),
    ("does the blood taste different depending on the person's mood",
     "paraphrase", {"name": ["resonance"], "pages": [226, 227]}),
    ("my character is caught outdoors as dawn breaks", "paraphrase",
     {"name": ["sunlight"], "pages": [221]}),
    ("how does someone get their resolve back after a hard night",
     "paraphrase", {"name": ["willpower"], "pages": [158]}),
    ("running a long term goal that spans several sessions", "paraphrase",
     {"name": ["project"], "pages": [214]}),
]


def matches(hit: dict, exp: dict) -> bool:
    name = (hit.get("name") or "").lower()
    crumb = (hit.get("breadcrumb") or "").lower()
    if any(s.lower() in name or s.lower() in crumb for s in exp["name"]):
        return True
    if exp["pages"]:
        lo, hi = hit["page"], hit.get("page_end") or hit["page"]
        if any(lo <= p <= hi for p in exp["pages"]):
            return True
    return False


def at(ranks, k):
    return sum(1 for r in ranks if 0 < r <= k) / len(ranks) if ranks else 0.0


def run(ix, cases, weight=None):
    groups: dict[str, list[int]] = {}
    rows = []
    for q, group, exp in cases:
        hits = ix.search(q, k=5, semantic_weight=weight)
        rank = next((i + 1 for i, h in enumerate(hits) if matches(h, exp)), 0)
        groups.setdefault(group, []).append(rank)
        rows.append((q, group, rank, hits[0]["name"] if hits else "-",
                     hits[0]["page"] if hits else "-"))
    return groups, rows


def report(title, groups, rows, verbose):
    print(f"\n{title}")
    print(f"{'group':<12}{'n':>4}{'hit@1':>8}{'hit@3':>8}{'hit@5':>8}")
    for g, ranks in groups.items():
        print(f"{g:<12}{len(ranks):>4}{at(ranks,1):>8.0%}{at(ranks,3):>8.0%}{at(ranks,5):>8.0%}")
    allr = [r for rs in groups.values() for r in rs]
    print(f"{'TOTAL':<12}{len(allr):>4}{at(allr,1):>8.0%}{at(allr,3):>8.0%}{at(allr,5):>8.0%}")

    misses = [(q, g) for (q, g, r, _n, _p) in rows if r == 0]
    if misses:
        print(f"  missed entirely ({len(misses)}):")
        for q, g in misses:
            print(f"    [{g}] {q}")
    if verbose:
        for q, g, r, n, p in rows:
            print(f"  rank {r or '-':>2}  [{g[:4]}] {q[:44]:46} -> {str(n)[:34]} p.{p}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--no-semantic", action="store_true",
                    help="lexical only, for a before/after comparison")
    ap.add_argument("--compare", action="store_true",
                    help="run both with and without the semantic pass")
    a = ap.parse_args()

    ix = v5index.load(semantic=not a.no_semantic)
    sets = [("TUNING (weights were chosen on these -- read as optimistic)", CASES),
            ("HELD OUT (never used to choose a parameter)", HELDOUT)]

    weights = [(None, "with semantic")] if not a.compare else \
              [(0.0, "lexical only"), (None, "with semantic")]
    for w, label in weights:
        for title, cases in sets:
            g, rows = run(ix, cases, weight=w)
            report(f"{title}  [{label}]", g, rows, a.verbose)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
