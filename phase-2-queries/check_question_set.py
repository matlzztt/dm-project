"""
Validate an evaluation question set before it is trusted.

Every check here exists because the corresponding mistake was made and cost
something. A question set is a measuring instrument, and an instrument nobody
calibrated reports whatever it likes:

  reachable   Does any document in the index satisfy this expectation? An
              unsatisfiable expectation scores 0% forever and looks exactly
              like a retrieval failure. HELD OUT 4 question 12 was attributed
              to p.116 when the rule opens on p.115; the answer was coming back
              at rank 1 and being rejected.

  overlap     Does the question share its distinctive words with the answer?
              A 'paraphrase' question that does is a keyword question wearing a
              costume. The nine held-out keyword questions score 100% precisely
              because they are near-exact heading matches, and a metric that
              cannot fail measures nothing.

  collision   Does this expectation target a page another set already expects?
              A held-out set aimed at passages an older set was tuned against
              is partly spent before it is first run.

Run:  python3 check_question_set.py [SET ...]      (default: every set)
"""

from __future__ import annotations

import re
import sys

import evaluate as E
import v5index

SETS = {
    "TUNING": E.CASES,
    "HELDOUT": E.HELDOUT,
    "HELDOUT2": E.HELDOUT2,
    "HELDOUT3": E.HELDOUT3,
    "HELDOUT4": E.HELDOUT4,
    "HELDOUT5": E.HELDOUT5,
}

# Words too common in the question or the corpus to say anything about overlap.
# 'vampire', 'blood' and 'kindred' are in the stop list for the same reason the
# ranker discounts them: a corpus entirely about vampires gives them no
# discriminating power, so sharing one with the answer page is not evidence the
# question leaked its vocabulary.
STOP = set("""a an the is are was were be been being do does did how what when
where who why can could should would will shall i my me we our us they them
their you your it its of to in on at for from with without and or but if that
this these those so than then there here about into over under up down out off
one two some any each every no not much many more most as by like just actually
really get got make makes made take takes go goes going come comes something
someone anything anyone character characters player players game vampire
vampires blood kindred""".split())


# A shared word only indicates leakage if it is *discriminating*. Measuring
# overlap as a raw fraction of the answer's full text flags almost everything --
# 'my character is hurt and needs to patch themselves up' shares hurt/needs/
# themselves with p.218 and is still a perfectly good paraphrase. Two signals
# separate a real keyword question from a paraphrase that happens to use English:
#
#   a shared word in the answer's own *heading*, which is what the nine held-out
#   keyword questions do ('messy critical', 'obfuscate'), and
#
#   a shared word that is rare in the corpus. 'frenzy' appears in a few hundred
#   of 10,110 documents and carries real IDF; 'time' appears in thousands and
#   carries none.
RARE_DF_FRACTION = 0.02


def content_words(q: str) -> list[str]:
    return [w for w in re.findall(r"[a-z']+", q.lower())
            if w not in STOP and len(w) > 2]


def document_frequency(docs: list[dict]) -> dict[str, int]:
    df: dict[str, int] = {}
    for d in docs:
        for w in set(re.findall(r"[a-z']+", (d.get("text") or "").lower())):
            df[w] = df.get(w, 0) + 1
    return df


def matching_docs(docs: list[dict], exp: dict) -> list[dict]:
    """Every indexed document that would satisfy this expectation."""
    return [d for d in docs if E.matches(
        {"book": d.get("book") or "", "page": d.get("page"),
         "page_end": d.get("page_end"), "name": d.get("name") or "",
         "breadcrumb": d.get("breadcrumb") or ""}, exp)
        if d.get("page") is not None]


def pages_of(cases) -> set[tuple[str, int]]:
    out: set[tuple[str, int]] = set()
    for _q, _g, exp in cases:
        if exp.get("loc"):
            for book, pages in exp["loc"]:
                out.update((book.lower(), p) for p in pages)
        elif exp.get("pages"):
            book = (exp.get("book") or "?").lower()
            out.update((book, p) for p in exp["pages"])
    return out


def check(name: str, cases, docs: list[dict], df: dict[str, int],
          others: set[tuple[str, int]]) -> int:
    rare_max = max(1, int(len(docs) * RARE_DF_FRACTION))
    print(f"\n{name}  (n={len(cases)})")
    print(f"  {'':4}{'reach':>7}{'in-head':>9}{'rare':>7}{'collide':>9}  question")
    problems = 0
    for i, (q, _group, exp) in enumerate(cases, 1):
        hits = matching_docs(docs, exp)
        words = content_words(q)
        # Only documents that actually answer the question count: overlap with
        # the rest of the corpus is not leakage.
        body = " ".join(d.get("text") or "" for d in hits).lower()
        head = " ".join(d.get("name") or "" for d in hits).lower()
        in_body = set(re.findall(r"[a-z']+", body))
        in_head = set(re.findall(r"[a-z']+", head))

        heading = sorted(w for w in words if w in in_head)
        rare = sorted((w for w in words if w in in_body and df.get(w, 0) <= rare_max),
                      key=lambda w: df.get(w, 0))
        collide = sorted(pages_of([(q, _group, exp)]) & others)

        flags = []
        if not hits:
            flags.append("UNREACHABLE")
        # Vocabulary overlap is a defect only for a *paraphrase* question. A
        # keyword question is defined by sharing vocabulary, and a definition
        # question has to name the term it asks about -- 'what is torpor'
        # cannot avoid the word torpor. Flagging those would be flagging the
        # design.
        # 'paraphrase-supplement' (HELD OUT 5) is a paraphrase group whose
        # answers are all outside the core rulebook, and it needs the same
        # overlap scrutiny as a plain paraphrase question.
        if _group.startswith("paraphrase"):
            if heading:
                flags.append("SHARES-HEADING")
            if len(rare) >= 2:
                flags.append("SHARES-RARE-TERMS")
        if collide:
            flags.append("COLLIDES")
        if flags:
            problems += 1

        print(f"  {i:<4}{len(hits):>7}{len(heading):>9}{len(rare):>7}"
              f"{len(collide):>9}  {q[:48]}")
        if flags:
            detail = []
            if heading:
                detail.append("heading: " + ", ".join(heading))
            if rare:
                detail.append("rare: " + ", ".join(f"{w}(df={df.get(w,0)})" for w in rare[:4]))
            if collide:
                detail.append(f"also expected by another set: {collide}")
            print(f"      -> {', '.join(flags)}" + ("; " + "; ".join(detail) if detail else ""))
    print(f"  problems={problems}")
    return problems


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    wanted = [a.upper() for a in argv[1:]] or list(SETS)
    unknown = [w for w in wanted if w not in SETS]
    if unknown:
        print(f"unknown set(s): {unknown}; known: {list(SETS)}")
        return 2

    docs = v5index.load_docs(v5index.CORPUS)
    df = document_frequency(docs)
    print(f"corpus: {len(docs)} documents; "
          f"'rare' means df <= {int(len(docs) * RARE_DF_FRACTION)}")

    total = 0
    for name in wanted:
        others = set()
        for other, cases in SETS.items():
            if other != name:
                others |= pages_of(cases)
        total += check(name, SETS[name], docs, df, others)
    print(f"\nTOTAL problems={total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
