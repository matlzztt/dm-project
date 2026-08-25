# HELD OUT 5 — twelve supplement paraphrase questions

**Written 2026-08-12 against the brief in
[`docs/tool/writing-a-question-set.md`](../docs/tool/writing-a-question-set.md). Frozen
by commit `415be6e` before the first measurement.**

## Measured, 2026-08-12

| | hit@1 | hit@3 | recall@20 | recall@50 |
|---|---|---|---|---|
| lexical only | 0% | 0% | — | — |
| + semantic | 0% | 0% | — | — |
| + definitions | 0% | 0% | — | — |
| **all three** | **0%** | **0%** | **25%** | **25%** |

**Zero, flat across all four pass configurations.** Nine of the twelve answers
are never retrieved at any depth up to 50; the three that are reached come back
at ranks 5, 16 and 18. No retrieval pass this repo has built moves this set by
a single question, which is the same result HELD OUT 4 gives and the same
diagnosis: **the binding constraint is recall, not ranking.** Two independent
sets now say so.

**At 0% this set detects gain and cannot detect harm.** It is on the floor,
with nowhere left to fall — the exact property that made HELD OUT 3's original
25% worthless as evidence of no harm. Do not quote "HELD OUT 5 unchanged" as
evidence a change was harmless.

### The 0% was investigated before it was reported

A set reading 0% is as much a claim to investigate as one reading 100%. Both
checks the norms require were run, after the freeze, changing nothing:

1. **Reachable.** `check_question_set.py HELDOUT5` reports every expectation
   satisfied by real indexed documents (3 to 15 each), and `problems=0`. None
   of the twelve is unsatisfiable by construction.
2. **Probes.** Each expectation was hit with a deliberately on-vocabulary query
   — *"winding back the clock memoriam traits past discipline dot"*,
   *"institution of blood marriage vitae consecrate regnae"*. **All twelve
   reach their answer**, eleven of them in the top two results. The documents
   are there and the expectations match them; the paraphrase misses are real
   retrieval results.

The probes are throwaway diagnostics, not evaluation questions. No committed
question or expectation was altered in response to one.

### What the top results were instead

Worth recording, because it says what kind of failure this is. Question 1
("who actually calls the shots in a city where there is no prince") returns
*The Fall of London* p.213, a section titled **"No Prince"** — a heading match
in the wrong book, with the right answer sitting at rank 5. Question 9 ("who
runs the kindred in chicago now") does not reproduce the Milwaukee failure
under this phrasing, but it returns *Chicago by Night* p.79 "The Collar" and
puts Prince Jackson's entry at rank **18**: right book, wrong page, far down.
Questions 5 and 12 both return *Camarilla* p.179 "THE THIN-BLOODED", which is
about thin-bloods generally rather than either specific rule.

That is the shape of the problem across the set — the ranker lands in the right
neighbourhood of the corpus and does not find the page that carries the rule.

## Which gap this fills

Gap 1 of the brief, the largest one: **every HELD OUT 4 answer is in the core
rulebook**, so nothing in `evaluate.py` could expose a *book-selection* error —
the known failure where *"who is the prince of chicago"* returns Milwaukee's
prince from *Let the Streets Run Red* at high confidence while *Chicago by
Night* names Prince Jackson.

All twelve answers here are printed **only in a supplement**, across eight
books: Anarch, Player's Guide, Cults of the Blood Gods, Blood Sigils, In
Memoriam, Blood-Stained Love, Chicago by Night, The Fall of London and
Camarilla. That gives the set the falsifier property HELD OUT 3 has for
definitions, one group over: a core-book preference that is too aggressive —
`CORE_BOOK_BONUS` today, anything like it later — breaks these visibly instead
of quietly.

**Question 9 is the known failure itself**, written as a player would ask it.
It is the single most direct test in the file.

## Provenance

Written by Claude by reading the eight books' text layers directly (PyMuPDF,
`page.get_text()`), page by page. **`ask.py`, `evaluate.py`, `v5index`,
`semantic`, `mcp_server.py` and the `v5-rules` MCP tools were not consulted at
any point while choosing questions or locating answers.** The method was the
one the brief prescribes: decide what the rule is, go to the book's outline,
read the page, confirm it defines rather than mentions.

Two circularities are closed and one is not:

- **Closed:** the answers do not come from what the ranker returned.
- **Closed:** no expectation was changed after seeing a retrieval result. The
  three questions that were rewritten (4, 7, 8) were rewritten *before the
  freeze* in response to `check_question_set.py`, which reads corpus word
  statistics and never runs the ranker.
- **Not closed:** the author is also the tuner, and the phrasing comes from a
  language model rather than from a table. My sense of "how a player asks" is
  drawn from the same distribution the embedding model was trained on, so these
  paraphrases may be systematically easier than real ones. Ten questions from
  Matheus remain the thing this cannot substitute for.

One disclosure about method. The brief says to draft the questions before
opening the books, and the topics were drafted blind — the draft list is
reproduced at the bottom. Two of them did not survive contact with the page and
were narrowed rather than dropped:

- **Question 7** was drafted as "run a scene from years ago and have it change
  what is true now". In Memoriam p.137 says outright that the core rulebook
  carries basic Memoriam rules too, which would have made the question
  answerable from the core book and destroyed the falsifier property. The
  question was narrowed to the sub-rule that is supplement-only — how a
  character's Traits differ in the past, p.138.
- **Question 11** was drafted as "is there a government agency hunting us, what
  is it called", aimed at Camarilla p.74. The core rulebook defines the Second
  Inquisition (p.360), so that expectation would have rejected a defensible
  core answer — the too-strict error that made HELD OUT 3 read 25%. Replaced
  with Blood Marriage, Camarilla pp.95–96, which the core book does not carry.

Both changes were decided by reading the pages, not by running anything.

## Checks run before the freeze

**Every quote was verified present** on the printed page claimed, in the PDF
text layer, with whitespace normalised and curly quotes folded — and nothing
else relaxed. One quote failed that check and was replaced rather than
normalised away: Camarilla p.74's *"the Second Inquisition operates under the
rubric of"* straddles a hyphenated line break (`Sec-\nond`), which is the
de-hyphenation trap `CLAUDE.md` records.

**`check_question_set.py HELDOUT5` reports `problems=0`** — no `UNREACHABLE`,
no `COLLIDES`, no overlap flags. Reach per question, in order: 5, 12, 3, 14, 4,
7, 3, 5, 15, 5, 7, 6 documents. Adding the set introduced no collision into any
older set; the pre-existing collisions on core p.226 and p.314 are between
TUNING, HELD OUT and HELD OUT 2 and are unchanged.

Three questions were rewritten in response to that checker, before the freeze:

| # | Was | Flag | Now |
|---|---|---|---|
| 4 | "how does my necromancer carry out one of those rites over a corpse…" | `SHARES-HEADING` (*corpse*), `SHARES-RARE-TERMS` (*necromancer* df=72, *corpse* df=135) | "what does one of them roll to work the death magic…" |
| 7 | "…as capable **back** then as they are now" | `SHARES-HEADING` (*back*, from *Winding Back the Clock*) | "…as capable **in that scene** as they are now" |
| 8 | "…fallen for a **supporting character** i play, how am i **supposed** to run that" | `SHARES-RARE-TERMS` (*supporting* df=192, *supposed* df=123) | "…fallen in love with someone i play, how do i handle that at the table" |

## Construction

- **Difficulty spread by construction, not by measurement.** Three answers sit
  on pages with rare, distinctive vocabulary and ought to be reachable today —
  the Wheel of Misfortune (Blood Sigils p.81), Threat Levels (Fall of London
  p.27) and Blood Marriage (Camarilla pp.95–96). The rest sit in the corpus's
  most crowded vocabulary (blood, play, city, prince, mortals), which is where
  the real weakness is. A set made only of the first kind cannot show harm; one
  made only of the second cannot show gain.
- **Question 4 uses `loc`, not a single page.** The general Oblivion Ceremony
  rules are printed twice in near-identical terms — Cults p.208 and Player's
  Guide p.91 — and both were read. Pinning one and rejecting the other is
  exactly the expectations bug that made HELD OUT 3 read 25% when it was really
  100%.
- **Scored on book + page with no name fallback**, as HELD OUT 4 is. Numbers
  here are therefore not comparable to the paraphrase rows in TUNING or HELD
  OUT, which do have a name fallback. An instrument is compared against itself.
- **Eight different books**, so no single book's extraction quality dominates
  the score. Two of the twelve target The Fall of London and In Memoriam, which
  entered the corpus on 2026-08-12; if those two behave differently from the
  rest, that is worth knowing on its own.

## Known limits

- **n=12. One question is 8 percentage points.** Enough to see recall@20 move
  by a real amount; not enough to see anything small.
- **Boston by Night is not sourced from**, as the brief requires — it extracts
  at 60% and is out of the corpus.
- **Two questions are lore, not mechanics** (9, and to a degree 1). A lore
  question is a fair thing to ask this tool — the corpus is the books — but it
  tests a different retrieval problem from a rules question, and the two should
  not be read as one number if they diverge.
- **Reach varies by a factor of five** (3 documents for question 7, 15 for
  question 9). A question whose expectation is satisfied by many chunks is
  easier to hit by luck than one satisfied by three, and the per-question
  results should be read with that in mind rather than only the group average.
- **What it cannot detect:** whether the phrasing is realistic. Every question
  here was written by the same kind of model that encodes the corpus.

---

## The questions

```
question   : who actually calls the shots in a city where there is no prince
type       : paraphrase-supplement
book       : Anarch
page(s)    : 39
quote      : "a Baron is still a strong Anarch who controls territory"
why        : p.39 is where the Anarch Movement's authority is defined -- gangs,
             and the two kinds of Baron: one holding a neighbourhood or a single
             building, one holding a whole city like a Prince
overlap    : 4 content words, 2 on the page ("city", "prince"). "Baron",
             "anarch", "territory" and "domain" are all absent from the question
```

```
question   : one of my players wants to play the human servant instead of a
             vampire, how do we build them
type       : paraphrase-supplement
book       : Player's Guide
page(s)    : 139, 140, 141, 142
quote      : "Ghouls can never purchase actual dots in Disciplines"
why        : "Creating a Ghoul Character" runs pp.139-142 -- concept, the Quick
             Skills methods, the level-1 Discipline power from the domitor, 7
             points of Advantages, Humanity 7. The core rulebook explains what
             a ghoul is; it does not build one as a player character
overlap    : 6 content words, 1 across the four pages ("play"). "Ghoul",
             "domitor" and "retainer" are absent from the question
```

```
question   : she wants a crowd of mortals who worship her, what does she
             actually need to pull that off
type       : paraphrase-supplement
book       : Cults of the Blood Gods
page(s)    : 176
quote      : "a cult requires three things: people, money, and time"
why        : p.176 opens "How to Build a Cult" and states the three
             requirements, then what each is for -- people to convert, time to
             convert them, money to house and feed them
overlap    : 9 content words, 1 on the page ("need"). "Cult" is absent, which
             matters: it is the section's own heading
```

```
question   : what does one of them roll to work the death magic, and what does
             it cost to do it
type       : paraphrase-supplement
book       : Cults of the Blood Gods p.208 *or* Player's Guide p.91
page(s)    : loc -- Cults 208, Player's Guide 91
quote      : "requires a Rouse Check, five minutes per level to cast"
why        : both books print the general Oblivion Ceremony system in near
             identical words: a Rouse Check, five minutes per level, and a
             Resolve + Oblivion test at Difficulty = level + 1. Both were read;
             both are accepted, because either answers the question
overlap    : 5 content words, 4 on the Cults page ("cost", "death", "roll",
             "work") -- all high-frequency corpus terms. "Ceremony",
             "Oblivion" and "necromancer" are absent. An earlier phrasing used
             "necromancer" and "corpse" and was flagged for both
```

```
question   : one of the full-blooded ones drank the thin-blood's brew, is there
             a downside for them
type       : paraphrase-supplement
book       : Blood Sigils
page(s)    : 81
quote      : "the Storyteller rolls a die and consults the Wheel of Misfortune
             Table"
why        : p.81's "Side Effects" is what happens when a non-thin-blood drinks
             a formula -- the roll, and the table from Regurgitation through
             Blood Swoon, Frenzy and Discipline Dysfunction
overlap    : 8 content words, 2 on the page ("blooded", "thin"), both among the
             corpus's commonest. "Formula", "alchemy" and "side effect" are
             absent
```

```
question   : how do i decide how much trouble it should be to track down a rare
             ingredient
type       : paraphrase-supplement
book       : Blood Sigils
page(s)    : 43
quote      : "the best way to determine how complicated finding and"
             [ ...obtaining a desired working or ingredient should be ]
why        : p.43's "Setting Your Terms" answers it with a scale of narrative
             time -- offscreen, a test, a scene, a session, a story -- rather
             than with a Difficulty
overlap    : 5 content words, 1 on the page ("ingredient"). "Rarity",
             "component" and "narrative" are absent
```

```
question   : we want to play out something that happened eighty years ago, is
             my character as capable in that scene as they are now
type       : paraphrase-supplement
book       : In Memoriam
page(s)    : 138
quote      : "subtract a dot in one Discipline for roughly every 50 years"
why        : p.138's "Winding Back the Clock" is the rule for a past-scene
             character: Attributes and Skills unchanged, one Discipline dot per
             ~50 years, Advantages at the Storyteller's discretion. p.137 says
             plainly that the *basic* Memoriam rules are in the core rulebook,
             which is why the question targets this page and not that one
overlap    : 9 content words, 6 on the page ("happened", "now", "play",
             "scene", "want", "years") -- every one of them corpus-wide common.
             "Memoriam", "flashback" and "Discipline" are absent
```

```
question   : one of them has fallen in love with someone i play, how do i
             handle that at the table
type       : paraphrase-supplement
book       : Blood-Stained Love
page(s)    : 48
quote      : "There are a few different approaches and you can choose the right
             one"
why        : p.48's "Relationships" is the Storyteller-facing answer -- Let Them
             Be Happy, Internal Problems, External Problems, Destroy -- for a
             player character in a relationship with a supporting character
overlap    : 6 content words, 3 on the page ("has", "love", "play"). An earlier
             phrasing used the book's own terms "supporting character" and was
             flagged for it
```

```
question   : who runs the kindred in chicago now
type       : paraphrase-supplement
book       : Chicago by Night
page(s)    : 209
quote      : "Epitaph: Prince of Chicago, The New Face of the"  [ ...Camarilla ]
why        : p.209 is KEVIN JACKSON's entry, which is where Chicago by Night
             names the current Prince. This is the question the tool is known
             to get wrong -- it has returned Milwaukee's prince from Let the
             Streets Run Red at HIGH confidence -- so it is the most direct
             test in the set
overlap    : 3 content words, 1 on the page ("chicago"), which is unavoidable
             in a question about Chicago and is not in the answer's heading.
             "Prince" is absent from the question on purpose
```

```
question   : how do i track how much attention the authorities are paying to us
             as things go wrong
type       : paraphrase-supplement
book       : Fall of London
page(s)    : 27, 28
quote      : "a series of Threat Levels corresponding to the escalation of"
             [ ...Operation Antigen in the city ]
why        : pp.27-29 define the Threat Level ladder, 0 Baseline to 5 Disaster,
             with the recommendation to raise it a step every other chapter.
             The core rulebook has the Masquerade and the Second Inquisition
             but no escalation track
overlap    : 6 content words, 2 on the pages ("attention", "authorities").
             "Threat", "level", "hunter" and "Inquisition" are absent
```

```
question   : is there any custom of two of us being formally wed to seal a pact
             between elders
type       : paraphrase-supplement
book       : Camarilla
page(s)    : 95, 96
quote      : "share at least a single dose of vitae with each other to
             consecrate"    [ ...the marriage ]
why        : pp.95-96, "The Institution of Blood Marriage", is where the
             practice is described: permission from the regnae, a shared dose
             of vitae, and its use in sealing treaties and mergers
overlap    : 7 content words, 2 on the pages ("between", "formally").
             "Marriage", "blood" and "vitae" are absent from the question
```

```
question   : can one of the weak-blooded ever become a proper vampire, or go
             back to being alive
type       : paraphrase-supplement
book       : Player's Guide
page(s)    : 132
quote      : "The choice between walking back to the sun and losing their
             immortality"
why        : p.132's "Blood Destiny" is the thin-blood's two long-term ends --
             Finding The Sun and Strengthening the Blood -- and says both are
             decade-scale goals, best run as a Project
overlap    : 7 content words, 2 on the page ("back", "ever"). "Thin-blood",
             "destiny", "Golconda" and "diablerie" are absent
```

---

## The blind draft

Reproduced so the ordering can be audited. Topics were written before any PDF
was opened; the pages were found afterwards.

```
 1. my crew wants to run a few blocks and actually be the ones in charge there,
    how does that work when there is no prince      -> Anarch, barons     [kept]
 2. two of the characters are falling for each other, is there a system for
    playing that out                        -> Blood-Stained Love         [kept]
 3. i want to run a scene from years ago and have it change what is true now
                                            -> In Memoriam        [kept, narrowed]
 4. one of them wants to make up a brand new ritual of their own
                                            -> Blood Sigils p.81  [dropped; the
       same page's Wheel of Misfortune was taken instead, because "ritual"
       is the section's own heading word]
 5. someone wants to sell vampire blood to other vampires as a business
                                            -> Blood Sigils       [became q6,
       the buying side, which is where the system is]
 6. my player wants to gather followers who worship them            -> Cults [kept]
 7. can a character talk to somebody who is already dead    -> Cults ceremonies
                                                                    [kept as q4]
 8. a mortal has been drinking our blood for months and cannot stop
                                            -> Gehenna War        [dropped; no
       defining passage found that the core rulebook does not also cover]
 9. who actually runs the vampires in chicago    -> Chicago by Night       [kept]
10. the government found out about us and started hunting
                                            -> Fall of London     [kept, as the
       Threat Level ladder rather than as history]
11. how do rival crews settle who feeds where -> Let the Streets Run Red [dropped;
       the book's feeding material is scenario prose, not a defining passage]
12. my thin-blood wants their tattoos to actually do something   [dropped, no
       such rule found]
13. what do the vampires who refuse both sides call themselves     [dropped]
14. one player wants to be the kind of predator who preys on the dying
                                            -> Player's Guide p.107   [dropped;
       replaced by the two Player's Guide questions that are further from a
       heading, ghoul creation and Blood Destiny]

Dropped before checking, for collision with an existing set: the Beckoning
(HELD OUT 3), the Rack (HELD OUT 3), any clan write-up (HELD OUT 3),
herd / domain / boon / prestation (HELD OUT and HELD OUT 2).
```
