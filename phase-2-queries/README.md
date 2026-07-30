# Phase 2 — Query interface

Retrieval over the Phase 1 corpus. **3,751 documents** in one index: Discipline
records, stat blocks, verified tables and prose chunks from all five mechanics
books. Hybrid: BM25 over five weighted passes, fused with an embedding pass.

## Install

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU wheel, ~250 MB
pip install sentence-transformers
```

The CPU index matters: the default PyPI `torch` bundles CUDA and pulls ~2.5 GB
for no benefit here, since 4,443 vectors encode once and only the query is
embedded at query time.

## Run

```bash
python3 v5index.py                    # build the lexical index (~3s)
python3 semantic.py                   # embed the corpus  (~6 min, once)
python3 ask.py "how does hunger frenzy work"
python3 ask.py "quell the beast" --kind power
python3 ask.py "blood potency" --full          # full text and table markdown
python3 ask.py "tremere" --book "player's guide" -k 5
python3 evaluate.py --compare         # measured quality, not vibes
```

`semantic.py` is optional. Without `vectors.npz` the index loads and answers
lexically instead of failing, so the tool still works on a machine that has
never downloaded a model.

Every result carries a citation — book and printed page — because at the table
the point is to find the rule, not to take a tool's word for it. Results also
say **which pass found them** (`[keyword+meaning: kw #11, sem #6]`), so a
suspicious hit can be attributed rather than guessed at: `keyword only` on a
paraphrase question is a standing hint that the match may be a vocabulary
coincidence.

| File | Purpose |
|---|---|
| `v5index.py` | Loads the corpus, builds the BM25 index, fuses the two passes |
| `semantic.py` | Embeds the corpus; cosine pass at query time |
| `ask.py` | Command-line query, formatted per content kind |
| `evaluate.py` | Tuning and held-out question sets with expected answers |

## What's indexed

| Kind | Count |
|---|---|
| prose | 2,978 |
| power / ritual / formula | 313 |
| flavour (fiction) | 199 |
| npc | 143 |
| sidebar | 73 |
| table | 24 |
| discipline | 11 |
| outcome_table | 10 |

Fiction is indexed but excluded from results by default: useful for tone, noise
for a rules lookup.

## Scoring

BM25 over four separate passes, because where a term appears matters as much as
how often:

| Pass | Weight | Why |
|---|---|---|
| body text | 1.0 | baseline |
| name + breadcrumb | 3.0 | rules lookups are usually lookups *by name* |
| stat block fields | 1.6 | `Cost:`, `System:` etc. are the answer for powers |
| adjacent word pairs | 3.5 | V5's vocabulary is two-word terms |
| heading stem prefix | 2.0 | reaches a definition whose heading is worded differently |

The last two came out of failures rather than theory:

**Bigrams.** *"What does a Rouse Check do"* returned a sidebar called "The OK
Check In". V5's vocabulary is overwhelmingly two-word terms — Rouse Check,
Blood Potency, Blood Bond, Predator Type — whose individual words are so common
across the corpus that they carry almost no IDF. Indexing adjacent pairs lifted
paraphrase hit@3 from 40% to 60% and keyword hit@1 from 73% to 80%.

**Prefix matching on headings.** A definition lives under a heading whose
wording rarely matches the question: the Rouse Check is defined under *Rousing
the Blood*. Matching the first four characters of heading tokens bridges
`rouse` → `rousing`, `frenzy` → `frenzying`. Keyword hit@3 went 93% → 100%.

## The semantic pass

`bge-small-en-v1.5` (384 dims, 4,443 vectors, 6.3 MB) over the same 3,751
documents. Three decisions were not obvious:

**Embed the name and breadcrumb with the body.** A power's identity is its
name; its body is mechanics prose that reads like every other power's. *Quell
the Beast* is the part of that record a question about calming a vampire can
actually reach.

**Window rather than truncate.** 485 documents exceed the model's 512-token
limit — prose chunks are heading-bounded, so a chunk runs as long as its
section. Truncating would silently drop the tail of exactly the long rules
sections most worth retrieving. Documents are split into overlapping windows
and score as their best window: 4,443 vectors for 3,751 documents.

**Fuse by rank, not by score.** This is the part that took two attempts, and
the failed one is more instructive. BM25 is unbounded; bge cosines sit in
roughly [0.30, 0.79] where an *unrelated* document still scores 0.5. Adding
them raw is meaningless, so the first version normalised each side against its
own maximum. That still failed, because BM25's top scores are densely packed —
dividing by the maximum leaves a crowd of loosely-related documents at 0.7–1.0
that outvotes a genuine semantic hit at 0.88. On *"does the blood taste
different depending on the person's mood"* the embedding pass ranked
**Resonance** (p.226) *second* and the blend threw it away for a power called
*A Taste for Blood*, which scored 1.0 on the word "taste" alone.

Reciprocal rank fusion uses only each pass's ordering, so neither score's scale
can dominate. **Held-out paraphrase hit@3 went 11% → 33% on identical
embeddings, purely by changing how the two were combined.** The retrieval was
never the problem; the calibration was.

## Measured quality

Two question sets, reported separately and for a specific reason.

The original 20 are a **tuning** set: `NAME_BOOST`, `PHRASE_BOOST`,
`PREFIX_BOOST` and now `SEMANTIC_WEIGHT` were all chosen by watching them move.
Quoting them as the quality of the tool overstates it. The other 18 were
written afterwards and **never used to choose a parameter** — answers located by
searching the extracted corpus text for the defining passage and reading it to
confirm it defines the thing rather than mentioning it, not by looking at what
the ranker returned.

**Tuning set (optimistic — weights were fitted here):**

| Group | n | hit@1 | hit@3 | hit@5 |
|---|---|---|---|---|
| keyword | 15 | 80% → **87%** | 100% → 100% | 100% → 100% |
| paraphrase | 5 | 20% → **40%** | 40% → **80%** | 60% → **100%** |
| **total** | 20 | 65% → **75%** | 85% → **95%** | 90% → **100%** |

**Held-out set (the honest number):**

| Group | n | hit@1 | hit@3 | hit@5 |
|---|---|---|---|---|
| keyword | 9 | 100% → 100% | 100% → 100% | 100% → 100% |
| paraphrase | 9 | 0% → **0%** | 11% → **33%** | 22% → **33%** |
| **total** | 18 | 50% → 50% | 56% → **67%** | 61% → **67%** |

*(lexical → hybrid; run `evaluate.py --compare` to reproduce both columns.)*

### What the held-out set changed about the conclusion

On the tuning set the semantic pass looks transformative — paraphrase hit@3
doubles to 80%, and every question now hits within five. On questions it was
not fitted to, **paraphrase hit@1 does not move at all: 0% before, 0% after.**
Most of the apparent gain was fitting 20 questions.

The real, reproducible improvement is narrower and worth stating plainly: the
semantic pass roughly triples the chance a paraphrase lands in the top three
(11% → 33%), and costs nothing on keyword lookups. It does not yet put the
right answer first for a question phrased in a player's words.

**Read the 100% on held-out keyword as a property of the questions, not the
tool.** Those nine are near-exact heading matches (`messy critical`,
`blood surge`, `obfuscate`), so lexical search was always going to find them.
A metric that cannot fail is not measuring anything — the set needs harder
keyword questions before that column means much.

### Embeddings do not fix the definition problem

*"What does a Rouse Check do"* still fails, and it now fails twice over. The
embedding pass ranks **Blurred Momentum** and **Blood Aegis** — Discipline
powers whose *Cost* is "One Rouse Check" — above the page that defines it.
That is the same definition-versus-usage failure BM25 has, arrived at
independently: a page that *uses* a term is genuinely similar to a question
about it, both lexically and semantically. Adding meaning to the search does
not add the notion of "this is the definition". That remains a separate build
(below), not something a better model would have solved.

### Read hit@1, not hit@3

hit@3 flatters the tool. *"What does a Rouse Check do"* scores as a hit because
the right answer is third — behind an unrelated Blood Sigils formula called
*Checkout Time* and the *OK Check In* safety sidebar. The answer is on screen,
but you have to skip two wrong ones to reach it. **hit@1 is the number that
reflects using this**, and on held-out paraphrase it is still 0%.

### Caveats on the numbers

Both sets are small: on 20 questions one case is five percentage points, on 18
it is 5.6. Treat every figure as a baseline to improve against, not a
measurement.

`PREFIX_BOOST` is a genuine trade: at 2.0 keyword hit@3 is 100% and paraphrase
hit@3 is 40%; at 1.2 those become 93% and 60%. 2.0 is set because rules lookup
is the dominant use — a judgement, not an optimum.

`SEMANTIC_WEIGHT = 0.5` was chosen the same way, and the alternatives are worth
knowing rather than hiding. Raising it keeps buying paraphrase recall and keeps
costing keyword rank: at 0.7 held-out paraphrase hit@3 reaches 44% while the
Rouse Check case slips out of the top three. 0.5 is the largest weight that
regresses *nothing* on the tuning set. `RRF_K` is left at the literature's
default of 60 and deliberately not tuned — fitting a second constant to 20
questions would manufacture a number rather than measure one.

## What's next

The seam stayed clean: `Index.search` fuses ranked passes, so a third joins the
same way.

- **Build a definitions index.** Now the clear top item, and the one thing both
  passes independently fail at. Headings as glossary entries, scored apart from
  usages, would fix the Rouse Check ranking properly rather than by boost.
- **Harder held-out keyword questions.** The current nine are near-exact
  heading matches and cannot fail. Until they can, that 100% is not evidence.
- **Get paraphrase hit@1 off zero.** Top-3 recall improved; first-rank did not.
  Reranking the fused top ~20 with a cross-encoder is the standard next move and
  runs on the same CPU install.
- **Use the cross-reference links.** Every record carries resolved `xrefs`;
  a result could pull in the rule it depends on.
