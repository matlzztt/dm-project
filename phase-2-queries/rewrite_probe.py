"""
Does rewriting the question into rules vocabulary retrieve what the player's
words could not?

This is the last candidate standing. Three others were tested and are dead,
each with a measurement behind it:

  capacity        bge-base retrieves nothing new -- recall@20 identical to
                  bge-small on all eight set/group rows.
  ranking         HELD OUT 4 and HELD OUT 5 are flat across all four pass
                  configurations, so no pass this repo has built moves them.
  representation  `granularity_probe.py`: for 14 of 14 questions whose answer
                  is never retrieved, the answer's own *paragraph* still does
                  not outscore the document that won.

What that leaves is the question itself. A player asks "can I make someone
forget they saw me" and the book says *Cloud Memory*; the two are far apart in
the embedding space and no amount of re-cutting the corpus moves them closer.
A rewrite is a second draw from that space, in the vocabulary the book uses.

**The caller is the natural place for it**, because the caller is already a
language model: it knows V5's terms, it has the conversation, and it can
rephrase before it queries. `Index.search_many` fuses the original and the
rewrite by reciprocal rank, so a result found by either survives.

## What this probe can and cannot show

It measures the *ceiling* of the idea, not its expected value in play, and the
gap between those is the caveat that matters:

  1. **The rewrites were written by the same party that wrote the questions.**
     They come from each question's own words rather than from the answer
     pages, and they are frozen in `rewrites.json` so anyone can audit them --
     but I know where these answers are, and a caller at the table does not.
     Read the number as an optimistic bound.
  2. **A rewrite is a guess about vocabulary, and a wrong guess costs recall.**
     Fusion protects the original phrasing's results, so the floor is roughly
     "no worse", but a rewrite that drifts to a different topic pushes real
     hits down the fused list.

Run:  python3 rewrite_probe.py
"""

from __future__ import annotations

import json
import os
import sys

import v5index
import evaluate as E

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = {"HELDOUT4": E.HELDOUT4, "HELDOUT5": E.HELDOUT5}


def measure(ix, cases, rewrites: dict, depth: int = 50):
    """hit@1 / hit@3 / recall@20 with the question alone, then fused."""
    base = {"1": 0, "3": 0, "20": 0}
    fused = {"1": 0, "3": 0, "20": 0}
    rows = []
    for q, _group, exp in cases:
        alt = rewrites.get(q, "")
        plain = ix.search(q, k=depth)
        both = ix.search_many([q, alt], k=depth) if alt else plain

        def rank(hits):
            return next((i + 1 for i, h in enumerate(hits) if E.matches(h, exp)), 0)

        rp, rf = rank(plain), rank(both)
        for cut in (1, 3, 20):
            base[str(cut)] += 1 if 0 < rp <= cut else 0
            fused[str(cut)] += 1 if 0 < rf <= cut else 0
        rows.append((q, alt, rp, rf))
    n = len(cases)
    return ({k: v / n for k, v in base.items()},
            {k: v / n for k, v in fused.items()}, rows)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    rewrites = json.load(open(os.path.join(HERE, "rewrites.json"), encoding="utf-8"))
    ix = v5index.load()

    print(f"{'set':<12}{'':>10}{'hit@1':>8}{'hit@3':>8}{'recall@20':>12}")
    changed = []
    for name, cases in SETS.items():
        base, fused, rows = measure(ix, cases, rewrites.get(name, {}))
        print(f"{name:<12}{'question':>10}{base['1']:>8.0%}{base['3']:>8.0%}"
              f"{base['20']:>12.0%}")
        print(f"{'':<12}{'+ rewrite':>10}{fused['1']:>8.0%}{fused['3']:>8.0%}"
              f"{fused['20']:>12.0%}")
        for q, alt, rp, rf in rows:
            if (rp == 0) != (rf == 0) or (rp and rf and abs(rp - rf) > 3):
                changed.append((name, q, alt, rp, rf))

    print("\nquestions whose answer moved:")
    for name, q, alt, rp, rf in changed:
        arrow = f"{rp or '-'} -> {rf or '-'}"
        print(f"  [{name}] {arrow:>12}   {q[:56]}")
        print(f"{'':>20}   rewritten as: {alt[:70]}")
    if not changed:
        print("  none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
