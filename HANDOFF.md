# Handoff — state as of 2026-07-30

Written for a fresh instance picking this up mid-stream. `CLAUDE.md` is the
standing guide and is current; **read it first**. This file covers only what is
*in flight* and what a new session cannot infer from the repo.

---

## 1. There is unfinished work with a background job attached

An embedding-model A/B was launched and **had not finished** when the previous
session ended. It may have died with that session.

**Check first:**

```bash
ls phase-2-queries/vectors*.npz
```

| What you see | What it means | What to do |
|---|---|---|
| only `vectors.npz` | the bge-base build never completed | re-run it (below) |
| also `vectors.baai-bge-base-en-v1-5.npz` | it finished | run `compare_models.py` |

Re-run in the background. **Budget 2–3 hours, not the 50 minutes first
estimated** — bge-base is ~3× the parameters of bge-small and the observed rate
was ~56 s per batch of 64 over 188 batches. Some of that was self-inflicted:
running `evaluate.py` concurrently loads the same model and competes for the
same cores, so leave it alone while it encodes.

```bash
cd phase-2-queries
V5_EMBED_MODEL=BAAI/bge-base-en-v1.5 PYTHONUNBUFFERED=1 python3 semantic.py > embed_base.log 2>&1 &
tail -f embed_base.log     # progress is visible; do not pipe through tail at launch, it buffers
```

Then:

```bash
python3 compare_models.py
```

### What this experiment is testing, and how to judge it

**Read `recall@20`, not `hit@3`.** The reason a larger encoder was chosen over
a cross-encoder rerank is a specific measurement: held-out paraphrase recall is
56% at *both* @20 and @50. Four of nine answers are never retrieved at all,
though all four are in the corpus. Reranking reorders the top 20 and therefore
cannot reach them.

So a model that improves hit@3 while leaving recall@20 at 56% has reordered
what was already found and **has not addressed the binding constraint**. Say so
plainly rather than quoting the flattering number.

**Decision rule.** Keep bge-base only if it improves recall@20 on HELD OUT
paraphrase. If it does, promote its vectors to the default by setting
`MODEL_NAME` in `semantic.py`, rebuild, and re-run `evaluate.py --ablate` to
confirm nothing else regressed. If it does not, delete its vector file and
record the negative result in `phase-2-queries/README.md` — a measured negative
is worth keeping, and this repo keeps them.

### Hard constraint while any vector build is running

**Do not change the corpus.** Vectors carry a fingerprint of the documents they
were built from and `semantic.py` refuses to load a stale set (intended). Any
edit to Phase 1 extraction invalidates *every* vector file and throws away the
encode. Ranking changes (`v5index.py`, `definitions.py`) are safe; extraction
changes are not.

---

## 2. Where the project actually is

Phases 1 and 2 are built and measured. Phase 3 has not started.

| | |
|---|---|
| Corpus | 19 books, 9,385 indexed documents, 8,592 prose chunks |
| Typed records | 121 Discipline powers, 9 clans, 679 stat blocks (628 clean), 24 verified tables |
| Retrieval | BM25 (5 weighted passes) + embeddings + definitions pass, fused on rank |
| Interface | CLI (`ask.py`) and an MCP endpoint (`mcp_server.py`, wired by `.mcp.json`) |

Current measured quality is in the `CLAUDE.md` regression table. The headline
honest numbers: keyword 100% hit@3, core definitions 70% hit@1, supplement-only
definitions 100% hit@1, and **paraphrase 0% hit@1 / 11% hit@3** — paraphrase is
the one real weakness.

### The user's immediate goal

Matheus wants the MCP endpoint usable as a **reliable information source** —
that is the active priority and everything else was put on hold for it. He is a
Storyteller with deep lore knowledge and thin mechanical knowledge. He had not
yet reported results from testing it when the session ended. **Ask how testing
went before starting new work.**

---

## 3. Things that will bite you if you don't know them

These cost real time to discover. `CLAUDE.md` has the full set; these are the
ones most likely to trip up a fresh session.

**The MCP server must not print to stdout.** MCP frames JSON-RPC there.
`sentence-transformers` and `huggingface_hub` log to stdout via rich by
default and will break the transport outright. The env vars and stderr
rebinding at the top of `mcp_server.py` must stay *above* the imports. Verify
with: run it as a subprocess and assert zero bytes on stdout.

**Four evaluation sets, and they are not interchangeable.** TUNING is fitted.
HELD OUT was spent developing the definitions pass. HELD OUT 2 was spent on
`CORE_BOOK_BONUS`. **HELD OUT 3 is the only unspent set.** Judge a change by the
newest one; when you spend it, write another. Never source a new question's
answer from what the ranker returned — search the corpus text for the defining
passage and read it.

**HELD OUT 3 is a falsifier, and that pattern is the thing to copy.** Every
other definition question expects a core-rulebook answer, so a rule preferring
the core book could not fail against them. HELD OUT 3 names things only
supplements define (Lasombra, the Beckoning, the Rack), so an over-aggressive
core preference breaks it visibly. That is what made `CORE_BOOK_BONUS` evidence
rather than a fitted number.

**Use `--ablate`, never `--compare`.** `--compare` toggles only the semantic
weight and once appeared to prove the definitions pass worthless while leaving
it switched on in both columns.

**Any 100% is a claim to investigate.** It has been wrong four times in this
project, always the same shape: a check that could not return a negative. The
clan verifier is trustworthy *only* because it returned 13, then 8, then 1
failures as real bugs were fixed.

**A low score is equally a claim to investigate — and this one was wrong.**
HELD OUT 3 read 25% hit@1 and was reported, in three files and in the MCP
endpoint's own quality declaration, as the corpus's weakest area. It was a bug
in the *expectations*: the Player's Guide gives each clan a chapter
(`Tzimisce > Who Are the Tzimisce?`, p.52) **and** a later `Clans and Coteries`
entry (p.188). The expectations accepted only the second, so the retriever was
returning the better answer and being scored as a miss. Corrected, the set reads
**100%**. Expectations need every location that genuinely answers the question,
not the first one you find.

**A falsifier near the floor proves nothing.** `CORE_BOOK_BONUS` was originally
validated by "HELD OUT 3 unchanged at 25%" — which was not evidence at all, since
a set already near zero has nowhere left to fall. Re-checked against the
corrected set the conclusion held (100% at bonus 0.0, 0.5 and 1.0), and only
*then* did "unchanged" carry information. Check a falsifier has headroom before
trusting what it does not do.

**Suspect the harness before the data.** Most "extraction failures" here were
bugs in the check — most recently a verifier comparing de-hyphenated extraction
against a raw text layer still holding `Bane Se-\nverity`.

---

## 4. Next steps, in the order they were judged worth doing

1. **Finish the embedding A/B** (§1). In flight.
2. **Recover the 51 quarantined stat blocks.** Mostly the running head read as
   a name — `LET THE STREETS RUN RED` names 7 blocks. This is the documented
   Blood Sigils bug recurring in books whose chrome the profiler has not
   learned. Fixing it is a `v5extract.py` profiler change, so it **changes the
   corpus** and forces a re-embed; do it before or well clear of a vector build.
3. **Three source PDFs are damaged.** Boston by Night, The Fall of London and
   In Memoriam open to zero pages (`is_repaired=True`, no page tree) despite
   valid headers and 148 MB / 82 MB sizes. Try re-extracting from
   `V5E - All Official Assets.7z`. This is the only remaining coverage gap.
4. **Phase 3 (generators)** is the project's actual goal and is blocked on
   data, not code — see the "Phase 3 — what it is blocked on" section of
   `CLAUDE.md`. The 7 non-core clans, character-creation dot limits and
   predator types are the missing pieces. The 143 extracted NPC stat blocks are
   the natural test set for a validator, because one that flags published NPCs
   is wrong about the rules. Note that only 66% of published NPCs' Discipline
   mentions are in-clan: out-of-clan Disciplines are legal, so a validator must
   **report, not enforce**.

---

## 5. Working style

Matheus prefers concise, direct answers with minimal preamble — report what
changed and what it cost, skip the recap. He engages with the reasoning and
pushes back on numbers that look off, which has twice led somewhere useful.
When he questions a metric, take it seriously and check.

The repo's documentation is written as *reasoning*, not changelog: it records
why a thing is shaped the way it is, and keeps the failed approaches because
they are the load-bearing part. Match that. Commit messages here are long and
explain the evidence behind a change; that is deliberate.
