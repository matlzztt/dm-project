# CLAUDE.md

Working notes for Claude on this repo. Read this before changing extraction code.

> **Picking this up fresh?** This file is the standing guide — how to run the
> pipeline, what the numbers should be, and what has already gone wrong. For
> *where the project is right now* and what to do next, read
> [`docs/roadmap.md`](docs/roadmap.md). Those two cover it; there is no
> separate handoff file, deliberately.

## What this is

A knowledge system over the *Vampire: The Masquerade* 5th Edition rulebooks, so
a Storyteller can generate mechanically-valid content and look rules up mid-session.
Matheus runs the games; he knows the lore deeply and the mechanics less so, which
is what the tool is for.

- **Phase 1 — extraction** (`phase-1-extraction/`): built and verified.
- **Phase 2 — query interface** (`phase-2-queries/`): hybrid retrieval + MCP endpoint.
- **Phase 3 — generators**, **Phase 4 — dashboard**: not started.

Design rationale and the full structural analysis of the PDFs live in
[`docs/phase-1-pdf-structure-analysis.md`](docs/phase-1-pdf-structure-analysis.md).
[`docs/architecture.md`](docs/architecture.md) is the structural tour — what
the pieces are, the record schemas, and how BM25, embeddings and rank fusion
actually work. [`docs/working-together.md`](docs/working-together.md) records
which work is Matheus's and which is mine, and why.
[`docs/roadmap.md`](docs/roadmap.md) is the current plan, written against the
chronicle he is actually running — street level, unsired thin-bloods and
neonates, no sect contact. That brief re-orders Phase 3: feeding mortals and
legal low-power characters first, elders and sect politics never.
Each phase README explains *why* the code is shaped as it is; they are written as
reasoning, not changelog, and are worth reading before editing.

## Setup

```bash
pip install pymupdf wordfreq                                          # Phase 1
pip install torch --index-url https://download.pytorch.org/whl/cpu    # Phase 2, CPU wheel
pip install sentence-transformers
```

Use the CPU torch index. The default PyPI wheel bundles CUDA for ~2.5 GB and
buys nothing: the corpus is embedded once and only the query is encoded live.

The V5 PDFs are **not** in the repo (copyrighted, 1.5 GB). Extract
`V5E - All Official Assets.7z` to `pdfs/V5E - All Official Assets/`, or point
`V5_PDF_DIR` at wherever they live. Every script honours it.

## Run the pipeline

```bash
cd phase-1-extraction
python3 parse_disciplines.py    # CORE Disciplines -> typed records   (~2s)
python3 parse_clans.py          # Clans, CORE + Player's Guide        (~8s)
python3 apply_errata.py         # patch records with official errata
python3 extract_statblocks.py   # stat blocks, all 11 books           (~90s)
python3 chunk_book.py           # whole-book prose chunks, 19 books   (~27s)
python3 build_tables.py         # verified tables -> JSON + review HTML
python3 parse_chargen.py        # predator types + creation limits -> JSON
python3 resolve_xrefs.py        # '(see p. N)' -> links between records

cd ../phase-2-queries
python3 v5index.py              # build the search index               (~3s)
python3 semantic.py             # embed the corpus, once              (~16 min)
python3 ask.py "how does hunger frenzy work"
python3 evaluate.py --ablate    # measured retrieval quality, one pass at a time
python3 mcp_server.py           # MCP endpoint (wired up by ../.mcp.json)
```

**The MCP server caches the index at startup and never reloads it.** Rebuilding
the corpus does not reach a running server: it will keep answering from the
index it loaded, and `coverage()` will keep reporting the old document count.
Restart it after any Phase 1 change. Worse, a rebuilt `index.pkl` with stale
vectors makes `v5index.load()` *raise* on the fingerprint check, so the server
does not start at all and simply disappears from the client's tool list. Re-run
`semantic.py` before restarting.

**`.mcp.json` registers the server for Claude Code in this repo only.** Claude
Desktop reads `%APPDATA%\Claude\claude_desktop_config.json`, which is a
separate file and does not have `v5-rules` in it. The project entry also uses a
relative script path, which only resolves when the working directory is the
repo root; a Desktop entry needs absolute paths.

**Never print to stdout from `mcp_server.py` or anything it imports.** MCP
frames JSON-RPC on stdout and a stray line kills the session. The HF and
transformers loggers default there via rich, so the environment variables and
the stderr logging rebind at the top of that file must stay *above* the
imports. `python mcp_server.py` should emit zero bytes on stdout until a client
speaks to it.

## Regression baseline — check these after any change to `v5extract.py`

| Command | Expected |
|---|---|
| `parse_disciplines.py` | `powers=121 disciplines=11 chunks=29 warnings=0` |
| `parse_clans.py` | `clans=16 traced=171/171 warnings=0` (CORE 9/87, Player's Guide 7/84) |
| `apply_errata.py` | `in_scope=4 -> {'already-fixed': 3, 'applied': 1}` |
| `extract_statblocks.py` | 691 blocks total, 679 clean, **12 flagged** |
| `chunk_book.py` | 8,592 chunks across 19 books (all 19 are the default) |
| `resolve_xrefs.py` | `references=92 resolved=92 cross_book=40` |
| `evaluate.py --ablate` | tuning: keyword 87% hit@1 / 100% hit@3, paraphrase 20% / 40% |
| `evaluate.py --ablate` | held out: keyword 100% / 100%, paraphrase 0% / 11%, definition 67% / 100% |
| `evaluate.py --ablate` | held out 2: definition 70% / 100% |
| `evaluate.py --ablate` | held out 3 (supplement answers): 100% / 100% |
| `parse_chargen.py` | `predator_types=16 summary_rows=16 problems=0` |

`parse_chargen.py`'s zero is only meaningful because the checks were shown to
fire: mutating the source four ways — a Discipline swapped, a Discipline
invented, an entry deleted, a summary row deleted — is caught every time. The
load-bearing check is that the Player's Guide prints each predator type's
Discipline pair **twice**, in the detailed entry and in the summary sheet at
p.62, and those are separate typesettings. Requiring them to agree catches a
transcription slip in either.

Flagged blocks are **excluded from the Phase 2 index** — quarantined means not
shipped as fact. That filter was missing until the setting books were added,
and the omission was invisible because the first four books flagged nothing.
Any check whose input has only ever taken one value has not been tested.

Because a flag removes a record from search, **a check that fires wrongly costs
real coverage.** The mid-word-cut check fired 17 times across 679 blocks and
was wrong all 17 times — it tested V5's proper nouns (`Lodin`, `Banu Haqim`,
`Adahy`) against English word frequency. It was removed rather than tuned: a
check that has never once been right is not a gate. Its replacement,
`missing_attributes()`, tests an `Attributes:` line against the nine
Attributes it must name, which is an expectation it can fail against — and it
found a real defect on its first run.

`v5extract.py` is shared by everything. A change to `role()` or the profiler
will move all six extraction numbers. If any of them shifts, find out why before
moving on — several of today's bugs were caught exactly this way and would
otherwise have been silent.

The `evaluate.py` rows are not interchangeable, and the ordering is the point:
TUNING is fitted, HELD OUT was spent developing the definitions pass, HELD OUT 2
was spent on `CORE_BOOK_BONUS`, and **HELD OUT 3 is the only set nothing has
been tuned against**. Judge a retrieval change by the newest one, and when you
spend it, write another.

HELD OUT 3 exists as a *falsifier*, which is the pattern worth copying. Every
other definition question expects a core-rulebook answer, so a rule that prefers
the core book could not fail against them. Its eight questions name things only
supplements define (Lasombra, the Beckoning, the Rack), so an over-aggressive
core preference breaks them visibly. `CORE_BOOK_BONUS` recovered core
definitions (60% -> 70% hit@1) while leaving that set at 100% — which is what
makes it evidence rather than a fitted number.

**A falsifier sitting near the floor proves nothing.** HELD OUT 3 first read
25% / 50%, and `CORE_BOOK_BONUS` "not harming it" was recorded as evidence. It
was not: a set already near zero cannot demonstrate the absence of harm, because
it has nowhere left to fall. The 25% turned out to be a bug in the *expectations*
(below), and only once the set genuinely sat at 100% did "unchanged" carry
information. Check that a falsifier has headroom before trusting it.

Use `--ablate`, not `--compare`, to attribute a change to a pass. `--compare`
toggles only the semantic weight, so it once appeared to show the definitions
pass was worthless on unseen questions while leaving that pass switched on in
both columns.

Changing the corpus invalidates `vectors.npz` — the fingerprint check in
`semantic.py` will refuse to load it, which is intended. Re-run `semantic.py`.

## How to verify work here

The corpus is rules text. A plausible-looking wrong answer is worse than a
missing one, so verification is not optional and has its own norms.

**Measure against the source, never against your own output.** Check extracted
strings against the PDF's text layer, and page attributions against the page.
Every claim in the READMEs has a check behind it.

**Treat any 100% as a claim to investigate, not a result to report.** This
happened three separate times in one session, always the same shape — a check
that could not return a negative:

- "345 blocks, 0 flagged" — the quality gate had gone blind; names were wrong
  but plausible. Caught by verifying every name against the page.
- "89/89 cross-references resolved" — the resolver fell back to the nearest
  record at any distance, so `p. 219` "resolved" to a table on `p. 216`.
  Bounding the fallback gave a real 66%.
- "100% of tables verified" — before the human check found four errors.

If a metric cannot fail, it is not measuring.

**A metric you tuned against is not evidence.** Adding the semantic pass moved
paraphrase hit@3 from 40% to 80% on the 20-question set — and from 11% to 33% on
18 questions written afterwards and never used to pick a parameter. hit@1 on
those went 0% to 0%. Both numbers are real; only the second is a measurement.
The tuning set had been used to choose four boosts before it was used to
evaluate a fifth, and at 20 questions a weight that rescues one case looks
exactly like a genuine improvement. Keep the two sets separate, pick parameters
on the tuning set, and quote the held-out one. When adding held-out questions,
find the answer by searching the corpus text for the defining passage and
reading it — never by looking at what the ranker returned, which makes the set
agree with the tool by construction.

**Suspect your combination before your components.** The semantic pass looked
useless on held-out paraphrase until the fusion was fixed. It had in fact ranked
*Resonance* second for "does the blood taste different depending on the person's
mood"; the score blend then discarded it, because max-normalised BM25 leaves a
dense pack of loosely-related documents at 0.7–1.0 that outvotes a good semantic
hit at 0.88. Switching to reciprocal rank fusion tripled held-out paraphrase
hit@3 **on identical embeddings**. Before concluding a signal is weak, check
that the thing consuming it is not throwing it away.

**Suspect the harness before the data.** Three "extraction failures" turned out
to be bugs in the check: reading order differs from raw page order (columns), a
soft hyphen tokenises `reach­ing` as two words, and a fresh directory was
missing hand-verified input. Fix the harness, then re-measure. The clan
verifier repeated the lesson exactly: it reported 13 untraceable fragments that
were all in the book, because it compared de-hyphenated extraction output
against a raw text layer that still had `Bane Se-\nverity` broken across lines.

**Check the tail, not just the head.** The clan Banes' failure mode was never a
wrong string — it was a field that did not stop, absorbing the next clan's
lore. A runaway field still *begins* perfectly, so a check that samples the
start of a value cannot see it. `parse_clans.verify` samples head, middle and
tail, and a length column in the report makes a runaway obvious at a glance
(Brujah 231 chars against Tremere's 5,371 was the tell).

**When a change deletes text, check the deletions are recoverable.** The stat
block numbers do not move when a field stops swallowing prose, so nothing in
the regression table can see whether the change cut too much. The check that
can: take every span the change removed and look for it in that book's prose
chunks. It found three real defects the extraction counts were blind to — an
italicised book title mid-value being read as a block name, a Skills list cut
at a column break, and a `Clan:` field that swallowed 190 characters of lore
after the first fix over-corrected. Ask what a change *removed*, not only what
it changed.

**The same bug was still live in a different parser, for a year, unflagged.**
`extract_statblocks` appended any body text following a label onto that
label's value, on the theory that values wrap across column breaks. They do —
but so does the write-up after the block, and nothing separated the two. 86 of
679 blocks carried foreign prose in a field and only 11 were flagged for
anything; `SYLVIA ROANHORSE`'s Disciplines ran to 1,697 characters against a
median of 39. When you fix a failure mode, grep for the shape of it elsewhere:
the fix here was the length check the clan parser already had.

**The errata is a free correctness test.** `apply_errata.py` reports
`applied` vs `already-fixed`. It independently names powers, pages and
Discipline levels; if extraction drifts, entries stop matching. Note that this
PDF printing already incorporates most of the errata — do not assume otherwise.

## Running long jobs on this machine

**7.8 GB of RAM, and `torch` needs about a gigabyte of commit just to load its
DLLs.** With a game running, free commit dropped to 536 MB and both
`semantic.py` and `ask.py` died before doing any work — `WinError 1455` and an
OpenBLAS allocation failure respectively. Neither is a code fault. Check free
memory before starting a build, and treat the bge-base experiment as needing
the machine to itself.

**Never pipe a long background job through `tail`.** It buffers until the
process exits, so a *failed* build and a *running* build look identical — both
produce an empty file. That one unreadable signal caused two wrong conclusions
in a row, and then a duplicate build. Redirect to a log file instead.

**Verify a background job by its process, not its output.** A Python process
running a transformer holds hundreds of MB and burns CPU continuously. A build
that looked alive had 0.3 CPU-minutes and 1 MB — it had failed almost
immediately. `Get-Process python | Select Id,CPU,WorkingSet64`.

**Batch corpus changes.** Every Phase 1 change invalidates the vectors and costs
a ~15 minute re-encode during which the tool does not work. Three separate
changes cost three rebuilds when one would have done.

## Gotchas discovered the hard way

These are V5 typesetting habits that broke naive extraction. All are handled in
`v5extract.py`; the comments there explain each in place.

- **Style alone is ambiguous across books; style plus position is not.** Font
  names differ per book, and the same style means different things in different
  books. Every fix adds a positional or corpus-level constraint rather than a
  per-book exception.
- **Names are printed twice at identical coordinates** (black under white, faking
  a knockout), so the text layer reads `FRANKLIN BRYANT FRANKLIN BRYANT`.
- **Small-caps faces render the initial at full size and the rest at ~70%**, so a
  size-based test splits `System` into `S` + `ystem`.
- **A heading opens a paragraph but may wrap.** Cults sets stat *values* in accent
  crimson at body size, so wrapped value lines otherwise read as headings.
- **Page furniture is not only top and bottom.** Blood Sigils prints a chapter
  banner and tab in the *outer margin* on every page of a chapter.
- **A fixed page-sampling stride aliases with recto/verso.** The profiler sampled
  every 6th page from an even start; a running head printed only on odd pages was
  never seen at all. Sample consecutive *pairs*.
- **Uniqueness beats plausibility.** `Vampire: The Masquerade` passed every
  heuristic gate while silently naming 14 stat blocks. Flagging any name shared
  by more than two blocks caught it at once — and the same signal *repairs*
  them: a name known to be wrong is dropped for the next candidate on the
  stack, which is usually the real heading the running head had outranked.
- **An unbounded fallback is not a fallback, it is a guess.** Naming took the
  nearest preceding heading at any distance, so all ten Oblivion powers in
  Chicago by Night were named `WAUNEKA` after a loresheet six pages earlier.
  Bound it — but measure the bound. 78% of blocks are named from their own page
  and the furthest genuine case is four pages back; the intuitive bound of one
  page cost 87 correctly-named blocks.
- **A stale trail is worse than a missing one when it is displayed.** The
  `section` breadcrumb had the same staleness and none of the scrutiny,
  because nothing flags it: the Chicago books set NPC names as `h_section`, so
  `FELICIA PAGE` was reported as the section of 16 unrelated blocks and shipped
  on every search result. Distance was the wrong fix (a real section spans a
  dozen pages); identity was the right one — **if some block in the book is
  named that, it is a name, not a section.** Look at the fields nothing checks;
  they are where the wrong answers accumulate. The `chapter` half is still
  wrong in one place (Chicago by Night's Oblivion powers report chapter
  `WAUNEKA`) and neither test can fix it — see the Phase 1 README for why, and
  do not reach for a threshold.
- **A derived field needs a check aimed at the derivation, not at the record.**
  A clan's name is not printed with its mechanics; it comes from the adjacent
  `<Clan> Archetypes` heading — which CORE prints *before* the mechanics and
  the Player's Guide *after*. Reusing CORE's rule shifts every Player's Guide
  record by one clan: Hecata's Disciplines labelled `Banu Haqim`, Tzimisce
  dropped, the first block nameless. Nothing in the regression table moves —
  traceability still reads 84/84 and every "exactly 3 Disciplines" check still
  passes — because those check the *text*, which genuinely does come from the
  page claimed. Only comparing the name against the book's table of contents
  catches it. When a field is inferred rather than read, ask what would still
  be true if the inference were wrong.
- **A filename is an identity, and truncating one forks it.** `chunk_book.py`
  capped its output name at `slug(title)[:40]` while `extract_statblocks.py`
  did not cap at all. Exactly one title is long enough to notice —
  `chicago-supplement-let-the-streets-run-red` is 42 — and it landed on disk
  as `...run-r.chunks.jsonl`. `resolve_xrefs.build_index` derives the book from
  the *filename*, so that book existed there as two, and a reference inside it
  could never resolve against its own 689 prose chunks. The ids inside the file
  were always the full slug, which is exactly why nothing caught it. Fixed;
  the two coverage rows are now one book of 794 entries.
- **Tables: the risk is structure, not characters.** All four errors found by
  human review were row/cell *grouping* — a note shared across rows, a paired
  two-column table read as two separate ones. The text layer cannot express
  grouping, so anything beyond a flat label→value table must be checked against
  the rendered image.

## Files that are source, not output

`phase-1-extraction/out/` is mostly regenerable and gitignored, with exceptions:

- **`tables_verified.md`** — hand-transcribed, checked against the printed book
  by Matheus. Nothing regenerates this. `build_tables.py` derives the JSON and
  the review HTML from it. Edit the markdown, then re-run.
- **`predator_types.md`**, **`character_creation.md`** — likewise hand-verified
  source. `parse_chargen.py` derives the JSON. **These pages are prose, not
  tables**, which is why they are transcribed rather than extracted: a
  paragraph and a bullet list per predator type gives a style-driven extractor
  nothing to key on. The roadmap asked for a table transcription and there was
  no table to transcribe — the `kind` field on the retrieval result said
  `prose` and was read past.
- **`*report*.md`** — committed deliberately, so a diff shows when a code change
  moved the counts.

## Next steps

1. **Recover the paraphrase loss from the corpus expansion.** Going from 5 to
   19 books cost held-out paraphrase hit@3 (33% → 11%) and tuning paraphrase
   hit@3 (80% → 40%): more documents, more competition. Definitions were
   recovered by `CORE_BOOK_BONUS`; paraphrase was not. The measured fix is a
   larger embedding model, **not** a cross-encoder rerank — recall, not
   ranking, is the binding constraint. Held-out paraphrase recall is 56% at
   *both* @20 and @50, so four of nine answers are never retrieved at all and
   reranking the top 20 cannot reach them.
2. **Ranking across 19 books has new confusions.** 'Who is the prince of
   chicago' returns Milwaukee's prince from Let the Streets Run Red at *high*
   confidence, though Chicago by Night names Prince Jackson. More books make
   near misses closer, so the confidence signal got less useful as coverage
   grew.
4. ~~Recover the 51 quarantined stat blocks.~~ **Done** — 691 blocks, 12
   flagged. The remaining 10 in Gehenna War are honest: its rituals print the
   power name inside the body paragraph, so there is nothing to read it from.
5. **Harder held-out keyword questions.** The nine in `evaluate.py` are
   near-exact heading matches, so they score 100% and cannot fail.
6. **Use the resolved cross-references at query time** — records carry `xrefs`.
7. **Three source PDFs are damaged** — Boston by Night, The Fall of London and
   In Memoriam open to zero pages (`is_repaired=True`, no page tree) despite
   valid headers and 148 MB / 82 MB sizes. Try re-extracting from the `.7z`.

## Phase 3 — what it is blocked on

The generators are the point of the project, and an NPC generator is the
obvious first one. It needs mechanically-valid output, which means it needs
data it can be *checked* against rather than prose it can imitate.

`parse_clans.py` supplied the first missing piece: in-clan Disciplines are the
single constraint that makes a vampire stat block legal. Still missing, in
rough order of how much they block generation:

1. ~~**The other clans.**~~ **Done** — all 16 playable clans, 171/171 traced.
   The seven are *all* in the Player's Guide, not split with the Companion as
   this file previously said; the Companion reprints three of them and is used
   as an independent witness (9/9 Discipline mentions agree) rather than as a
   second source of record. "Same parser shape, different chapter" held, but
   every one of the three differences bit: `Clans` is a level *1* TOC entry
   there and level 2 in CORE, the closed Discipline vocabulary was missing
   Oblivion, and `<Clan> Archetypes` follows the mechanics instead of preceding
   them. Only the first fails loudly — see the Phase 1 README.
2. **Character-creation limits** — attribute and skill dot spreads, starting
   Discipline dots. Mostly in the Characters chapter (printed p.135+). The
   Player's Guide reprints these as a "Vampire Traits and Types Summary Sheet"
   (printed p.64), which is a table-shaped layout and therefore the risk is
   *grouping*, not characters — check it against the rendered image.
3. **Predator types** (printed p.175) — they set feeding, and adjust
   Disciplines and Backgrounds. The Player's Guide adds more (printed p.108).

The 434 extracted NPC stat blocks are the natural test set: a validator that
flags published NPCs as illegal is wrong about the rules, which makes it a
check that can fail rather than a rubber stamp. Note that 125 of them name both
a clan and Disciplines, and only 69% of those Discipline mentions are in-clan —
out-of-clan Disciplines are legal and common, so a validator must report rather
than enforce. That population was 104 before the seven clans were added: an NPC
whose clan is unknown cannot be checked at all, so a coverage gap is also a
verification gap. (Cleaning the runaway `disciplines` field barely moved this:
69% → 70% by an independent count. The lore the field was absorbing turns out
rarely to name Disciplines outright, which is worth knowing before treating
the rate as a data-quality signal.)

## Keeping the documentation true — do this every time

**Documentation goes stale silently, and a stale number is believed.** This has
cost real time repeatedly: a committed `xrefs_report.md` still described a
five-book corpus and sent a whole investigation down the wrong path; `CLAUDE.md`
and `HANDOFF.md` disagreed about the NPC count (434 vs 143) and nothing noticed;
the root `README.md` claimed 345 stat blocks and 3,751 documents long after they
were 691 and 9,460.

So treat the docs as part of the change, not as a follow-up:

1. **If a number moved, find every file that states it.**
   `grep -rn "<old number>" --include=*.md .` before you commit. Numbers live in
   `README.md`, `CLAUDE.md`, `docs/`, and both phase READMEs.
2. **Re-read the claim you are about to leave in place.** If it says "verified",
   ask what check produced that and whether it still runs.
3. **Delete rather than annotate.** A file that needs a "this section is out of
   date" note should have been edited. `HANDOFF.md` was deleted for this reason
   — it duplicated `CLAUDE.md`, went stale by design, and two files both saying
   "read me first" is worse than one.
4. **State the date on anything that describes a moment** rather than a
   durable fact, and put durable facts here instead.

Where things belong, so a fresh instance is not hunting:

| File | Owns |
|---|---|
| `README.md` | the front door: what this is, current counts, where to look |
| `CLAUDE.md` | how to work here: pipeline, baselines, verification norms, gotchas |
| `docs/roadmap.md` | current state, what is next, who does it |
| `docs/architecture.md` | how the machinery works, and the schemas |
| `docs/working-together.md` | division of labour, and mistakes worth not repeating |
| phase READMEs | why each phase is shaped as it is, including failed approaches |

## Style

Matheus prefers concise, direct answers with minimal preamble. Report what
changed and what it cost; skip the recap.

**Open by saying where the project actually is** — a one-or-two line orientation
showing you have checked the current state rather than assumed it, before doing
anything. **Close by saying what he should do next**, separating what he does
himself from what he should hand back, and be specific about which. He is a
capable technical generalist, not a specialist: explain the reasoning, not just
the conclusion, and do not assume familiarity with retrieval or PDF internals.

He engages with the reasoning and pushes back on numbers that look off, which
has repeatedly led somewhere useful. When he questions a metric, take it
seriously and check — he has been right more than once.
