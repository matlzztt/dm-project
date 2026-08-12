"""
Side-by-side retrieval quality for two embedding models.

Only the encoder differs: same corpus, same lexical index, same fusion, same
weights. Anything that moves is attributable to the model, which is the whole
point -- `--ablate` attributes a change to a *pass*, and this attributes one to
the *encoder*.

Reports recall@20 alongside hit@1 and hit@3, and recall is the column to read.
The reason a larger model was tried at all is that held-out paraphrase recall
sits at 33% at both @20 and @50 on the 21-book corpus (it was 56% on the
5-book one, which is the figure this file used to quote): six of nine answers
are never retrieved, so no amount of reranking can reach them. A model that
improves hit@3 without
improving recall@20 has reordered what was already found rather than found more,
and has not addressed the binding constraint.

Build the vectors for each model first:

    python3 semantic.py                                        # bge-small
    V5_EMBED_MODEL=BAAI/bge-base-en-v1.5 python3 semantic.py    # bge-base

then:

    python3 compare_models.py
"""

from __future__ import annotations

import os
import sys
import warnings

warnings.filterwarnings("ignore")

MODELS = os.environ.get(
    "V5_COMPARE_MODELS",
    "BAAI/bge-small-en-v1.5,BAAI/bge-base-en-v1.5").split(",")


def measure(model: str):
    """Full evaluation under one encoder.

    The modules are dropped from sys.modules and re-imported because
    `semantic.MODEL_NAME` and the vector path derived from it are resolved at
    import time. Setting the environment variable without the reload would
    measure the same encoder twice and report a suspiciously perfect tie.
    """
    os.environ["V5_EMBED_MODEL"] = model
    for m in ("semantic", "v5index", "evaluate", "definitions"):
        sys.modules.pop(m, None)

    import v5index
    from evaluate import (CASES, HELDOUT, HELDOUT2, HELDOUT3, HELDOUT4,
                          HELDOUT5, matches, at)

    ix = v5index.load()
    if ix.semantic is None:
        return None
    out = {}
    for label, cases in (("TUNING", CASES), ("HELD OUT", HELDOUT),
                         ("HELD OUT 2", HELDOUT2), ("HELD OUT 3", HELDOUT3),
                         ("HELD OUT 4", HELDOUT4), ("HELD OUT 5", HELDOUT5)):
        for group in sorted({c[1] for c in cases}):
            ranks = []
            for q, g, exp in cases:
                if g != group:
                    continue
                hits = ix.search(q, k=50)
                ranks.append(next((i + 1 for i, h in enumerate(hits)
                                   if matches(h, exp)), 0))
            out[(label, group)] = (at(ranks, 1), at(ranks, 3), at(ranks, 20))
    return out


def main() -> int:
    results = {m: measure(m) for m in MODELS}
    present = [m for m in MODELS if results[m]]
    if not present:
        print("no vectors found for any model - run semantic.py first")
        return 1
    for m in MODELS:
        if not results[m]:
            print(f"! no vectors for {m}; build with "
                  f"V5_EMBED_MODEL={m} python3 semantic.py")

    keys = list(results[present[0]])
    print(f"\n{'set / group':<36}" +
          "".join(f"{m.split('/')[-1][:20]:>28}" for m in present))
    print(f"{'':36}" + "".join(f"{'@1':>8}{'@3':>8}{'recall@20':>12}"
                               for _ in present))
    for k in keys:
        row = f"{k[0] + ' / ' + k[1]:<36}"
        for m in present:
            a1, a3, a20 = results[m][k]
            row += f"{a1:>8.0%}{a3:>8.0%}{a20:>12.0%}"
        print(row)
    print("\nRead recall@20: a model that moves hit@3 but not recall has "
          "reordered, not retrieved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
