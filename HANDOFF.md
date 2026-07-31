# Handoff — state as of 2026-07-30

Written for a fresh instance picking this up mid-stream. `CLAUDE.md` is the
standing guide and is current; **read it first**. This file covers only what is
*in flight* and what a new session cannot infer from the repo.

---

## 1. Nothing is running. One experiment is parked, unstarted.

**State is clean.** No background job, no half-written files. The live
bge-small set is `vectors.baai-bge-small-en-v1-5.npz`, rebuilt 2026-07-30 for
the corrected corpus. Confirm with:

```bash
ls phase-2-queries/vectors*.npz
```

`vectors.npz` sits next to it and is **dead** — it predates the
model-name-in-filename change and was built from the old corpus, so it would
fail the fingerprint check if anything loaded it. `semantic.py` tries the
model-named file first and only falls back to the legacy name, so nothing
does. Safe to delete; kept only because deleting someone's 17 MB build is
their call.

An embedding-model upgrade (bge-small → **bge-base**) was attempted twice and
produced **no result**. It reached 16% and was killed. Nothing was learned; no
conclusion about bge-base should be drawn from the attempt.

### The parked experiment, and whether to bother

**The bet:** paraphrased questions are the one real weakness — 0% hit@1, 11%
hit@3 held out. A larger encoder is the standard fix. It is **unproven**, and
the honest position is that it may buy nothing.

**The cost:** ~2h15m of wall clock. Measured rate is ~48 s per batch of 64 over
188 batches — roughly 9× bge-small, more than the 3× parameter ratio suggests.
That is genuine CPU cost, not contention.

```bash
cd phase-2-queries
V5_EMBED_MODEL=BAAI/bge-base-en-v1.5 PYTHONUNBUFFERED=1 nohup python3 semantic.py > embed_base.log 2>&1 &
tail -f embed_base.log
python3 compare_models.py     # once vectors.baai-bge-base-en-v1-5.npz exists
```

**How to judge it — read `recall@20`, not `hit@3`.** The reason a bigger encoder
was chosen over a cross-encoder rerank is a specific measurement: held-out
paraphrase recall is 56% at *both* @20 and @50. Four of nine answers are never
retrieved at all, though all four are in the corpus. Reranking reorders the top
20 and cannot reach them. **A model that lifts hit@3 while leaving recall@20 at
56% has reordered rather than retrieved, and has not addressed the constraint.**
Say that plainly rather than quoting the flattering number.

Keep bge-base only if recall@20 improves. If it does: set `MODEL_NAME` in
`semantic.py`, re-run `evaluate.py --ablate`, confirm nothing else regressed. If
it does not: delete its vector file and record the negative in
`phase-2-queries/README.md`. This repo keeps measured negatives.

**Recommendation: do the stat blocks first (§4.1).** That work is certain,
smaller, and was blocked only while a build held the machine. An hour of compute
has already gone into this experiment for zero information.

### Two operational traps this cost real time to learn

**Never pipe a long background job through `tail`.** It buffers until the
process exits, so a *failed* build and a *running* build look identical — both
produce an empty output file. That single unreadable signal caused two wrong
conclusions in a row: first "still running", later "died with the session",
which led to launching a duplicate. Redirect to a log file instead.

**Verify a background job by its process, not its output.** A Python process
running a transformer holds hundreds of MB and burns CPU continuously. The
build that looked alive had **0.3 CPU-minutes and 1 MB** — it had failed almost
immediately. Check with `Get-Process python | Select Id,CPU,WorkingSet64`
before concluding anything about what is or is not running.

### If a build *is* running when you arrive

**Do not change the corpus.** Vectors carry a fingerprint of the documents they
were built from and `semantic.py` refuses to load a stale set (intended). Any
edit to Phase 1 extraction invalidates *every* vector file and discards the
encode. Ranking changes (`v5index.py`, `definitions.py`) are safe; extraction
changes are not.

---

## 2. Where the project actually is

Phases 1 and 2 are built and measured. Phase 3 has not started.

| | |
|---|---|
| Corpus | 19 books, 9,443 indexed documents, 8,592 prose chunks |
| Typed records | 121 Discipline powers, 16 clans, 691 stat blocks (679 clean), 24 verified tables |
| Retrieval | BM25 (5 weighted passes) + embeddings + definitions pass, fused on rank |
| Interface | CLI (`ask.py`) and an MCP endpoint (`mcp_server.py`, wired by `.mcp.json`) |

Current measured quality is in the `CLAUDE.md` regression table. The headline
honest numbers: keyword 100% hit@3, core definitions 70% hit@1, supplement-only
definitions 100% hit@1, and **paraphrase 0% hit@1 / 11% hit@3** — paraphrase is
the one real weakness.

### The user's immediate goal

Matheus wants the MCP endpoint usable as a **reliable information source** —
that is the active priority and everything else was put on hold for it. He is a
Storyteller with deep lore knowledge and thin mechanical knowledge.

**He has never been able to test it, and now we know why.** The server is
registered in this repo's `.mcp.json`, which is read by Claude Code when the
working directory is this project. It is *not* in
`%APPDATA%\Claude\claude_desktop_config.json`, which is what the Claude desktop
app reads and which currently lists only the two DFProject servers. That is why
no v5-rules option appears in the GUI. A desktop entry also needs an **absolute**
path to `phase-2-queries/mcp_server.py`; the project entry's relative path only
resolves because Claude Code runs with the repo as its working directory.

This has not been changed — editing the desktop app's config is his call.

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
`CORE_BOOK_BONUS`. HELD OUT 3 was corrected mid-session (below) and re-used to
re-validate that bonus. **All four have now been touched** — write a fresh set
before trusting a new retrieval change. Judge a change by the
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
against a raw text layer still holding `Bane Se-\nverity`. It happened twice
more on 2026-07-30: a name verifier reported one failure that was a heading
printed on three lines *and* doubled for the knockout effect, and a check for
stranded word fragments returned a clean zero because `wordfreq` scores the
bare string `ing` at 3.95 and the guard skipped the only real case.

**This machine has 7.8 GB of RAM and that is a real constraint.** With a game
running, free commit dropped to 536 MB, and `torch` could not load its DLLs at
all — `semantic.py` died with `WinError 1455` and `ask.py` with an OpenBLAS
allocation failure. Neither is a code fault. Check free memory before starting
a build, and treat the parked bge-base experiment (§1) as needing the machine
to itself.

**A quality gate is code, and nothing was checking it.** The stat block
quarantine list was audited on 2026-07-30 and was wrong in both directions at
once: it flagged 17 records on a check that had never once been right (V5
proper nouns tested against *English* word frequency), while 86 blocks whose
last field had swallowed the following prose sailed through and were indexed.
A flag removes a record from search, so a check that fires wrongly is not
"conservative" — it is deleting good answers. When you inherit a gate, read
its firings one by one against the source before trusting its count.

---

## 4. Next steps, in the order they were judged worth doing

1. ~~Recover the 51 quarantined stat blocks.~~ **Done, 2026-07-30.** 691
   blocks, 12 flagged, and the index gained 51 documents. Two things came out
   of it that were not on anyone's list, both written up in the Phase 1
   README: the mid-word-cut check was wrong all 17 times it fired and has been
   removed, and 86 blocks had a field that had swallowed the prose after the
   block — 44,465 characters of it — almost all unflagged and therefore
   already being served. The corpus changed, so `v5index.py` and `semantic.py`
   were re-run.
2. **The parked embedding upgrade** (§1) — optional, ~2h15m, unproven.
3. **Three source PDFs are damaged.** Boston by Night, The Fall of London and
   In Memoriam open to zero pages (`is_repaired=True`, no page tree) despite
   valid headers and 148 MB / 82 MB sizes. Try re-extracting from
   `V5E - All Official Assets.7z`. This is the only remaining coverage gap.
4. **Phase 3 (generators)** is the project's actual goal and is blocked on
   data, not code — see the "Phase 3 — what it is blocked on" section of
   `CLAUDE.md`. The 7 non-core clans are **done** (all 16 are extracted and
   verified, from CORE and the Player's Guide); character-creation dot limits
   and predator types are what remain. The 434 extracted NPC stat blocks are
   the natural test set for a validator, because one that flags published NPCs
   is wrong about the rules. Note that only 69% of published NPCs' Discipline
   mentions are in-clan: out-of-clan Disciplines are legal, so a validator must
   **report, not enforce**. That figure is now measured over 125 NPCs rather
   than 104 — an NPC whose clan was unknown could not be checked at all, so
   closing the coverage gap also closed a verification gap.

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
