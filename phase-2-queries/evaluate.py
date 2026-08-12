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

# The core rulebook's prose chunks. Named because the definition group scores
# on book+page, and page numbers are only meaningful per book.
CORE = "Vampire The Masquerade 5th Edition"

# (question, group, expectation) where expectation matches a result if any
# 'name' substring matches case-insensitively, or the page is in 'pages'.
# An optional 'book' substring is required of any match when present.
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

    # 'definition' is its own group because it is its own failure mode, and the
    # keyword group above cannot expose it: those nine are near-exact heading
    # matches, so lexical search scores 100% and the metric cannot fail.
    #
    # Each of these asks for the meaning of a term the corpus uses constantly.
    # The count is how many of the 3,751 documents contain the term at all, and
    # it is the whole problem -- BM25 has 416 documents mentioning 'Rouse Check'
    # to rank, and the embedding pass agrees with it that a power *costing* one
    # is relevant to a question *about* one. Both are similarity measures, and a
    # page that uses a term genuinely is similar to a question about it.
    # These are scored on book+page alone, with no name fallback. A name
    # substring is far too generous here and made the group unfalsifiable on
    # first run: 'what is a touchstone' scored a hit on *Stains from Touchstone
    # Actions* (p.240), 'what is a haven' on a Player's Guide merits section
    # (p.111), 'what does humanity mean' on the torpor table (p.241). All three
    # contain the word and none of them is the definition. The group reported
    # 83% hit@1 before the pages were made to matter, and 33% after.
    ("what is a rouse check", "definition",                       # 416 docs
     {"name": [], "pages": [211], "book": CORE}),
    ("what is willpower", "definition",                           # 456 docs
     {"name": [], "pages": [157, 158], "book": CORE}),
    ("what does humanity mean", "definition",                     # 286 docs
     {"name": [], "pages": [236, 237], "book": CORE}),
    ("what is aggravated damage", "definition",                   # 228 docs
     {"name": [], "pages": [126, 127], "book": CORE}),
    ("what is a haven", "definition",                             # 254 docs
     {"name": [], "pages": [188], "book": CORE}),
    ("what is a stain", "definition",                             # 187 docs
     {"name": [], "pages": [239], "book": CORE}),
    ("what is blood potency", "definition",                       # 165 docs
     {"name": [], "pages": [215, 216], "book": CORE}),
    ("what is a touchstone", "definition",                        # 150 docs
     {"name": [], "pages": [173], "book": CORE}),
    ("what is a conviction", "definition",                        # 134 docs
     {"name": [], "pages": [172], "book": CORE}),
    ("what is a desire", "definition",                            # 135 docs
     {"name": [], "pages": [174, 175], "book": CORE}),
    ("what is a chronicle tenet", "definition",                   # 40 docs
     {"name": [], "pages": [172, 173], "book": CORE}),
    ("what is prestation", "definition",                          # 8 docs
     {"name": [], "pages": [314], "book": CORE}),
]

# ------------------------------------------------------- second held-out batch
#
# The twelve definition questions above stopped being held out the moment the
# definitions pass was developed against them: MAX_TERM_TOKENS, the pass weight
# and the exact-title bonus were all chosen while watching them. That is the
# same trap the original 20 fell into, one level down.
#
# These ten were written after the pass was finished and nothing was changed in
# response to them. Same construction as before -- scored on book and page with
# no name fallback, answers located by reading the corpus text. This is the
# number that says whether the pass generalises or was fitted.
HELDOUT2 = [
    ("what is generation", "definition", {"name": [], "pages": [214], "book": CORE}),
    ("what is hunger", "definition", {"name": [], "pages": [205], "book": CORE}),
    ("what is a boon", "definition", {"name": [], "pages": [314], "book": CORE}),
    ("what is a herd", "definition", {"name": [], "pages": [189], "book": CORE}),
    ("what is a domain", "definition", {"name": [], "pages": [319], "book": CORE}),
    ("what is the camarilla", "definition", {"name": [], "pages": [49], "book": CORE}),
    ("what is the mask", "definition", {"name": [], "pages": [190], "book": CORE}),
    ("what is the blush of life", "definition", {"name": [], "pages": [218], "book": CORE}),
    ("what is diablerie", "definition", {"name": [], "pages": [234, 235], "book": CORE}),
    ("what is torpor", "definition", {"name": [], "pages": [223], "book": CORE}),
]

# ------------------------------------------- definitions NOT in the core book
#
# Every definition question above expects a core-rulebook answer, which makes
# them useless for testing the one rule they most obviously suggest: that a
# definitional query should prefer the core book when several books have an
# equally-titled section. Measured only against core-expecting questions, that
# rule cannot fail.
#
# These eight are the falsifier. Each names something the core rulebook does
# not define at all -- clans introduced in the Player's Guide, a Gehenna War
# concept, a Chicago location -- so a core preference that is too aggressive
# breaks them and shows up here immediately. Answers were located by finding
# headings absent from the core book and reading the section to confirm it
# defines rather than mentions.
HELDOUT3 = [
    ("what is the beckoning", "definition-supplement",
     {"name": [], "pages": [14, 15], "book": "Gehenna War"}),
    ("what is the rack", "definition-supplement",
     {"name": [], "pages": [65], "book": "Chicago by Night"}),
    # Each clan is described in more than one verified place. The Player's
    # Guide gives every clan its own chapter *and* a later 'Clans and Coteries'
    # entry, and the Companion, Camarilla and Anarch each carry their own
    # write-ups. All were checked by reading the section; any of them answers
    # the question, so all are accepted.
    ("who are the banu haqim", "definition-supplement",
     {"name": [], "pages": [], "loc": [("Player's Guide", [17, 179, 180]),
                                       ("Camarilla", [161])]}),
    ("who are the lasombra", "definition-supplement",
     {"name": [], "pages": [], "loc": [("Player's Guide", [29, 182, 183]),
                                       ("Companion", [33])]}),
    ("who are the tzimisce", "definition-supplement",
     {"name": [], "pages": [], "loc": [("Player's Guide", [52, 53, 188, 189]),
                                       ("Companion", [17])]}),
    ("who are the ravnos", "definition-supplement",
     {"name": [], "pages": [], "loc": [("Player's Guide", [41, 185, 186]),
                                       ("Companion", [7])]}),
    ("who are the salubri", "definition-supplement",
     {"name": [], "pages": [], "loc": [("Player's Guide", [46, 47, 48, 186, 187]),
                                       ("Companion", [13])]}),
    ("what is the ministry clan", "definition-supplement",
     {"name": [], "pages": [], "loc": [("Player's Guide", [184]),
                                       ("Anarch", [179, 180])]}),
]

# ------------------------------------------------- fourth held-out batch
#
# Twelve paraphrase questions, written 2026-08-12 because all four sets above
# had been used to pick a parameter and the project had no clean instrument
# left. Provenance, method and known limits are in `heldout4_paraphrase.md`;
# read that before trusting a number from here. In short: the answers were
# found by reading the core rulebook's text layer, the ranker was never
# consulted, and the target pages deliberately avoid every page the four sets
# above already expect -- a held-out set aimed at tuned passages is spent on
# arrival.
#
# Scored on book+page with no name fallback, for the reason the definition
# group needed it: a name substring is far too generous and made that group
# read 83% before pages were made to matter. Numbers here are therefore not
# comparable to the paraphrase rows in TUNING or HELD OUT, which do have a name
# fallback. That is fine -- an instrument is compared against itself.
#
# The set was written by Claude rather than by the Storyteller, which leaves
# two weaknesses it cannot fix: the author is also the tuner, and the phrasing
# comes from the same distribution the embedding model was trained on, so these
# paraphrases may be systematically easier than a real table's. If this set
# scores far above HELD OUT's paraphrase group, suspect that first.
HELDOUT4 = [
    ("one of them wants to hold a guy down so he cannot run off",
     "paraphrase", {"name": [], "pages": [301], "book": CORE}),
    ("we are getting shot at from across the street, does crouching behind a "
     "car help",
     "paraphrase", {"name": [], "pages": [302], "book": CORE}),
    ("my character is already badly hurt and gets hit again, can something be "
     "permanently broken",
     "paraphrase", {"name": [], "pages": [303], "book": CORE}),
    ("if someone tears my character apart verbally in front of a crowd, does "
     "that do anything mechanically",
     "paraphrase", {"name": [], "pages": [305], "book": CORE}),
    ("is it easier to catch someone alone in a bad part of town than in a "
     "rich one",
     "paraphrase", {"name": [], "pages": [308], "book": CORE}),
    ("how does a thin blood cook up one of their potions, and what makes it "
     "come out strong or weak",
     "paraphrase", {"name": [], "pages": [283], "book": CORE}),
    ("can we rig a door handle so another vampire gets burned when they grab it",
     "paraphrase", {"name": [], "pages": [275], "book": CORE}),
    ("how can our characters warn off other vampires from a block without "
     "saying anything out loud",
     "paraphrase", {"name": [], "pages": [322, 323], "book": CORE}),
    ("how do i write down how deep the group's roots go in the streets they "
     "claim",
     "paraphrase", {"name": [], "pages": [196], "book": CORE}),
    ("a priest holds up a cross at my vampire, does anything actually happen",
     "paraphrase", {"name": [], "pages": [222], "book": CORE}),
    ("the break-in has three separate obstacles, do they roll once for each or "
     "is there a system for the whole job",
     "paraphrase", {"name": [], "pages": [294], "book": CORE}),
    # p.115, not p.116 as first written. The defining line -- 'Turn: The amount
    # of time needed to take a fairly simple action' -- opens on p.115 and only
    # its tail ('in social scenes. It takes longer to buy someone a drink than
    # to fire a gun') lands on p.116. The first attribution was taken from the
    # raw text of the p.116 page, which is the reading-order trap CLAUDE.md
    # records: a page's text layer can start mid-sentence. Corrected after the
    # freeze because it is an error in the expectation rather than a result
    # that displeased us -- the same class as the HELD OUT 3 expectations bug
    # that turned 25% into 100%.
    #
    # Be clear that it *did* move the number: this set read 0% hit@1 before the
    # correction and 8% after, because the p.115 chunk was already coming back
    # at rank 1 and the expectation was rejecting it. The safeguard is not that
    # the fix was harmless -- it wasn't -- but that the page was wrong on the
    # book's own evidence, and the correction was decided by reading the
    # chunk's text before re-running anything. Both pages are accepted; the
    # section spans them.
    ("how much game time passes while everybody takes one action each",
     "paraphrase", {"name": [], "pages": [115, 116], "book": CORE}),
]

# ------------------------------------------- paraphrase, answers NOT in CORE
#
# HELD OUT 4 closed one circularity and left another open: all twelve of its
# answers are in the core rulebook, so no question in this file can expose a
# *book-selection* error. That is the failure behind 'who is the prince of
# chicago' returning Milwaukee's prince from Let the Streets Run Red at high
# confidence -- a wrong book, confidently ranked, on a question the corpus
# genuinely answers.
#
# These twelve are the falsifier for that, and they are the same construction
# as HELD OUT 3 one group over: every answer is printed only in a supplement,
# so anything that prefers the core book -- CORE_BOOK_BONUS today, anything
# similar later -- breaks them visibly instead of quietly. Written 2026-08-12
# by reading the eight books' text layers directly; the ranker, ask.py,
# v5index, semantic and the v5-rules MCP tools were not consulted. Provenance,
# the twelve verified quotes and the known limits are in
# `heldout5_supplement_paraphrase.md`.
#
# Scored on book+page with no name fallback, as HELD OUT 4 is. Question 4 uses
# `loc` because the Oblivion Ceremony rules are printed twice in identical
# terms (Cults p.208 and Player's Guide p.91) -- pinning one and rejecting the
# other is the bug that made HELD OUT 3 read 25% when it was really 100%.
#
# Question 9 is deliberately the known failure itself, written as a player
# would ask it. It is the one question here whose answer the tool has been
# observed to get wrong, so it is the set's most direct test and the one to
# read first.
HELDOUT5 = [
    ("who actually calls the shots in a city where there is no prince",
     "paraphrase-supplement", {"name": [], "pages": [39], "book": "Anarch"}),
    ("one of my players wants to play the human servant instead of a vampire, "
     "how do we build them",
     "paraphrase-supplement",
     {"name": [], "pages": [139, 140, 141, 142], "book": "Player's Guide"}),
    ("she wants a crowd of mortals who worship her, what does she actually "
     "need to pull that off",
     "paraphrase-supplement",
     {"name": [], "pages": [176], "book": "Cults of the Blood Gods"}),
    ("what does one of them roll to work the death magic, and what does it "
     "cost to do it",
     "paraphrase-supplement",
     {"name": [], "pages": [],
      "loc": [("Cults of the Blood Gods", [208]), ("Player's Guide", [91])]}),
    ("one of the full-blooded ones drank the thin-blood's brew, is there a "
     "downside for them",
     "paraphrase-supplement", {"name": [], "pages": [81], "book": "Blood Sigils"}),
    ("how do i decide how much trouble it should be to track down a rare "
     "ingredient",
     "paraphrase-supplement", {"name": [], "pages": [43], "book": "Blood Sigils"}),
    ("we want to play out something that happened eighty years ago, is my "
     "character as capable in that scene as they are now",
     "paraphrase-supplement", {"name": [], "pages": [138], "book": "In Memoriam"}),
    ("one of them has fallen in love with someone i play, how do i handle "
     "that at the table",
     "paraphrase-supplement",
     {"name": [], "pages": [48], "book": "Blood-Stained Love"}),
    ("who runs the kindred in chicago now",
     "paraphrase-supplement",
     {"name": [], "pages": [209], "book": "Chicago by Night"}),
    ("how do i track how much attention the authorities are paying to us as "
     "things go wrong",
     "paraphrase-supplement",
     {"name": [], "pages": [27, 28], "book": "Fall of London"}),
    ("is there any custom of two of us being formally wed to seal a pact "
     "between elders",
     "paraphrase-supplement", {"name": [], "pages": [95, 96], "book": "Camarilla"}),
    ("can one of the weak-blooded ever become a proper vampire, or go back to "
     "being alive",
     "paraphrase-supplement", {"name": [], "pages": [132], "book": "Player's Guide"}),
]


def matches(hit: dict, exp: dict) -> bool:
    """Does this result satisfy the expectation?

    Name OR page, because for most questions several chunks are a fair answer
    and pinning one page would score a good result as a miss.

    `book` tightens that, and the definition group needs it. Printed page
    numbers collide across books -- p.157 is Willpower in the core rulebook and
    something else entirely in the Player's Guide -- so a page-based
    expectation without a book is not actually an expectation.
    """
    # `loc` accepts several verified locations, any of which answers the
    # question. Needed because a term is often described properly in more than
    # one place: the Player's Guide gives each clan a chapter ('Tzimisce > Who
    # Are the Tzimisce?', p.52) *and* a later entry ('Clans and Coteries >
    # Tzimisce', p.188). Pinning one and rejecting the other measured an
    # arbitrary choice between two correct answers, not the tool.
    if exp.get("loc"):
        for book, pages in exp["loc"]:
            if book.lower() not in hit["book"].lower():
                continue
            lo, hi = hit["page"], hit.get("page_end") or hit["page"]
            if any(lo <= p <= hi for p in pages):
                return True
        return False

    if exp.get("book") and exp["book"].lower() not in hit["book"].lower():
        return False
    name = (hit.get("name") or "").lower()
    crumb = (hit.get("breadcrumb") or "").lower()
    if exp["name"] and any(s.lower() in name or s.lower() in crumb
                           for s in exp["name"]):
        return True
    if exp["pages"]:
        lo, hi = hit["page"], hit.get("page_end") or hit["page"]
        if any(lo <= p <= hi for p in exp["pages"]):
            return True
    return False


def at(ranks, k):
    return sum(1 for r in ranks if 0 < r <= k) / len(ranks) if ranks else 0.0


def run(ix, cases, weight=None, dweight=None):
    groups: dict[str, list[int]] = {}
    rows = []
    for q, group, exp in cases:
        hits = ix.search(q, k=5, semantic_weight=weight, definition_weight=dweight)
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


def ablate(ix) -> int:
    """Each pass's contribution, per group, on every question set.

    Turning one pass off at a time is the only way to say what any of them is
    worth. Running everything at once and comparing to the old lexical numbers
    credits whichever pass was added most recently with the whole difference --
    which is exactly what an earlier `--compare` run did, since it toggled the
    semantic pass while leaving the definitions pass on in both columns.
    """
    configs = [("lexical only", 0.0, 0.0), ("+ semantic", None, 0.0),
               ("+ definitions", 0.0, None), ("all three", None, None)]
    sets = [("TUNING", CASES), ("HELD OUT", HELDOUT), ("HELD OUT 2", HELDOUT2),
            ("HELD OUT 3 (supplement answers)", HELDOUT3),
            ("HELD OUT 4 (paraphrase, book+page only)", HELDOUT4),
            ("HELD OUT 5 (paraphrase, supplement answers)", HELDOUT5)]

    for title, cases in sets:
        present = sorted({g for _q, g, _e in cases})
        print(f"\n{title}")
        print(f"{'':16}" + "".join(f"{g[:11] + ' @1/@3':>18}" for g in present))
        for label, sw, dw in configs:
            row = f"{label:16}"
            for g in present:
                groups, _ = run(ix, [c for c in cases if c[1] == g], sw, dw)
                r = groups[g]
                row += f"{at(r,1):>9.0%}{at(r,3):>9.0%}"
            print(row)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--no-semantic", action="store_true",
                    help="lexical only, for a before/after comparison")
    ap.add_argument("--compare", action="store_true",
                    help="run both with and without the semantic pass")
    ap.add_argument("--ablate", action="store_true",
                    help="one line per pass combination, per question group")
    a = ap.parse_args()

    ix = v5index.load(semantic=not a.no_semantic)
    if a.ablate:
        return ablate(ix)
    sets = [("TUNING (weights were chosen on these -- read as optimistic)", CASES),
            ("HELD OUT (used to develop the definitions pass)", HELDOUT),
            ("HELD OUT 2 (written after the pass; nothing tuned on these)",
             HELDOUT2),
            ("HELD OUT 3 (answers are NOT in the core rulebook)", HELDOUT3),
            ("HELD OUT 4 (paraphrase; nothing tuned on these)", HELDOUT4),
            ("HELD OUT 5 (paraphrase; answers are NOT in the core rulebook)",
             HELDOUT5)]

    weights = [(None, "with semantic")] if not a.compare else \
              [(0.0, "lexical only"), (None, "with semantic")]
    for w, label in weights:
        for title, cases in sets:
            g, rows = run(ix, cases, weight=w)
            report(f"{title}  [{label}]", g, rows, a.verbose)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
