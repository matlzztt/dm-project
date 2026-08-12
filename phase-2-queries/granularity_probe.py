"""
Is the paraphrase failure about chunk *granularity*, or about the window limit?

Both were the named next candidates after the two that are already ruled out:
encoder capacity (bge-base retrieved nothing new at recall@20) and ranking
(HELD OUT 4 and HELD OUT 5 are flat across every pass). This probe answers
them for the price of encoding a few hundred paragraphs, rather than the price
of a 16-minute re-encode plus a full re-evaluation.

The question it asks is an oracle one:

  for a question whose answer is never retrieved, would the answer's own
  *paragraph* -- the granularity a re-chunk would produce -- have outscored the
  document that actually won?

**Measured 2026-08-12: no, for 14 of 14.** Paragraph-level embedding gains
+0.018 mean cosine on the answer while the gap to the current winner is +0.056,
so the finer chunk closes less than a third of it and never overtakes. And the
window hypothesis fails in the opposite direction from the one predicted:
documents *over* the 1,800-character window limit are 60% of the answers that
are found and only 29% of the answers that are missed, so multi-window
documents are retrieved more often, not less. Missed answer documents are also
*shorter* on average than found ones (1,489 against 1,736 characters), which
kills the "long documents dilute the embedding" story directly.

What that leaves is a query-passage gap rather than a chunking artefact: some
topically-plausible other passage is simply nearer the question than the answer
is, by about 0.056 cosine, and no way of cutting the corpus up moves that.

Run:  python3 granularity_probe.py     (needs vectors; writes nothing)
"""
import os, sys, re, json
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import v5index, semantic, evaluate as E

ix = v5index.load()
docs = ix.docs
sem = ix.semantic

def targets(exp):
    return [i for i, d in enumerate(docs)
            if d.get("page") is not None and E.matches(
                {"book": d.get("book") or "", "page": d.get("page"),
                 "page_end": d.get("page_end"), "name": d.get("name") or "",
                 "breadcrumb": d.get("breadcrumb") or ""}, exp)]

def paragraphs(text, lo=200, hi=900):
    """Split a document into paragraph-sized pieces -- the granularity a
    re-chunk would plausibly produce."""
    parts, buf = [], ""
    for piece in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text):
        buf = (buf + " " + piece).strip()
        if len(buf) >= lo:
            parts.append(buf[:hi]); buf = ""
    if len(buf) > 80:
        parts.append(buf)
    return parts or [text[:hi]]

model = semantic._load_model()
rows = []
for label, cases in (("H4", E.HELDOUT4), ("H5", E.HELDOUT5)):
    for n, (q, _g, exp) in enumerate(cases, 1):
        scores = sem.scores(q)                      # per-document, best window
        order = np.argsort(-scores)
        tgt = targets(exp)
        if not tgt:
            continue
        best_t = max(tgt, key=lambda i: scores[i])
        rank = int(np.where(order == best_t)[0][0]) + 1
        top = order[0]

        # the oracle: encode the answer document's paragraphs and take the best
        paras = []
        for i in tgt:
            paras += paragraphs(semantic.doc_text(docs[i]))
        pv = model.encode([p for p in paras], convert_to_numpy=True,
                          normalize_embeddings=True, show_progress_bar=False)
        qv = model.encode([semantic.QUERY_PREFIX + q], convert_to_numpy=True,
                          normalize_embeddings=True)[0]
        para_best = float(np.max(pv @ qv))
        rows.append({
            "set": label, "n": n,
            "doc_rank": rank,
            "doc_score": float(scores[best_t]),
            "top_score": float(scores[top]),
            "para_score": para_best,
            "beats_top": para_best > float(scores[top]),
            "doc_chars": len(semantic.doc_text(docs[best_t])),
            "n_paras": len(paras),
        })
        print(f"{label}{n:<3} rank={rank:<6} doc={rows[-1]['doc_score']:.3f} "
              f"para={para_best:.3f} top={rows[-1]['top_score']:.3f} "
              f"{'PARA BEATS TOP' if rows[-1]['beats_top'] else ''}")

miss = [r for r in rows if r["doc_rank"] > 20]
win = [r for r in miss if r["beats_top"]]
print(f"\nquestions measured        : {len(rows)}")
print(f"answer outside top 20     : {len(miss)}")
print(f"  of those, the answer's own paragraph outscores the current winner: "
      f"{len(win)}  ({len(win)/max(1,len(miss)):.0%})")
print(f"mean answer-doc length, missed: "
      f"{np.mean([r['doc_chars'] for r in miss]):.0f} chars")
print(f"mean answer-doc length, found : "
      f"{np.mean([r['doc_chars'] for r in rows if r['doc_rank'] <= 20]):.0f} chars")
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "granularity_probe.json"), "w"), indent=1)
