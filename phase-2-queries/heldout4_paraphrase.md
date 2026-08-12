# HELD OUT 4 — twelve paraphrase questions

**Status: frozen (commit `5b4362b`), wired into `evaluate.py`, measured
2026-08-12.**

| | hit@1 | hit@3 | hit@5 | recall@20 | recall@50 |
|---|---|---|---|---|---|
| all passes on | 8% | 8% | 8% | 25% | 25% |

Identical on the 19-book corpus it was written against and on the 21-book corpus
after The Fall of London and In Memoriam were added later the same day. **Read
that as "no information", not as "no harm"**: at 8% the set has one question
above the floor, and a set with nowhere to fall cannot demonstrate the absence
of harm. The three sets that *could* move did — tuning keyword 100→93% hit@1,
tuning paraphrase 40→20%, HELD OUT 2 definition 70→60% — so the corpus
expansion was not free.

Flat across all four pass configurations — lexical only, +semantic,
+definitions, all three — so **no retrieval pass this repo has built moves this
set by even one question.** Nine of twelve answers are never retrieved at any
depth up to 50, which is a harsher restatement of the diagnosis behind the
larger-encoder experiment: the constraint is recall, not ranking.

At 8% the set detects gain but not harm. Do not quote it as evidence a change
was harmless.

## One expectation was corrected after the freeze

Question 12 was written against p.116 and is scored against p.115-116. The
defining line — *"Turn: The amount of time needed to take a fairly simple
action"* — opens on p.115, and only its tail lands on p.116. The original
attribution came from reading the raw text of the p.116 page, which begins
mid-sentence; that is the reading-order trap `CLAUDE.md` records.

**It moved the number**, from 0% hit@1 to 8%: the p.115 chunk was already
coming back at rank 1 and the expectation was rejecting it. So the defence is
not that the fix was harmless — it was not — but that the page was wrong on the
book's own evidence, and the correction was decided by reading the chunk's text
before anything was re-run. Same class as the HELD OUT 3 expectations bug that
turned 25% into 100%.

Nothing else was changed. The other eleven questions and all four older sets are
bit-identical before and after.

## The expectations are reachable — checked, not assumed

A set reading 0% is as much a claim to investigate as one reading 100%. Two
checks were run before believing it:

1. **Coverage.** Every target page has documents in the index (`docs=8920`,
   the corpus as it stood when this set was measured; two books were added
   later the same day).
   None of the twelve is unsatisfiable by construction.
2. **Probes.** Each expectation was hit with a deliberately on-vocabulary query
   — *"grappling restrain a foe close combat"*, *"cover dice modifier hard
   cover entrenchment"*. All twelve land between rank 1 and 15. The
   expectations match real documents; the paraphrase misses are real retrieval
   results.

The probes are throwaway diagnostics, not evaluation questions, and no
committed question or expectation was altered in response to one.

## Provenance

Written by Claude on 2026-08-12 by reading the core rulebook's text layer
directly (PyMuPDF, `page.get_text()`). **`ask.py`, `evaluate.py`, `v5index`,
`semantic` and the `v5-rules` MCP tools were not consulted at any point.** The
answers were located by deciding what the rule was, going to the chapter, and
reading the page — not by looking at what the ranker returned. That is the
circularity the project's norms are aimed at, and it is closed.

Two weaknesses that are *not* closed, stated so nobody has to rediscover them:

1. **The author is also the tuner.** I will be the one adjusting retrieval
   parameters against this set. That is weaker independence than a set written
   by Matheus, even though it is not the specific failure mode above.
2. **The phrasing comes from a language model, not from a table.** My sense of
   "how a player would ask" is drawn from the same distribution the embedding
   model was trained on, so these paraphrases may be systematically *easier*
   than real ones. If the measured numbers here are much better than
   HELD OUT's paraphrase group, suspect this before celebrating.

Ten questions from Matheus remain worth writing. This set is a stopgap that
unblocks the bge-base experiment, not a replacement for one.

## Construction

- **Pages nothing has been tuned against.** Every page targeted by TUNING,
  HELD OUT, HELD OUT 2 and HELD OUT 3 was excluded before choosing topics. A
  new held-out set aimed at already-tuned passages is partly spent on arrival.
  **One partial exception, disclosed rather than hidden:** the exclusion was
  done on *page* expectations, and TUNING contains a name-scored keyword
  question, `thin-blood alchemy distillation`, with no page. Any tuning that
  helped it may also have helped question 6 (p.283). Treat that one question's
  result as weaker evidence than the other eleven.
- **Overlap measured, not asserted.** Each record's `overlap` line is the
  output of a script that word-boundary-matches the question's content words
  against the target page's raw text. First run used substring matching and
  reported `rig` as shared because the page contains *triggering*; the numbers
  below are from the corrected run.
- **Every quote verified present** on the page claimed, in the PDF text layer.
  One quote initially failed — `well-integrated` is hyphenated across a line
  break — which is the same de-hyphenation trap recorded in `CLAUDE.md`.
- **Spread by construction, not by measurement.** Some answers sit on pages
  with rare, distinctive vocabulary (True Faith, Lien) and should be reachable
  today; others sit in the corpus's most common vocabulary (blood, hunger,
  damage) where hundreds of pages compete. The set needs both, or it cannot
  show harm as well as gain.

## Known limits of this set

- **All twelve expect core-rulebook answers.** This set therefore *cannot*
  expose a book-selection error — the failure behind 'who is the prince of
  chicago' returning Milwaukee's. It is not a falsifier for anything that
  prefers the core book. A supplement batch is still owed.
- **n=12.** One question is 8 percentage points. Enough to see recall@20 move
  from 56% to something worth keeping; not enough to see anything small.
- **Score on book + page, no name fallback.** Name-substring matching is what
  made the definition group unfalsifiable at 83% before pages were made to
  matter. Numbers here will not be comparable to the older paraphrase rows,
  which is fine — a new instrument is compared against itself.

---

## The questions

```
question   : one of them wants to hold a guy down so he cannot run off
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 301
quote      : "they do no damage, but instead restrain the target"
why        : p.301 is the grappling system under Close Combat -- the roll, what
             winning does, and how the grappled character escapes
overlap    : 5 content words, 1 on the page ("hold"). The rule's own term,
             "grapple", is absent from the question.
```

```
question   : we are getting shot at from across the street, does crouching
             behind a car help
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 302
quote      : "Hard Cover (a car engine block"
why        : p.302 carries the cover table (-2 for none, +/-0 for hard cover)
             and the static Difficulty 1 rule for a stationary target
overlap    : 8 content words, 2 on the page ("car", "shot"). "Cover" is absent.
```

```
question   : my character is already badly hurt and gets hit again, can
             something be permanently broken
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 303
quote      : "After taking damage while Impaired, roll a d10"
why        : p.303 is the Crippling Injury table and the condition that
             triggers it -- taking damage while already Impaired
overlap    : 10 content words, 3 on the page ("again", "broken", "hit").
             "Crippling", "injury" and "impaired" are all absent.
```

```
question   : if someone tears my character apart verbally in front of a crowd,
             does that do anything mechanically
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 305
quote      : "applies the result as damage to Willpower"
why        : p.305 resolves social conflict as damage to Willpower and adds a
             modifier scaled to the interested audience
overlap    : 9 content words, none on the page. The strongest paraphrase here.
```

```
question   : is it easier to catch someone alone in a bad part of town than in
             a rich one
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 308
quote      : "depends on the number of pos"      [ ...sible victims in the area ]
why        : p.308 sets hunting Difficulty by neighbourhood, 2 for a slum or
             the Rack up to 6 for a wealthy one, plus police/crowd modifiers
overlap    : 8 content words, 2 on the page ("alone", "bad"). Neither "hunt"
             nor "feed" appears in the question; the book says "wealthy", the
             question says "rich".
```

```
question   : how does a thin blood cook up one of their potions, and what makes
             it come out strong or weak
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 283
quote      : "All formulae require vitae from the Alchemist"
why        : p.283 is Thin-Blood Alchemy's Characteristics -- the ingredients,
             the Rouse Check to distill, and the successes-to-effect table
overlap    : 8 content words, 4 on the page, all high-frequency corpus terms
             ("blood", "thin", "makes", "weak"). "Alchemy" and "formula" are
             absent.
```

```
question   : can we rig a door handle so another vampire gets burned when they
             grab it
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 275
quote      : "The caster pours their Blood on the object to be warded"
why        : p.275 is the Wards section of Blood Sorcery Rituals -- the size
             limit, when the roll is made, and the Aggravated damage on a win
overlap    : 8 content words, none on the page.
```

```
question   : how can our characters warn off other vampires from a block
             without saying anything out loud
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 322, 323
quote      : "These marks tell Kindred whose"   [ ...turf they're on ]
why        : p.322 introduces the marks (the vampire cant) and p.323 gives the
             dice pools for spotting, creating and persuading with them
overlap    : 8 content words, 4 on the pages ("block", "characters", "other",
             "vampires") -- all corpus-wide common. An earlier phrasing shared
             "sign", "wall" and "kindred" and was rewritten for that reason.
```

```
question   : how do i write down how deep the group's roots go in the streets
             they claim
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 196
quote      : "Each dot in Lien adds one die"
why        : p.196 defines the coterie domain Traits -- Chasse for size and
             hunting Difficulty, Lien for integration, Portillon for security
overlap    : 6 content words, none on the page.
```

```
question   : a priest holds up a cross at my vampire, does anything actually
             happen
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 222
quote      : "They roll Resolve + True Faith in a contest"
why        : p.222 defines True Faith 1-5 and the contest against the vampire's
             Willpower pool, including the damage on a touch
overlap    : 6 content words, 3 on the page ("cross", "vampire", "anything").
             "Faith" is absent from the question.
```

```
question   : the break-in has three separate obstacles, do they roll once for
             each or is there a system for the whole job
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 294
quote      : "requiring a certain number of wins"
why        : p.294 gives the extended-test variants -- series, hard extended
             and cascading -- of which the series test is the one that models a
             task with a fixed set of components
overlap    : 10 content words, 4 on the page ("once", "roll", "three",
             "whole"). "Extended" and "test" are absent from the question.
```

```
question   : how much game time passes while everybody takes one action each
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 115, 116   [corrected from 116 -- see the note at the top]
quote      : "Turn: The amount of time needed to take a fairly simple action"
why        : p.115 defines the turn as elastic rather than fixed; the sentence
             finishes on p.116 ("longer to buy someone a drink than to fire a
             gun"), which is why the first attribution was wrong
overlap    : 7 content words, 3 on the page ("game", "time", "takes").
             "Turn" is absent from the question.
```
