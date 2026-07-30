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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()

    ix = v5index.load()
    groups: dict[str, list[int]] = {}
    rows = []
    for q, group, exp in CASES:
        hits = ix.search(q, k=5)
        rank = next((i + 1 for i, h in enumerate(hits) if matches(h, exp)), 0)
        groups.setdefault(group, []).append(rank)
        rows.append((q, group, rank, hits[0]["name"] if hits else "-",
                     hits[0]["page"] if hits else "-"))

    def at(ranks, k):
        return sum(1 for r in ranks if 0 < r <= k) / len(ranks)

    print(f"{'group':<12}{'n':>4}{'hit@1':>8}{'hit@3':>8}{'hit@5':>8}")
    for g, ranks in groups.items():
        print(f"{g:<12}{len(ranks):>4}{at(ranks,1):>8.0%}{at(ranks,3):>8.0%}{at(ranks,5):>8.0%}")
    allr = [r for rs in groups.values() for r in rs]
    print(f"{'TOTAL':<12}{len(allr):>4}{at(allr,1):>8.0%}{at(allr,3):>8.0%}{at(allr,5):>8.0%}")

    misses = [(q, g) for (q, g, r, _n, _p) in rows if r == 0]
    if misses:
        print(f"\nmissed entirely ({len(misses)}):")
        for q, g in misses:
            print(f"  [{g}] {q}")
    if a.verbose:
        print("\nper question:")
        for q, g, r, n, p in rows:
            print(f"  rank {r or '-':>2}  [{g[:4]}] {q[:44]:46} -> {str(n)[:34]} p.{p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
