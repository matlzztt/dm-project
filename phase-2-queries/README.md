# Phase 2 — Query interface

Retrieval over the Phase 1 corpus. **10,110 documents across 21 books** in one index: Discipline
records, stat blocks, verified tables and prose chunks from all five mechanics
books, plus typed clan records. Hybrid: BM25 over five weighted passes, fused
with an embedding pass and a definitions pass by reciprocal rank.

## Install

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU wheel, ~250 MB
pip install sentence-transformers
```

The CPU index matters: the default PyPI `torch` bundles CUDA and pulls ~2.5 GB
for no benefit here, since 13,165 vectors encode once and only the query is
embedded at query time.

The encode needs roughly a gigabyte of commit to load `torch` at all. On a
machine with 7.8 GB of RAM and a game running, it does not get it: the build
dies with `WinError 1455` before the first batch, and `ask.py` fails the same
way. Check free memory before starting one.

## Run

```bash
python3 v5index.py                    # build the lexical index (~3s)
python3 semantic.py                   # embed the corpus  (~16 min, once)
python3 ask.py "how does hunger frenzy work"
python3 ask.py "quell the beast" --kind power
python3 ask.py "blood potency" --full          # full text and table markdown
python3 ask.py "tremere" --book "player's guide" -k 5
python3 evaluate.py --ablate          # measured quality, one pass at a time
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
| `v5index.py` | Loads the corpus, builds the BM25 index, fuses the three passes |
| `semantic.py` | Embeds the corpus; cosine pass at query time |
| `definitions.py` | Scores whether a section defines a term or merely uses it |
| `mcp_server.py` | MCP endpoint: search, clan lookup, coverage declaration |
| `ask.py` | Command-line query, formatted per content kind |
| `evaluate.py` | Tuning and two held-out question sets with expected answers |

## MCP endpoint

`mcp_server.py` exposes the corpus as MCP tools. It is registered in
`%APPDATA%\Claude\claude_desktop_config.json`. The interpreter and script paths
there are absolute and machine-specific, so change them if the environment
moves. The repo's own `.mcp.json` was deleted on 2026-09-11: it pointed at the
base interpreter instead of `.venv`, so it could not import torch, and Claude
Code reads the desktop config anyway.

```bash
python3 mcp_server.py     # stdio transport
```

| Tool | Purpose |
|---|---|
| `search_rules(query, limit, kind, book, include_fiction)` | Retrieval, with a citation and provenance on every result |
| `get_clan(name)` | Exact lookup of in-clan Disciplines and Bane — no ranking involved |
| `coverage()` | What is and is not indexed, plus the measured hit rates |

### What changes when the consumer is a model

A Storyteller who gets a wrong hit sees the citation, opens the book, and
notices in five seconds. A model gets a well-formed record with a real book and
a real page and has no way to doubt it. The standing rule that a plausible wrong
answer beats no answer inverts here, so three things are built in:

**Citations on every result.** The only thing that lets a caller notice a
question about Chicago was answered out of *Cults of the Blood Gods*.

**Coverage is declared, not implied.** 21 books are indexed and one named
ones cannot be, and the limit is repeated in every tool description, because
tool descriptions are what a model actually reads. `coverage()` also reports the
measured hit rates, including the 0% paraphrase hit@1, so the caller can weight
its own trust.

**Confidence is graded, never asserted.** The fused ranking score carries *no*
confidence information — reciprocal rank fusion uses ordering only, so the top
result scores ~0.035 whether the answer is present or absent. The band comes
from the best embedding similarity instead.

### Why there is no automatic refusal

Best cosine was measured over the 60 evaluation questions (all answerable)
against 8 whose subjects were first confirmed absent from the extracted text.
The distributions overlap:

| | range |
|---|---|
| answerable | 0.620 – 0.852 |
| absent | 0.543 – 0.704 |

| Threshold | Absent queries still answered | Answerable queries refused |
|---|---|---|
| 0.62 | 4 / 8 | 1 / 60 |
| 0.66 | 3 / 8 | 5 / 60 |
| 0.70 | 1 / 8 | 11 / 60 |

There is no cut that separates them. A gate at 0.62 would still admit half the
unanswerable questions while already refusing a real one, so the score is
reported as a band with its caveat attached rather than used to refuse. Treat
`low` as a reason to check the book field, not as a verdict.

**The subtler risk is near-miss content, which no threshold can catch, and
which got *worse* as coverage grew.** Before the city books were added, *"who is
the prince of chicago"* returned Prince Vaughn from Cults of the Blood Gods at
`low` confidence. It now returns *The Prince* from Let the Streets Run Red at
`high` — and it is still wrong, because that section is **Milwaukee's** prince.
Chicago by Night does name Prince Jackson, so the answer is in the corpus and
this is a ranking failure rather than a coverage one. More books make the near
misses closer, which raises similarity and *lowers* the signal's value. The
book and breadcrumb on every result are what expose it: the citation reads
`Milwaukee's Hierarchy > The Prince`.

### Protocol note

MCP speaks JSON-RPC over stdout, so anything else printed there corrupts the
session. sentence-transformers announces its device and `huggingface_hub` logs
every HTTP HEAD it makes while resolving the model, all onto stdout via rich's
default handler — enough to break the transport outright. `mcp_server.py` sets
the relevant environment variables and rebinds logging to stderr *before*
importing those modules, and runs with `HF_HUB_OFFLINE=1`, since the model is
cached and the vectors are prebuilt and nothing should need the network at the
table.

## What's indexed

| Kind | Count |
|---|---|
| prose | 8,307 |
| flavour (fiction) | 521 |
| npc | 563 |
| power / ritual / formula | 362 |
| sidebar | 279 |
| table | 24 |
| clan | 16 |
| predator_type | 16 |
| discipline | 11 |
| outcome_table | 10 |
| reference (character creation) | 1 |

Stat blocks Phase 1 flagged for review are **excluded** — 14 of 828.
Quarantined means not shipped as fact, and serving them would produce exactly
the plausible-but-wrong answers the gate exists to catch. That filter was
missing until the setting books were added, and the omission was invisible
while the flagged count was zero.

It was 51 of 679 until the gate itself was audited. 17 of those 51 were false
positives from a check that tested V5's proper nouns against English word
frequency, and the rest were naming failures that could be repaired rather
than quarantined — so this filter had been removing 51 good records from
search on the strength of a check that was wrong more often than right. The
audit also found the reverse problem: 86 blocks whose last field had absorbed
the prose after the block, almost all of them unflagged and indexed. See the
Phase 1 README.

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

`bge-small-en-v1.5` (384 dims, 13,165 vectors, 18.7 MB) over the 10,110
documents. Three decisions were not obvious:

**Embed the name and breadcrumb with the body.** A power's identity is its
name; its body is mechanics prose that reads like every other power's. *Quell
the Beast* is the part of that record a question about calming a vampire can
actually reach.

**Window rather than truncate.** 3,046 documents exceed the model's 512-token
limit — prose chunks are heading-bounded, so a chunk runs as long as its
section. Truncating would silently drop the tail of exactly the long rules
sections most worth retrieving. Documents are split into overlapping windows
and score as their best window: 13,165 vectors for 10,110 documents, of which
3,055 are extra windows. (11,654 over 8,920 before the two books added on
2026-08-12; the re-encode ran the same day.)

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

Six question sets, because each was compromised by being used and the next
one exists to replace it. That progression is the honest history of this file:

| Set | n | Status |
|---|---|---|
| **TUNING** | 20 | `NAME_BOOST`, `PHRASE_BOOST`, `PREFIX_BOOST`, `SEMANTIC_WEIGHT` all fitted here. Optimistic. |
| **HELD OUT** | 30 | Written to evaluate the semantic pass — then used to develop the *definitions* pass, so its `definition` group is now fitted too. |
| **HELD OUT 2** | 10 | Written to evaluate the definitions pass — then spent validating `CORE_BOOK_BONUS`. |
| **HELD OUT 3** | 8 | Definitions whose answers are **not** in the core rulebook. The falsifier for `CORE_BOOK_BONUS`. |
| **HELD OUT 4** | 12 | Paraphrase, scored on book+page with no name fallback, aimed at pages none of the four sets above expect. Written 2026-08-12; unspent. See `heldout4_paraphrase.md` for provenance and its two structural weaknesses. |
| **HELD OUT 5** | 12 | Paraphrase whose answers are printed **only in supplements**, across eight books — the falsifier for a book-selection error, which HELD OUT 4 structurally cannot be. Written 2026-08-12; unspent. See `heldout5_supplement_paraphrase.md`. |

Run `evaluate.py --ablate` to reproduce all of the below.

**Each pass's contribution, hit@1 / hit@3:**

| | definition (H2) | definition (H1) | supplement (H3) | keyword (H1) | paraphrase (H1) | paraphrase (H4) | paraphrase-supp (H5) |
|---|---|---|---|---|---|---|---|
| lexical only | 40% / 90% | 33% / 75% | 100% / 100% | 100% / 100% | 0% / 0% | 8% / 8% | 0% / 0% |
| + semantic | 30% / 90% | 50% / 83% | 100% / 100% | 100% / 100% | 0% / **11%** | 8% / 8% | 0% / 0% |
| + definitions | 70% / 100% | 50% / **100%** | 88% / 100% | 100% / 100% | 0% / 0% | 8% / 8% | 0% / 0% |
| **all three** | **60%** / 100% | **67%** / **100%** | **100%** / 100% | 100% / 100% | 0% / **11%** | 8% / 8% | 0% / 0% |

Measured on the 19-book corpus. Paraphrase is the one real weakness and the
corpus expansion made it worse (held-out hit@3 was 33% at 5 books).

Measured on the **21-book** corpus after The Fall of London and In Memoriam
were added (2026-08-12). Adding two books cost three single-question moves and
nothing else: tuning keyword 100→93% hit@1, tuning paraphrase 40→20% / 60→40%
(n=5, so that is one question at each depth), and HELD OUT 2 definition
70→60% hit@1. Every other cell is identical. This is the same competition
effect the 5→19 expansion showed, at a much smaller scale.

**HELD OUT 4 did not move — and that is not evidence it was unharmed.** At 8%
it has one question above the floor and nowhere to fall, exactly the property
that made HELD OUT 3's original 25% worthless. Its recall is also unchanged at
25% @20 and @50.

**HELD OUT 4 is flat across all four configurations**, and that is the finding
rather than a formatting artefact: no pass this repo has built moves it by even
one question. Its recall is the number to read — **25% at both @20 and @50**, so
nine of twelve answers are never retrieved at any depth. That is a harsher
version of the same diagnosis that motivated the larger encoder (held-out
paraphrase recall 33% at both depths) and it says the constraint is recall, not
ranking, more emphatically than the older set did.

**HELD OUT 5 says the same thing from a second, independent direction.**
Twelve paraphrase questions whose answers are only in supplements, written and
frozen 2026-08-12, read **0% hit@1 / 0% hit@3, recall 25% at both @20 and
@50** — and are flat across all four pass configurations, exactly as HELD OUT 4
is. Nine of its twelve answers are never retrieved at any depth to 50, though
an on-vocabulary probe reaches all twelve (eleven in the top two), so the
expectations are sound and the misses are real. Two sets written independently
of each other now agree that **recall is the binding constraint and no pass in
this file moves it.**

The failures have a recognisable shape rather than being random: question 1
("who actually calls the shots in a city where there is no prince") returns a
section titled *"No Prince"* from **The Fall of London**, with the Anarch
answer at rank 5 — the right words in the wrong book. Question 9 puts Prince
Jackson's entry at rank 18 behind another Chicago by Night page.

At 0%, HELD OUT 5 is even more firmly a gain-detector than HELD OUT 4: it has
nowhere at all to fall.

The corollary is that **HELD OUT 4 can currently detect a gain but not a
harm.** At 8% it has almost nowhere left to fall, which is exactly the property
that made HELD OUT 3's original 25% worthless as evidence. Quote it when a
change is supposed to retrieve *more*; do not quote it as proof a change was
harmless.

The two passes are close to independent: semantic buys paraphrase, definitions
buys definition lookups, and neither costs the other anything. On the set that
was never tuned against, the definitions pass moves definition hit@1 from 60% to
80% — so it generalises rather than having been fitted.

### A low score is a claim to investigate, exactly like a high one

HELD OUT 3 first read **25% hit@1** and was written up — here, in `CLAUDE.md`,
and in the MCP endpoint's own quality declaration — as the corpus's weakest
area. It was wrong, and the bug was in the expectations rather than the
retriever.

The Player's Guide describes each clan **twice**: a dedicated chapter
(`Tzimisce > Who Are the Tzimisce?`, p.52) and a later `Clans and Coteries`
entry (p.188). The expectations pinned the second and rejected the first, so
the ranker was returning the *better* of two correct answers and scoring zero
for it. With every verified location accepted, the set reads **100%**.

Two things follow. An expectation needs every location that genuinely answers
the question, not the first one found while writing it. And **a falsifier
sitting near the floor cannot demonstrate the absence of harm** — the original
"`CORE_BOOK_BONUS` leaves HELD OUT 3 untouched at 25%" was not evidence, because
a set near zero has nowhere to fall. Re-run against the corrected set the
conclusion did hold (100% at bonus 0.0, 0.5 and 1.0), and only then did it mean
anything.

**Ablate one pass at a time.** An earlier `--compare` run appeared to show the
definitions pass was worth nothing on unseen questions, because it toggled the
*semantic* weight while leaving definitions on in both columns. Comparing
everything-at-once against an old baseline credits the most recently added pass
with the whole difference.

### What the held-out sets changed about the conclusion

On the tuning set the semantic pass looks transformative — paraphrase hit@3
doubles to 80%. On questions it was not fitted to, **paraphrase hit@1 does not
move at all: 0% before, 0% after.** Most of the apparent gain was fitting 20
questions. The real improvement is narrower: the semantic pass roughly triples
the chance a paraphrase lands in the top three, and costs nothing elsewhere. It
still does not put the right answer *first* for a question in a player's words.

**Read the 100% on held-out keyword as a property of the questions, not the
tool.** Those nine are near-exact heading matches (`messy critical`,
`blood surge`, `obfuscate`), so lexical search was always going to find them.
A metric that cannot fail is not measuring anything — that column is the reason
the `definition` group exists, and it needs harder questions before it means
much on its own.

**The definition group had to be rebuilt before it measured anything.** As first
written it scored a hit on any name substring, and reported 42% → **83%** hit@1
for lexical search alone. Inspecting what it had counted: *"what is a
touchstone"* matched **Stains from Touchstone Actions** (p.240) rather than
*Touchstones* (p.173); *"what is a haven"* matched a Player's Guide merits
section; *"what does humanity mean"* matched the torpor table. Every one
contains the word and none is the definition. Scoring on book **and** page with
no name fallback dropped it to a real 42% — and page without book is not an
expectation either, since p.157 is Willpower in the core rulebook and something
else entirely in the Player's Guide.

### Embeddings do not fix the definition problem — so there is a third pass

*"What does a Rouse Check do"* fails twice over. The embedding pass ranks
**Blurred Momentum** and **Blood Aegis** — Discipline powers whose *Cost* is
"One Rouse Check" — above the page that defines it. That is the same
definition-versus-usage failure BM25 has, arrived at independently: a page that
*uses* a term genuinely *is* similar to a question about it, both lexically and
semantically. Neither pass has any notion of "this one is the definition", and
no larger model supplies one.

`definitions.py` supplies it, from two properties of how rulebooks are written:

**Heading centrality**, scored as Jaccard rather than overlap count. That is
what separates `Touchstones` from `Stains from Touchstone Actions` — extra
words in a heading mean the section is *about* something else that merely
involves the term. Counting shared tokens ranks them equally.

**Definitional phrasing.** "Willpower measures…", "Desire reflects…", "To make
a Rouse Check, the player rolls a single die." The last frame is load-bearing:
`Rouse Check` has no heading anywhere in the corpus, so heading centrality
alone can never reach it.

Plus an **exact-title** test, which exists because of one bug worth recording.
Both token-set tests drop stop words, so *Blood of Potency* — a Blood Sorcery
ritual — and *Blood Potency*, the mechanic, both reduce to `{blood, potency}`.
They tied at perfect centrality and the ritual won on id order. Comparing the
full normalised strings is the only test that separates them.

The pass is **gated to queries of three content words or less**. Ungated it ran
on everything and cut held-out paraphrase hit@3 from 33% to 11%, injecting forty
weakly-matching documents into questions that never asked what a word meant. A
term is one to three words; past that the query is describing a situation.

### Read hit@1, not hit@3

hit@3 flatters the tool. *"What does a Rouse Check do"* scores as a hit because
the right answer is third — behind an unrelated Blood Sigils formula called
*Checkout Time* and the *OK Check In* safety sidebar. The answer is on screen,
but you have to skip two wrong ones to reach it. **hit@1 is the number that
reflects using this**, and on held-out paraphrase it is still 0%.

### Caveats on the numbers

Every set is small: one case is five percentage points on the tuning set and ten
on HELD OUT 2. Treat every figure as a baseline to improve against, not a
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

`DEFINITION_WEIGHT = 0.7` sits on a plateau — 0.5 through 0.9 give identical
results on every group — so it is not balanced on a lucky point.

### A bigger encoder does not fix paraphrase — measured negative, 2026-08-12

`bge-base-en-v1.5` was the standing plan for the one real weakness, on the
reasoning that recall rather than ranking is the binding constraint and a larger
encoder is the standard fix. It was built (13,165 vectors × 768 dims, 37.5 MB,
2,920s — 49 minutes, not the 2h15m the roadmap predicted) and measured against
`bge-small-en-v1.5` on the same corpus with `compare_models.py`.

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

**`recall@20` is identical on every row.** Not one additional answer is
retrieved anywhere in the corpus. That is the column the experiment was defined
to be judged on, precisely so that a flattering hit@3 could not be quoted
instead, and it says the larger encoder reorders what the small one already
found and retrieves nothing new.

The gains are real but they are reordering, and where they appear matters: the
paraphrase improvement (20→40% hit@1) is on **TUNING**, the fitted set. On the
two paraphrase sets nothing has been tuned against — HELD OUT and HELD OUT 4 —
both models are bit-identical, 0%/11% and 8%/8%. Keyword hit@1 on TUNING got
*worse*, 93→80%.

So the model is not adopted. `MODEL_NAME` stays `bge-small-en-v1.5`;
`vectors.baai-bge-base-en-v1-5.npz` is kept for now rather than deleted, because
re-encoding to check something costs 49 minutes and the file costs 37.5 MB.

**The useful part is what it rules out.** The premise was that the answers are
in the corpus but the encoder is not strong enough to reach them. Tripling the
parameter count reached exactly zero of them, so encoder capacity is not the
constraint. Nine of HELD OUT 4's twelve answers are still never retrieved at any
depth to 50. That points at representation rather than model size — chunk
granularity, the 3,055 windows spilling past the token limit, or a genuine
mismatch between how a rule is written and how it is asked about — and a
cross-encoder rerank remains ruled out for the original reason: it cannot reach
what retrieval never returns.

**One number in the older docs was wrong.** Held-out paraphrase recall was
recorded as 56% at @20 and @50; measured here it is **33%** on both models. The
corpus grew from 19 to 21 books in between, so competition is the likely cause,
but this was not measured before the change and the drop cannot be attributed
with confidence. It is corrected wherever it appeared.

### The remaining definition failures are one problem

Four of the twelve HELD OUT definition questions still miss at rank 1, and three
are the same thing: the term has an equally-titled section in both the core
rulebook and the Player's Guide, and the supplement wins.
*"What is a touchstone"* returns **Touchstones** (Player's Guide p.207) ahead of
**Touchstones** (core p.173); the same for *haven* and *conviction*.

Preferring the core rulebook for definitional questions is defensible — a game
line defines its vocabulary in the core book and supplements assume it — and it
would fix all three at once. **It has deliberately not been implemented**, because
all 22 definition questions here expect a core-rulebook answer, so adding that
preference and reporting the gain would be measuring the rule against the
assumption it was built from. It needs definition questions whose answer is
*not* in the core rulebook before it can be tested rather than merely asserted.

## What's next

The seam stayed clean: `Index.search` fuses ranked passes, so a fourth joins the
same way.

- **Definition questions whose answer is not in the core rulebook**, so the
  book-canonicity rule above can be tested instead of assumed.
- **Harder keyword questions.** The current nine are near-exact heading matches
  and cannot fail. Until they can, that 100% is not evidence.
- **Get paraphrase hit@1 off zero.** Top-3 recall improved across two passes;
  first-rank has never moved. Reranking the fused top ~20 with a cross-encoder
  is the standard next move and runs on the same CPU install.
- **Use the cross-reference links.** Every record carries resolved `xrefs`;
  a result could pull in the rule it depends on.
