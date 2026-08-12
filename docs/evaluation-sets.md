# The evaluation sets — how they work, and how inclusion decided their numbers

**Last measured 2026-08-12** against the 21-book corpus (10,110 documents) with
`bge-small-en-v1.5`. Reproduce everything here with:

```bash
cd phase-2-queries && python3 evaluate.py --ablate
```

This document exists because almost every number this project has been wrong
about was wrong for the same reason: **something was included in, or excluded
from, either the corpus or the definition of a correct answer, and the metric
moved without the retriever changing at all.** A number produced that way is
not a measurement of the tool. It is a measurement of the question set.

`CLAUDE.md` has the standing rules. This is the worked history behind them.

---

## 1. What the sets are

Five sets, 80 questions. They exist in sequence rather than in parallel, because
each one was created to replace the credibility of the one before it.

| Set | n | Groups | Written to | Spent on |
|---|---|---|---|---|
| **TUNING** | 20 | 15 keyword, 5 paraphrase | judge retrieval at all | `NAME_BOOST`, `PHRASE_BOOST`, `PREFIX_BOOST`, `SEMANTIC_WEIGHT` |
| **HELD OUT** | 30 | 9 keyword, 9 paraphrase, 12 definition | judge the semantic pass | the definitions pass (its `definition` group only) |
| **HELD OUT 2** | 10 | definition | judge the definitions pass | `CORE_BOOK_BONUS` |
| **HELD OUT 3** | 8 | definition-supplement | falsify `CORE_BOOK_BONUS` | nothing yet |
| **HELD OUT 4** | 12 | paraphrase | judge bge-base | nothing yet |
| **HELD OUT 5** | 12 | paraphrase-supplement | catch a book-selection error | nothing yet |

**A set is spent the moment it is used to choose a parameter.** Not corrupted,
not useless — but it can no longer answer "does this generalise", because the
parameter was chosen to make that set look good. TUNING was fitted first; HELD
OUT was written to check it and then itself became fitted when the definitions
pass was developed against it; and so on. The ordering is the whole point, and
it is why `evaluate.py` prints them separately and never totals them.

The current state: **HELD OUT 3, HELD OUT 4 and HELD OUT 5 are the unspent
sets.** Judge a retrieval change by those, then write another.

### The groups mean different things

- **keyword** — the question shares vocabulary with the answer. Lexical search
  should find these; if it does not, something is broken.
- **paraphrase** — the question is in a player's words and shares little or no
  vocabulary with the answer. This is the one real weakness and the reason the
  embedding pass exists.
- **definition** — asks what a term *means*. Its failure mode is distinct: the
  corpus mentions `Rouse Check` in 416 documents, and a page that *uses* a term
  is genuinely similar to a question *about* it, so both BM25 and embeddings
  rank users of the term alongside its definition.
- **definition-supplement** — definitions the core rulebook does not contain.
  Exists as a **falsifier**, not as coverage. See §4.
- **paraphrase-supplement** — a paraphrase question whose answer is printed
  only in a supplement. The same falsifier logic applied to the harder group:
  a core-book preference cannot fail against a set that expects core answers,
  and every HELD OUT 4 answer is in the core book.

---

## 2. How an answer is judged correct

`evaluate.matches()` supports three regimes, and **which regime a set uses moves
its score more than any retrieval change ever has.**

| Regime | Rule | Used by |
|---|---|---|
| name **or** page | a result matches if its name/breadcrumb contains any expected substring, *or* its page span covers an expected page | TUNING, HELD OUT keyword + paraphrase |
| book **and** page, no name | only the printed page in the named book counts | all definition groups, HELD OUT 4 |
| `loc` | several (book, pages) locations, any of which is correct | HELD OUT 3 |

Two facts about page numbers make the `book` field non-optional: printed pages
collide across books (p.157 is Willpower in the core rulebook and something else
entirely in the Player's Guide), and a chunk carries a *span*, so `page` and
`page_end` both matter.

---

## 3. Inclusion and exclusion on the expectation side

These are cases where **nothing about the retriever changed** and the number
moved anyway, because what counts as a correct answer changed.

### 3.1 Name fallback made the definition group unfalsifiable — 83% → 33%

As first written, the definition group accepted a name-substring match. It
reported **83% hit@1 for lexical search alone**, which should have been
implausible on its face. Inspecting what it had actually counted:

| Question | Matched | Should have matched |
|---|---|---|
| what is a touchstone | *Stains from Touchstone Actions*, p.240 | *Touchstones*, p.173 |
| what is a haven | a Player's Guide merits section | p.188 |
| what does humanity mean | the torpor table, p.241 | p.236-237 |

Every one contains the word. None is the definition. Scoring on book **and**
page with no name fallback dropped the group to a real **33%** hit@1 lexically.

A 50-point swing, entirely from the definition of "correct". This is why
HELD OUT 4 uses book+page: it inherits the fix rather than repeating the
mistake, at the cost of not being comparable to the older paraphrase rows.

*(`CLAUDE.md` records this drop as 83→33% and `phase-2-queries/README.md` as
→42%; they were written against different pass configurations at different
times. 33% is what lexical-only measures today.)*

### 3.2 Too *few* accepted answers sank HELD OUT 3 — 25% → 100%

The opposite error, and it went undetected longer because a low number looks
like honest bad news.

HELD OUT 3 read **25% hit@1** and was written up in three places as the corpus's
weakest area. The bug was in the expectations. The Player's Guide describes each
clan **twice** — a dedicated chapter (`Tzimisce > Who Are the Tzimisce?`, p.52)
and a later `Clans and Coteries` entry (p.188) — and the Companion, Camarilla and
Anarch each carry their own write-ups. The expectation pinned one and rejected
the rest, so the ranker was returning *the better of two correct answers* and
scoring zero for it. With every verified location accepted via `loc`, the set
reads **100%**.

**Consequence for anything built on it:** "`CORE_BOOK_BONUS` leaves HELD OUT 3
untouched at 25%" had been recorded as evidence of no harm. It was not evidence
of anything. A set sitting near zero has nowhere left to fall, so "unchanged"
carries no information. Only once the set genuinely sat at 100% did leaving it
unchanged mean something.

### 3.3 One wrong page number was 8 points of HELD OUT 4 — 0% → 8%

HELD OUT 4 question 12 asks *"how much game time passes while everybody takes
one action each"*. It was attributed to p.116. The defining line — *"Turn: The
amount of time needed to take a fairly simple action"* — opens on **p.115**;
only its tail lands on p.116. The attribution was read off the raw text of the
p.116 page, which begins mid-sentence, which is the reading-order trap
`CLAUDE.md` records for extraction and which applies just as well to a human
reading a page.

The p.115 chunk was already coming back at **rank 1** and the expectation was
rejecting it. Correcting the page moved the set from 0% to 8% hit@1.

**The fix was not harmless, and saying so is the point.** The defence is not
"it changed nothing" — it is that the page was wrong on the book's own evidence
and the correction was decided by reading the chunk before anything was re-run.

---

## 4. Inclusion and exclusion on the corpus side

Here the questions and the scoring stayed fixed and the *data* changed.

### 4.1 Adding books costs paraphrase — twice, measured

| Corpus | tuning paraphrase @3 | held-out paraphrase @3 |
|---|---|---|
| 5 books | 80% | 33% |
| 19 books | 40% | 11% |

More documents, more competition, and the near misses get nearer. Definitions
were recovered afterwards by `CORE_BOOK_BONUS`; **paraphrase never was.**

The second expansion, 2026-08-12, was smaller and measured the same way:

| | 19 books | 21 books |
|---|---|---|
| tuning keyword @1 | 100% | **93%** |
| tuning paraphrase @1 / @3 | 40% / 60% | **20% / 40%** |
| HELD OUT 2 definition @1 | 70% | **60%** |
| everything else | — | unchanged |

Three single-question moves, all downward. Adding correct, well-extracted data
made retrieval measurably worse, which is not a bug — it is the cost of coverage
and it should be quoted whenever coverage grows.

**HELD OUT 4 did not move, and that is not evidence it was unharmed.** At 8% it
has one question above the floor. Same trap as §3.2, one level along.

### 4.2 Data excluded on purpose, and what each exclusion is worth

| Excluded | Amount | Why |
|---|---|---|
| Flagged stat blocks | 14 of 828 | Quarantined means not shipped as fact |
| Boston by Night | a whole book | Extraction recovers only 60.1% of its text layer |
| Unmappable pages | 3 pages | >20% of the text layer is characters PyMuPDF cannot map |
| Fiction (`flavour`) | 521 documents | Indexed, but excluded from results by default |

The stat block filter has its own cautionary history: it once excluded **51 of
679** blocks, of which 17 were false positives from a check that tested V5's
proper nouns (`Lodin`, `Banu Haqim`, `Adahy`) against English word frequency.
Because a flag removes a record from search, **a check that fires wrongly costs
real coverage** — that check was wrong every time it fired and was deleted
rather than tuned.

Boston is the live example of the same judgement in the other direction.
Including it would raise the book count and make `coverage()` declare it
covered while two fifths of it was missing. Excluding it keeps the gap visible
and named.

### 4.3 Recovering 44,423 characters changed the measured numbers by nothing

The 2026-08-01 chunker fix recovered text the old chunker had silently dropped
1,756 times across the corpus — inline italic emphasis was splitting sentences
and any fragment under 120 characters was discarded.

It moved the tuning set (keyword 87→100% hit@1, paraphrase 20→40%) and left
**all three held-out sets bit-identical.**

Read that the way this project insists: the tuning set is fitted, so its
improvement is not evidence. The honest summary is that a real correctness fix
changed retrieval quality *not at all* where it could be honestly measured.
It was worth doing because the text was missing, not because the numbers moved.

---

## 5. Inclusion and exclusion on the ranker side

### 5.1 Ablate one pass at a time, or attribute the change to the wrong thing

`--compare` toggles only the semantic weight and leaves the definitions pass on
in both columns. Used that way it once appeared to show the definitions pass was
worthless on unseen questions. `--ablate` turns one pass off at a time and is
the only mode that attributes anything. Use it.

### 5.2 `CORE_BOOK_BONUS` — what a falsifier is for

Every definition question except HELD OUT 3's expects a core-rulebook answer. A
rule that prefers the core book therefore **cannot fail** against them; measured
only there, any value looks fine. HELD OUT 3 names things only supplements
define — Lasombra, the Beckoning, the Rack — so an over-aggressive core
preference breaks it visibly.

Result: core definitions 60 → 70% hit@1 while HELD OUT 3 stayed at 100%. That
combination is evidence. Either number alone is not.

### 5.3 bge-base — the experiment that was defined so it could fail

Judged on `recall@20`, specified in advance, precisely so a flattering hit@3
could not be quoted instead.

| set / group | small @1/@3 | small recall@20 | base @1/@3 | base recall@20 |
|---|---|---|---|---|
| TUNING / keyword | 93% / 100% | 100% | 80% / 100% | 100% |
| TUNING / paraphrase | 20% / 40% | 80% | **40% / 60%** | 80% |
| HELD OUT / definition | 67% / 100% | 100% | 67% / 100% | 100% |
| HELD OUT / keyword | 100% / 100% | 100% | 100% / 100% | 100% |
| HELD OUT / paraphrase | 0% / 11% | 33% | 0% / 11% | 33% |
| HELD OUT 2 / definition | 60% / 100% | 100% | **70%** / 100% | 100% |
| HELD OUT 3 / supplement | 100% / 100% | 100% | 100% / 100% | 100% |
| HELD OUT 4 / paraphrase | 8% / 8% | 25% | 8% / 8% | 25% |

`recall@20` is identical on all eight rows — nothing new retrieved anywhere.
The paraphrase gain is on the **fitted** set; on the two unspent paraphrase sets
the models are bit-identical. Rejected.

Had it been judged on hit@1 it would have looked like a 20-point paraphrase win.
The metric was chosen before the result existed, which is the only reason that
distinction survived contact with a nice-looking number.

---

## 6. Current numbers

All passes on, 21 books, `bge-small-en-v1.5`, 2026-08-12.

| Set / group | hit@1 | hit@3 | recall@20 |
|---|---|---|---|
| TUNING / keyword | 93% | 100% | 100% |
| TUNING / paraphrase | 20% | 40% | 80% |
| HELD OUT / keyword | 100% | 100% | 100% |
| HELD OUT / definition | 67% | 100% | 100% |
| HELD OUT / paraphrase | 0% | 11% | 33% |
| HELD OUT 2 / definition | 60% | 100% | 100% |
| HELD OUT 3 / supplement | 100% | 100% | 100% |
| HELD OUT 4 / paraphrase | 8% | 8% | 25% |
| HELD OUT 5 / paraphrase-supplement | 0% | 0% | 25% |

**HELD OUT 5 (2026-08-12) is on the floor, and it was investigated before it
was reported.** Every expectation is reachable (`check_question_set.py` reports
`problems=0`) and an on-vocabulary probe reaches all twelve answers, eleven of
them in the top two results — so the zero is a real retrieval failure and not a
broken instrument. Nine of the twelve answers are never retrieved at any depth
up to 50. It is flat across all four pass configurations, exactly as HELD OUT 4
is, which makes **two independent sets saying the constraint is recall rather
than ranking.** At 0% it can show a gain and cannot show a harm.

**The keyword rows are a property of the questions, not the tool.** All nine
held-out keyword questions are near-exact heading matches (`messy critical`,
`obfuscate`), so lexical search was always going to find them. 100% that cannot
fail measures nothing, and rewriting that set so it *can* fail is outstanding
work.

---

## 7. How to read a number here

1. **A metric you tuned against is not evidence.** Quote the newest unspent set.
2. **Treat 100% as a claim to investigate.** Three separate 100%s in this project
   turned out to be checks that could not return a negative.
3. **Treat a floor the same way.** A set near 0% can show a gain and cannot show
   a harm. Check for headroom before reading "unchanged" as "unharmed".
4. **Ask what the expectation accepts**, in both directions — too generous
   (§3.1) and too strict (§3.2) both produce confident nonsense.
5. **Ask what changed in the corpus.** A document count can stay identical while
   the text changes; compare `semantic.fingerprint()`, not the count.
6. **Attribute with `--ablate`, never `--compare`.**
7. **Decide the deciding metric before you look at the result** (§5.3).

`check_question_set.py` mechanises the parts of this that can be mechanised:
whether every expectation is reachable, whether a "paraphrase" question shares
rare words or heading words with its own answer, and whether it targets a page
another set already expects.
