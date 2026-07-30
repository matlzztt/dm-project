# Phase 2 — Query interface

Retrieval over the Phase 1 corpus. **3,751 documents** in one index: Discipline
records, stat blocks, verified tables and prose chunks from all five mechanics
books.

## Run

```bash
python3 v5index.py                    # build the index (~3s)
python3 ask.py "how does hunger frenzy work"
python3 ask.py "quell the beast" --kind power
python3 ask.py "blood potency" --full          # full text and table markdown
python3 ask.py "tremere" --book "player's guide" -k 5
python3 evaluate.py -v                # measured quality, not vibes
```

Every result carries a citation — book and printed page — because at the table
the point is to find the rule, not to take a tool's word for it.

| File | Purpose |
|---|---|
| `v5index.py` | Loads the corpus, builds the BM25 index |
| `ask.py` | Command-line query, formatted per content kind |
| `evaluate.py` | Fixed question set with expected answers |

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

## Measured quality

20 questions a Storyteller would actually ask, with the answer's location taken
from the books rather than from whatever the index returns:

| Group | n | hit@1 | hit@3 | hit@5 |
|---|---|---|---|---|
| keyword | 15 | 80% | **100%** | 100% |
| paraphrase | 5 | 20% | 40% | 60% |
| **total** | 20 | 65% | 85% | 90% |

### Read hit@1, not hit@3

hit@3 of 100% on keyword queries flatters the tool. *"What does a Rouse Check
do"* scores as a hit because the right answer is third — behind an unrelated
Blood Sigils formula called *Checkout Time* and the *OK Check In* safety
sidebar. The answer is on screen, but you have to skip two wrong ones to reach
it. **80% hit@1 is the number that reflects using this.**

The underlying problem is structural rather than a tuning miss: `Rouse Check`
appears in almost every Discipline power in the game, so term frequency cannot
separate the one page that *defines* it from the three hundred that *use* it.
Frequency-based retrieval has no notion of "this is the definition".

### Paraphrase is the real weakness

*"How do I calm down a vampire who is frenzying"* does not retrieve **Quell the
Beast** at all — the two share no vocabulary. This is exactly the failure
lexical search is expected to have, which is why it is measured separately
rather than averaged away. If one thing gets built next, it should be this.

### Caveats on the numbers

The weights were tuned against these same 20 questions, which is a small set —
treat the table as a baseline to improve against, not a precise measurement.
`PREFIX_BOOST` is a genuine trade: at 2.0 keyword hit@3 is 100% and paraphrase
hit@3 is 40%; at 1.2 those become 93% and 60%. 2.0 is set because rules lookup
is the dominant use, but the choice is a judgement, not an optimum.

## Why lexical, and what's next

Semantic embeddings were not an option here — the sandbox has no access to
model downloads — but the choice also has real merits: no model, no network,
instant startup, and exact-term queries are what V5 rules lookup mostly is.

The seam for improvement is clean. `Index.search` combines weighted passes into
one score; an embedding pass joins as one more term.

- **Add a semantic pass.** Locally, `sentence-transformers` with a small model
  over the 3,751 documents is a few minutes' work and directly targets the 20%
  paraphrase hit@1. Keep the lexical score and combine.
- **Build a definitions index.** Headings as glossary entries, scored apart from
  usages, would fix the Rouse Check ranking properly rather than by boost.
- **Use the cross-reference links.** Every record carries resolved `xrefs`;
  a result could pull in the rule it depends on.
