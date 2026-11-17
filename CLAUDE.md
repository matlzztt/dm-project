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
- **Phase 3 — generators** (`phase-3-generators/`): feeding scenes, a legality
  validator, a street coterie generator and a district generator (places, a
  mostly-mortal cast, and the web between them). Built and self-checking.
- **Phase 4 — the board: cancelled 2026-08-13.** It was specified the day
  before as a general file-backed board over typed entities, and `git rm`'d
  without a line of code being written. Matheus's call and it is the right one:
  *"estaremos jogando fora tempo e dinheiro em algo secundário. montar a mesa
  vem primeiro."* The tool is finished; the chronicle is alive and is the
  product. **Do not resurrect it, and do not propose a UI.** The one durable
  idea in that brief — entities as markdown files with typed frontmatter —
  survived, moved into [`docs/chronicle-model.md`](docs/chronicle-model.md),
  and is now the whole schema rather than a layer under a board. Obsidian is
  the interface.

Design rationale and the full structural analysis of the PDFs live in
[`docs/tool/phase-1-pdf-structure-analysis.md`](docs/tool/phase-1-pdf-structure-analysis.md).
[`docs/tool/architecture.md`](docs/tool/architecture.md) is the structural tour — what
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

**Then check the unpack finished.** `7z l` prints every member's size, so diff
that against the directory. Three books spent a year documented as *damaged*
because their files were truncated — a PDF missing its tail opens to zero pages
and looks exactly like a corrupt one — and the Storyteller's Toolkit PDF was
missing from disk entirely without anything noticing. Both were found by that
one-line comparison, not by anything in the pipeline.

## Run the pipeline

```bash
cd phase-1-extraction
python3 parse_disciplines.py    # CORE Disciplines -> typed records   (~2s)
python3 parse_clans.py          # Clans, CORE + Player's Guide        (~8s)
python3 apply_errata.py         # patch records with official errata
python3 extract_statblocks.py   # stat blocks, all 11 books           (~90s)
python3 chunk_book.py           # whole-book prose chunks, 21 books   (~30s)
python3 build_tables.py         # verified tables -> JSON + review HTML
python3 parse_chargen.py        # predator types + creation limits -> JSON
python3 parse_toolkit.py        # Toolkit victims + sites -> typed records  (~8s)
python3 parse_coteries.py       # the 21 coterie types -> typed records   (~6s)
python3 resolve_xrefs.py        # '(see p. N)' -> links between records

cd ../phase-2-queries
python3 v5index.py              # build the search index               (~3s)
python3 semantic.py             # embed the corpus, once              (~16 min)
python3 ask.py "how does hunger frenzy work"
python3 evaluate.py --ablate    # measured retrieval quality, one pass at a time
python3 mcp_server.py           # MCP endpoint (registered in claude_desktop_config.json)

cd ../phase-3-generators
python3 v5data.py                     # load the records, check them against the corpus
python3 feeding_scene.py              # a victim, a site, and what the blood is worth
python3 validate_character.py --npcs  # legality over the published NPCs -> report
python3 coterie.py                    # a street crew with a printed coterie type
python3 neighbourhood.py              # a district: places, mortals, and the web
```

**Phase 3 reads Phase 1's outputs and adds nothing to the index.** The Toolkit
victims and sites are already searchable as prose chunks, so indexing typed
duplicates would change the corpus and cost a re-encode to duplicate what
retrieval already returns. `load_docs` returns 10,110 — check it rather
than assume it after any Phase 1 change.

**The MCP server caches the index at startup and never reloads it.** Rebuilding
the corpus does not reach a running server: it will keep answering from the
index it loaded, and `coverage()` will keep reporting the old document count.
Restart it after any Phase 1 change. Worse, a rebuilt `index.pkl` with stale
vectors makes `v5index.load()` *raise* on the fingerprint check, so the server
does not start at all and simply disappears from the client's tool list. Re-run
`semantic.py` before restarting.

**The server is registered once, in
`%APPDATA%\Claude\claude_desktop_config.json`** (absolute paths and `-u`, added
2026-07-30 in `8269a5d`). So "restart the MCP server" means quitting and
reopening Claude Desktop.

**`.mcp.json` was deleted on 2026-09-11, and it had been broken for a while.**
It pointed at the base interpreter, `pythoncore-3.14-64\python.exe`, not
`.venv`. Torch and sentence-transformers are only in the venv, so that copy
raised on import and vanished from the client's tool list. That is the same
symptom as the 60-second handshake timeout described above, which is a good way
to waste an afternoon.

It also stopped being a second surface. Claude Code now runs inside the Claude
Desktop app and reads the Desktop config, so both registrations fired in one
session and started two servers. Each one loads its own copy of the index, and
on a 7.8 GB machine that cost about a gigabyte for nothing. See §Running long
jobs on this machine.

Until 2026-08-01 this section claimed the Desktop config "does not have
`v5-rules` in it". It has had it since `8269a5d`, a commit whose own subject
line is "register the server with Claude Desktop". The note was written against
the state before that commit and outlived it, which is the exact failure this
file's last section is about.

**Never print to stdout from `mcp_server.py` or anything it imports.** MCP
frames JSON-RPC on stdout and a stray line kills the session. The HF and
transformers loggers default there via rich, so the environment variables and
the stderr logging rebind at the top of that file must stay *above* the
imports. `python mcp_server.py` should emit zero bytes on stdout until a client
speaks to it.

**The server "crashing" is a 60-second handshake timeout, and it is not a
crash.** Diagnosed 2026-08-19 from the Desktop log. `mcp_server.py` loads the
index before `mcp.run()`, and the process does not read stdin until `mcp.run()`
— so the client's `initialize` request goes unanswered for the whole load, and
Claude Desktop cancels it at exactly 60s (`notifications/cancelled`, then
`Server transport closed (renderer released port)`). The client then tears down
a server that was still starting, which in the log is indistinguishable from a
process that died. Over the log's history the handshake succeeded at 20-56s and
failed at the 60s cut; one session answered at **62s**, two seconds late.

**The load cannot be deferred, and the two obvious fixes both deadlock.** Once
the stdio transport is up, this process can no longer import a C extension:
mcp reads stdin on a worker thread, that thread sits in a blocking read
whenever no request is in flight, and an `import numpy` on *any* thread then
stops forever inside `create_module` — verified by faulthandler showing the
same frame at 25s, 50s and 75s. So a lazy `index()` hangs the first tool call,
and a background warm thread hangs itself. Ten lines reproduce it with neither
mcp nor asyncio present: start a thread reading lines from a stdin pipe, then
`import numpy` on the main thread — 0.1s without the thread, never with it.
Windows, CPython 3.14. Everything heavy must be imported before `mcp.run()`,
including the warm-up query, because encoding pulls in further torch modules.

**What decides whether it makes the deadline is the page cache, not the code.**
The load is ~6s with torch's DLLs resident and 20-30s cold, and `import
sentence_transformers` is essentially all of it (torch 2.4s, the rest 16s cold
/ 6s hot; `USE_TF=0` and friends were measured and change nothing). That is
about a gigabyte read off disk, so it fails when the machine is under memory
pressure — the same 7.8 GB constraint as the long-jobs section below. Startup
now logs `index loaded in %.1fs` and `model warm in %.1fs` to stderr, so the
client's log says which of the two things happened. Making this reliably fast
means not importing torch at query time at all; nothing smaller helps.

## Regression baseline — check these after any change to `v5extract.py`

| Command | Expected |
|---|---|
| `parse_disciplines.py` | `powers=121 disciplines=11 chunks=29 warnings=0` |
| `parse_clans.py` | `clans=16 traced=171/171 warnings=0` (CORE 9/87, Player's Guide 7/84) |
| `apply_errata.py` | `in_scope=4 -> {'already-fixed': 3, 'applied': 1}` |
| `extract_statblocks.py` | 828 blocks total, 814 clean, **14 flagged** |
| `chunk_book.py` | 9,107 chunks across 21 books (all 21 are the default) |
| `resolve_xrefs.py` | `references=93 resolved=93 cross_book=40` |
| `evaluate.py --ablate` | tuning: keyword 93% hit@1 / 100% hit@3, paraphrase 20% / 40% |
| `evaluate.py --ablate` | held out: keyword 100% / 100%, paraphrase 0% / 11%, definition 67% / 100% |
| `evaluate.py --ablate` | held out 2: definition 60% / 100% |
| `evaluate.py --ablate` | held out 3 (supplement answers): 100% / 100% |
| `evaluate.py --ablate` | held out 4 (paraphrase): 8% / 8%, flat across all four pass configurations; recall@20 and @50 both 25% |
| `evaluate.py --ablate` | held out 5 (paraphrase, supplement answers): 0% / 0%, flat across all four; recall@20 and @50 both 25% |
| `check_question_set.py` | `HELDOUT5` problems=0; TOTAL problems=11, all of them pre-existing overlaps between TUNING, HELD OUT and HELD OUT 2 |

The 2026-08-01 chunker work moved the tuning row (keyword 87→100% hit@1,
paraphrase 20→40% / 40→60%) and left **all three held-out sets bit-identical**.
Read that the way this file insists on elsewhere: the tuning set is fitted, so
its improvement is not evidence, and the honest summary is that recovering
44,423 characters of dropped text changed retrieval quality *not at all* where
it could be measured. It was a correctness fix, not a retrieval fix, and the
held-out sets are what say so.
| `parse_chargen.py` | `predator_types=16 summary_rows=16 skills=27 thin_blood_traits=16 problems=0` |
| `parse_toolkit.py` | `victims=100 sites=100 problems=0 chunk_disagreements=0` |
| `parse_coteries.py` | `coterie_types=21 summary_rows=21 values_checked=61 also_in_core=15 no_sect_standing=13 disagreements=3 problems=0` |
| `v5data.py` | `clans=16 predator_types=16 coterie_types=21 victims=100 sites=100 npc_stat_blocks=563 verified_tables=24 problems=0` |
| `validate_character.py --npcs` | `checked=435 with_errors=0 notes=300` |
| `validate_character.py --self-test` | `error checks exercised=11 not_firing=0` |
| `coterie.py --check 500 --seed 1` | `generated=500 with_errors=0 notes=378`; `crews=50 coterie_types_used=12 illegal_types=0` |
| `neighbourhood.py --check 100 --seed 1` | `districts=100 kindred=300 with_errors=0`; placement 3.6% cast+resonance / 4.6% cast / 82.7% resonance / 9.2% arbitrary; hunting grounds 2.0% predator+resonance / 3.3% predator / 68.3% resonance / 26.3% arbitrary |

`parse_toolkit.py`'s `chunk_disagreements` reached 0 on 2026-08-01, and how it
got there is the point. It sat at 1 for months: `85 Stadium`, whose supporting
cast contains an italicised cross-reference. An italic item was `flavour`
rather than prose, so it flushed `chunk_book.py`'s buffer, and the fragments
either side fell under `MIN_CHUNK_CHARS` and were dropped — the chunk shipped
starting `Core p. 326)` with its label gone. **That one visible case was one of
1,756.** Inline emphasis is italic in every book, and every instance was
splitting a sentence and discarding whatever landed under 120 characters.

The number is a cross-parser check: `parse_toolkit` reads the PDF itself and
compares against what `chunk_book` produced, so it witnesses the chunker from
outside. It is the reason the fix could be confirmed rather than asserted. If
it moves above 0, something in the chunker broke.

Phase 3's zeros are only worth reading because the error paths are exercised on
every run. `validate_character.py --self-test` puts eleven characters that are
each illegal in exactly one way through the same code, and the report prints
how many checks failed to fire. `coterie.py --check` validates every character
it generates: it reported **61 errors** on its first run, which turned out to be
two real bugs — the validator applying the 2+1 Discipline rule to thin-bloods,
whom the summary sheet exempts, and the generator handing thin-bloods a predator
type's free Discipline dot, which they cannot have at all.

`parse_coteries.py` earns its numbers the same way, and its `disagreements`
column is the interesting one. The Player's Guide prints all 21 coterie types
**twice** — a summary table at pp.156-157 and detailed entries at pp.158-168 —
so requiring the two to agree is a check the book itself can fail, and it does:
**Champions' summary row requires Herd ••• and Suspect (•) while its entry on
p.159 requires Allies • and Enemies (••)**, and Saboteur's row lists Resources
where the entry puts Resources under *Possible extras*. Those three are
editorial, not extraction — confirmed by pulling the table's geometry and
checking the requirement line sits in Champions' own block rather than being
reading-order drift from Blood Cult's. They are reported as `~` disagreements
rather than `!` problems, and counted, so a *new* one shows up as a change
instead of hiding among them.

Two things that looked like parser bugs and were the book: **`Domain: None` is
a printed value** (a Fugitive coterie is on the run, a Nomad one has no turf),
and Saboteur prints its Domain under *Possible extras* rather than as a
prerequisite. Flagging either as "no Domain parsed" was the check being wrong
about four real entries.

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
was spent on `CORE_BOOK_BONUS`, HELD OUT 3 was spent as the falsifier for it,
HELD OUT 4 was written to replace them, and **HELD OUT 5 (2026-08-12) is the
newest and, with HELD OUT 4, one of the two nothing has been tuned against**.
Judge a retrieval change by the newest one, and when you spend it, write
another.

HELD OUT 5 is twelve paraphrase questions whose answers are printed **only in
supplements**, across eight books — the falsifier HELD OUT 3 is for
definitions, one group over: anything that prefers the core book breaks it
visibly. It reads **0% hit@1 / 0% hit@3, recall@20 and @50 both 25%**, flat
across all four pass configurations. Before reporting that zero, both checks
were run: every expectation is reachable (`problems=0`), and an on-vocabulary
probe reaches all twelve answers, eleven in the top two. So the misses are real
retrieval failures, and **two independent sets now agree the constraint is
recall rather than ranking**. At 0% it detects gain and cannot detect harm.
Provenance and the twelve verified quotes: `phase-2-queries/heldout5_supplement_paraphrase.md`.

HELD OUT 4 (2026-08-12) is twelve paraphrase questions scored on book+page with
no name fallback, written by reading the core rulebook rather than by consulting
the ranker, and aimed at pages the four older sets do not expect. Two caveats
that do not appear in its numbers: it was written by Claude rather than by
Matheus, so the author is also the tuner, and its phrasing comes from the same
distribution the embedding model was trained on, so it may be systematically
easier than a real table's. **At 8% it detects gain but not harm** — a set that
low has nowhere to fall, the property that made HELD OUT 3's original 25%
worthless as evidence. Ten questions from Matheus are still worth having.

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

**A corpus change is not always visible in the document count.** Adding the 27
Skill names to `character_creation.json` left `load_docs` returning 9,460 — its
value at the time, and the same number as before the change — while altering
the text of the one `reference` document
built from that file. The fingerprint caught it and nothing else would have.
After touching anything Phase 1 writes, compare
`semantic.fingerprint(v5index.load_docs(...))` against the value stored in the
vector file, rather than checking that the count is unchanged.

**And the fingerprint cannot see metadata.** It hashes each document's `id`
and the *length* of its text, so a corrected `page`, `book` or `fields` value
changes what the tool cites while leaving the fingerprint identical — which is
correct for the vectors (the embedded text really is unchanged, so no re-encode
is needed) and wrong for the index. Six predator-type page citations were fixed
on 2026-08-12 and `index.pkl` had to be rebuilt by hand; nothing would have
complained if it had not been. After a metadata-only correction: re-run
`v5index.py`, skip `semantic.py`, restart the server.

**A citation nothing re-reads is an assertion.** Those six wrong pages had been
in a *hand-verified* transcription since 2026-07-31 and were found only when
`v5data.check_sources()` started re-reading one printed sentence per predator
type off the page each record cites — two failed on the first run. The
transcription's Discipline pairs were checked against an independent printing
and were right; its page numbers were checked against nothing. Verify each
field against something, not the record as a whole.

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

The Toolkit parser repeated it a fourth time, in a check written *because* the
raw text layer is a genuinely independent code path: it reported 16 values
missing that are printed exactly as parsed. A value wrapping across a column
break is contiguous in reading order and split in raw order, so the joined
string cannot appear in `get_text()` however it is normalised. Verify the
*fragments* against the raw layer and the *join* against a second state machine
— and say which check witnesses which, because "verified against the PDF" would
otherwise imply both.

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

**Console output is UTF-8, and had to be made so explicitly.** Windows defaults
a Python process's stdout to the ANSI code page, so an em dash left as cp1252
`0x97` and every UTF-8 consumer rendered it as a replacement character. The
books are full of em dashes, bullets and curly quotes, so each CLI entry point
now calls `sys.stdout.reconfigure(encoding="utf-8")`. `mcp_server.py` is
deliberately **not** patched: its stdout is a protocol channel and the MCP
library owns the encoding there.

Do not confuse that with real corruption. `player-s-guide.chunks.jsonl` used to
hold 10,714 genuine U+FFFD on disk -- the book's alphabetical index at printed
pp.244-246, whose dot leaders PyMuPDF cannot map. **Fixed 2026-08-01, and the
corpus now contains zero U+FFFD**, so any that reappear are new.

The fix is worth knowing because the obvious one was wrong. Dropping chunks by
their U+FFFD density would have deleted a real record: the index begins
mid-page, so the first affected chunk was 65% Homuncular Servant stat block and
35% dot leaders. The rule is per *page* instead — a page whose text layer is
more than 20% unmappable carries no readable text. Across all 21 books exactly
three pages exceed zero and all three are that index, at 0.734-0.746; every
other page is at 0.000, so the threshold is set in an empty interval rather
than fitted to anything.

The core rulebook turned out to have the same defect, and nothing had ever
flagged it because *its* dot leaders map cleanly to digits. It surfaced only
when chunks stopped spanning outline chapters (below), which finally let
`SKIP_CHAPTERS` see that those pages were the Index.

## Running long jobs on this machine

**7.8 GB of RAM, and `torch` needs about a gigabyte of commit just to load its
DLLs.** With a game running, free commit dropped to 536 MB and both
`semantic.py` and `ask.py` died before doing any work — `WinError 1455` and an
OpenBLAS allocation failure respectively. Neither is a code fault. Check free
memory before starting a build, and treat the bge-base experiment as needing
the machine to itself.

**Pin the thread count. It saves 714 MB per server and costs no speed.**
Measured 2026-09-11 on the running `mcp_server.py`, commit at each import:

| Stage | Default | `*_NUM_THREADS=1` |
|---|---|---|
| `import numpy` | 371 MB | 18 MB |
| `import torch` | 535 MB | 181 MB |
| `import sentence_transformers` | 1077 MB | 369 MB |
| `v5index.load()` | 1523 MB | 813 MB |
| after first search | **1739 MB** | **1025 MB** |

The first search took 5.4s in both runs. The saving is almost all OpenBLAS
thread arenas: numpy sizes per-thread scratch buffers off the 12 logical cores,
and `torch.get_num_threads()` returns 8. Nothing touches those buffers. RSS was
957 MB while commit was 1739 MB, so about 780 MB was reserved and never used.

**Windows charges reservations against the commit limit, so that 780 MB was
real.** It is why the server dies under memory pressure while Task Manager shows
plenty of headroom. `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`,
`MKL_NUM_THREADS` and `NUMEXPR_NUM_THREADS` are all set to `1` **at the top of
`mcp_server.py`**, in the same block as the HF settings and for the same reason:
they must be in place before the imports. Verified with nothing set in the
shell: 1042 MB, and `torch.get_num_threads()` returns 1. Set them for any batch
job here too.

**They are not in the client's config, and that was tried first.** The four
variables were added to `claude_desktop_config.json` on 2026-09-11 and the app
reverted them about four minutes later, while still running: it holds the whole
config in memory and rewrites the file from that copy, so `mcpServers` went back
to its pre-edit state while `preferences` advanced. Restarting the app does not
help, because the pre-quit write happens first. **Do not put settings this
server depends on in that file** — put them here, where they are version
controlled and also apply to `python mcp_server.py` from a shell. They use
`setdefault`, so an explicit value from the environment still wins.

**What is left is about 1 GB in two halves**, and both are reducible if it ever
matters. Roughly 560 MB is torch, to run a 33M-parameter model whose weights are
130 MB; `fastembed` runs `bge-small-en-v1.5` on ONNX with no torch at all, and
the GOTProject search already does this. The other 444 MB is `index.pkl`
expanding from 44 MB on disk, which is the five posting dicts over 10,110
documents. A Python int costs 28 bytes and a dict slot about 100. Packing the
postings into numpy arrays would reclaim most of it without touching the
ranking. Neither is done.

**MCP servers are per-session, so each open client multiplies all of this.**
Two Claude sessions means two full sets of servers. Before a build or a game,
check with `Get-Process python | Select Id,CPU,WorkingSet64` and close a spare
session.

**The venv `python.exe` is a 255 KB redirector, not an interpreter.** Python
here comes from the Python Install Manager, and its venv launcher re-execs the
real interpreter as a child. So every server shows up as two processes: a 1 MB
stub holding the PID, and the child holding the 1.7 GB. Killing the stub reaps
the child. This misleads both Task Manager and any script that reads the stub's
memory, and it makes a `Stop-Process` loop over both PIDs report a spurious
"cannot find a process" for the child that already died.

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
- **A list ends where the fields run out, not where the labels stop.** The
  Toolkit prints a hundred sites as `label: value` lines, so "an unrecognised
  label ends this entry" looks like the obvious rule — and it silently cost
  `47 Hospital` its `other systems` field, because that entry prints its
  Resonance as a roll and each outcome is its own colon-led line (`1-6:
  Melancholy,`). But the *hundredth* site is followed by a page of omens, every
  one of which is also a colon-led line. What separates them is completeness:
  an unrecognised label ends the entry only once every field of that chapter
  has been filled.
- **Tables: the risk is structure, not characters.** All four errors found by
  human review were row/cell *grouping* — a note shared across rows, a paired
  two-column table read as two separate ones. The text layer cannot express
  grouping, so anything beyond a flat label→value table must be checked against
  the rendered image.
- **A chunk inherits its chapter and page from its *first* item, so anything
  that makes buffers run longer changes what they are labelled.** Letting
  inline emphasis stop flushing was a pure recovery of dropped text, and it
  deleted four pages of Chicago Folios fiction: the merged buffer now opened on
  printed p.3, whose outline chapter is `Table of Contents`, and `SKIP_CHAPTERS`
  discarded the lot. The outline chapter can change at a page boundary with no
  heading item to flush on, and nothing had ever forced a flush there — the
  italic flush had been hiding it by accident. `add()` now flushes when the
  chapter of the incoming item differs from the chapter the buffer opened in.
  **The counts could not see this**: chunks went *down*, which a merge is
  supposed to do. Only diffing the actual text found it, which is why "check
  what the change removed" is a standing rule and not advice.

## Files that are source, not output

`phase-1-extraction/out/` is mostly regenerable and gitignored, with exceptions:

- **`tables_verified.md`** — hand-transcribed, checked against the printed book
  by Matheus. Nothing regenerates this. `build_tables.py` derives the JSON and
  the review HTML from it. Edit the markdown, then re-run.
- **`predator_types.md`**, **`character_creation.md`**,
  **`thin_blood_merits_flaws.md`** — likewise hand-verified source. `parse_chargen.py` derives the JSON. **These pages are prose, not
  tables**, which is why they are transcribed rather than extracted: a
  paragraph and a bullet list per predator type gives a style-driven extractor
  nothing to key on. The roadmap asked for a table transcription and there was
  no table to transcribe — the `kind` field on the retrieval result said
  `prose` and was read past.
- **`*report*.md`** — committed deliberately, so a diff shows when a code change
  moved the counts. `phase-3-generators/out/` works the same way.

## Next steps

1. **Recover the paraphrase loss from the corpus expansion.** Three
   hypotheses have now been tested and all three are dead, which is worth more
   than the fix would have been:
   **capacity** (bge-base leaves `recall@20` identical on every set and group —
   it reorders without retrieving), **ranking** (HELD OUT 4 and HELD OUT 5 are
   flat across all four pass configurations), and now **representation**.
   `granularity_probe.py` asks the oracle question — would the answer's own
   paragraph have outscored the document that actually won? — and the answer is
   **no, 14 of 14**: paragraph granularity gains +0.018 mean cosine while the
   gap to the winner is +0.056. The window hypothesis fails backwards, too:
   documents *over* the 1,800-char window limit are 60% of the answers found
   and 29% of those missed, and missed answer documents are *shorter* on
   average (1,489 chars against 1,736). What is left is the gap between how a
   rule is written and how it is asked about — a query-side problem, not a
   corpus-side one.
   **That was then tested and it works.** `rewrite_probe.py`: adding one
   rules-vocabulary rephrasing and fusing the two result lists takes
   `recall@20` from **25% to 83% on both unspent sets**. It is the only thing
   that has ever moved that metric — the number bge-base was rejected for
   failing to move. Two honest costs: HELD OUT 4's hit@1 went 8% → 0%, because
   fusing two queries can demote a result the original found first, and the
   rewrites were written by the party that also wrote the questions, so read
   the figure as an optimistic bound. **The improvement lives at the caller,
   not in the index** — `search_rules(query, rephrasings=[...])` — so
   `evaluate.py`'s numbers are unchanged by design: they measure the bare
   question, which is still 8% and 0%. The original reasoning, still
   sound: going from 5 to
   19 books cost held-out paraphrase hit@3 (33% → 11%) and tuning paraphrase
   hit@3 (80% → 40%): more documents, more competition. Definitions were
   recovered by `CORE_BOOK_BONUS`; paraphrase was not. Recall, not ranking, is
   the binding constraint, which is what ruled out a cross-encoder rerank and
   pointed at the encoder in the first place. Held-out paraphrase recall is 33%
   at *both* @20 and @50, so six of nine answers are never retrieved at all and
   reranking the top 20 cannot reach them.
2. **Ranking across 21 books has new confusions.** 'Who is the prince of
   chicago' returns Milwaukee's prince from Let the Streets Run Red at *high*
   confidence, though Chicago by Night names Prince Jackson. More books make
   near misses closer, so the confidence signal got less useful as coverage
   grew.
3. **Harder held-out keyword questions.** The nine in `evaluate.py` are
   near-exact heading matches, so they score 100% and cannot fail.
4. ~~**Use the resolved cross-references at query time.**~~ Done 2026-08-12.
   `v5index.attach_xrefs` hangs them on the documents as `see_also` and both
   `ask.py` and `search_rules` print them. **71 documents, 89 links**, grouped
   by the page the book cites rather than by chunk — a printed `(see p. 219)`
   points at a page, and the resolver faithfully returns all four prose chunks
   on it, which would otherwise read as four separate references. Metadata
   only: no new documents, `text` untouched, so the fingerprint holds and the
   vectors stay valid. `evaluate.py --ablate` is bit-identical across all six
   sets, which is the check that it changed nothing it should not have.
5. **Boston by Night extracts at 60% and is held out of the corpus.** The
   other two formerly-"damaged" books went in on 2026-08-12; all three PDFs had
   been *truncated* by the `.7z` extraction rather than corrupted, and all three
   now open clean. Boston is the one that does not survive chunking: 76,250 of
   126,907 characters, against 93-95% for every other book, with 28 of its 90
   pages yielding nothing. Reading order was the predicted cause and is not the
   actual one — the book has **no PDF outline at all** (0 entries) and sets body
   text in three faces, `EBGaramond-Regular` in white, `EBGaramond-Medium` in
   near-black, and whole pages of `EBGaramond-MediumItalic`. `profile_book`
   picks one and the other two fall off. Fixing it is a profiler change, so
   expect it to move all six extraction numbers, and batch it with any other
   corpus work because it costs a re-encode.
6. **Place a Kindred by predator type**, not by Resonance alone — a Grim Reaper
   seeks hospices and shelters (Player's Guide p.107). The second of the two
   overrides made by hand when building The Kettle.

Done, kept because the reasoning is reusable:

- ~~Recover the 51 quarantined stat blocks.~~ 691 blocks, 12 flagged. The
  remaining 10 in Gehenna War are honest: its rituals print the power name
  inside the body paragraph, so there is nothing to read it from.
- ~~No hand-verified list of V5's 27 Skills.~~ Transcribed and parsed
  2026-08-01; `coterie.py` and `neighbourhood.py` print full sheets. Inventing
  the list would have been exactly the plausible-looking output this project
  avoids, which is why it waited for a transcription rather than a heuristic.
- ~~The chunker's italic flush.~~ Fixed 2026-08-01, and it was 1,756 splits
  across 19 books rather than the one field the cross-check could see.

`docs/roadmap.md` orders all of these by dependency and says who does which.

## Phase 3 — how the generators are kept honest

The generators are the point of the project, and they were blocked on **data,
not code**: mechanically-valid output needs something to be *checked* against
rather than prose to imitate. All three pieces are now in — clan Disciplines
(`parse_clans.py`), predator types and creation limits (`parse_chargen.py`),
and the Toolkit's victims and sites (`parse_toolkit.py`).

**The standing rule is that anything mechanical must be traceable to a printed
rule, and anything invented must be visibly invented.** Generated output has no
citation by nature: a stat block this repo prints looks exactly as
authoritative as one printed in *Chicago by Night*. So:

- `v5data.py` is the only door to the data, and it **raises rather than
  defaults**. A generator quietly running on half the clans still produces
  confident-looking characters.
- Mechanics are read from `tables_verified.json` and the record files, never
  written into the generator. The Resonance-to-Discipline map, the temperament
  roll, the feeding table and the creation spread are all lookups.
- A rule that is *prose* and has no table carries the phrase it paraphrases,
  and `v5data.check_sources()` fails if that phrase leaves the page it cites. A
  hardcoded rule with a citation beside it is still an assertion.
- The coterie's connection web is invented, and the output says so on the line
  above it.

### A grounded link is only as good as the thing it is grounded in

`neighbourhood.py` used to place mortals by matching Resonance and report the
result as `16/16 grounded`. Both halves were true and the conclusion was
false. There are four humours and a hundred victims, so a Resonance match is
nearly free — and that district had eleven of its sixteen people standing in
one tattoo parlour, because it was the only site drawn that carried Choleric.
A metric can be honest per-item and still add up to a claim nobody should
believe.

Placement now prefers the site whose **printed supporting cast names the
victim's trade** — a bartender in a bar whose cast says `bartender` — and falls
back to Resonance. That link is printed on both sides too, but it names an
occupation rather than a temperament, so it means something. Match on the head
noun: `Car Thief` against Gas Station hit on *car*, which says nothing about
who is standing there.

**It did not fix the clumping, and the report says so rather than burying it.**
Mean occupancy of the fullest site went 4.90 → 4.87 over 400 districts, because
only ~9% of placements find a cast match among the six sites a district draws.
The clumping has a different cause — when one drawn site carries a Resonance,
every mortal with it must go there and the least-crowded tiebreak has nothing
to choose between. What did change is that the output now separates the four
bases and prints how full the busiest place is, so the weak signal no longer
borrows the strong one's credit. Whether to cap occupancy is a judgement about
what the generator should value, and trading a printed link for an arbitrary
one is not a call to make silently.

### The validator reports; it never enforces

Out-of-clan Disciplines are legal and common, so "not in-clan" can only ever be
a note. An `error` claims a printed rule is contradicted — and an error against
a published character means **the validator is wrong until shown otherwise.**
That is what makes the 563 extracted NPCs a test set rather than a rubber
stamp, and it has already bitten twice:

- A thin-blood at Blood Potency 1 looked like a contradiction of core p.215.
  Three published characters print it — ELENA MATHERS (Chicago by Night p.306),
  MAGGIE RICHARDS (Let the Streets Run Red p.245), MARLENE DRAKE (Cults p.266),
  all three verified against the text layer of their own pages. Demoted to a
  note.
- The 2+1 starting-Discipline rule does not apply to thin-bloods, whom the
  summary sheet exempts. `coterie.py --check 300` reported 61 errors and both
  the validator *and* the generator were wrong.

**130 NPCs name both a clan and Disciplines** — not 125, which was this file's
figure until `parse_ratings` was found splitting `Celerity 2 (Cat's Grace,
Fleetness), Presence 1 (Awe)` on the commas inside the parentheses and losing
17 records' Disciplines entirely. The disagreement with this file was the only
signal; every one of those records still looked fine.

**And the 69% is two different numbers.** Counting a Caitiff's Disciplines as
"out of clan" is a category error rather than a statistic: a Caitiff has no
clan Disciplines to be out of. Excluding Caitiff and thin-bloods, **76%** of
published Discipline mentions are in-clan; including them, 70%. Both are in
`phase-3-generators/out/validation_report.md`, because the difference between
them is the interesting part. Either way a validator must report rather than
enforce.

An NPC whose clan is unknown cannot be checked at all, so a coverage gap is
also a verification gap — the checkable population was 104 before the seven
missing clans were extracted.

## Keeping the documentation true — do this every time

**Documentation goes stale silently, and a stale number is believed.** This has
cost real time repeatedly: a committed `xrefs_report.md` still described a
five-book corpus and sent a whole investigation down the wrong path; `CLAUDE.md`
and `HANDOFF.md` disagreed about the NPC count (434 vs 143) and nothing noticed;
the root `README.md` claimed 345 stat blocks and 3,751 documents long after they
were 691 and 9,460 (as of 2026-08-01 the document count is 8,920 — that pair of
numbers has now moved twice, which is the point).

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
| `docs/restructure.md` | **the chronicle's folder restructuring, batch by batch (2026-08-18).** A working file with an end — delete it when the last batch lands |
| `docs/tool/` | **the frozen pipeline's documentation**, moved out of `docs/` on 2026-08-18 so the chronicle documents are not read past on the way to it |
| `docs/tool/architecture.md` | how the machinery works, and the schemas |
| `docs/tool/evaluation-sets.md` | the five question sets, and how inclusion/exclusion decided every number |
| `docs/tool/writing-a-question-set.md` | the brief for writing a new held-out set — hand it to a fresh instance |
| `docs/chronicle-model.md` | entities are permanent and sessions refer to them; frontmatter is the data layer; the pt-br rule. **Specified 2026-08-12, not yet migrated** |
| `docs/working-together.md` | division of labour, and mistakes worth not repeating |
| phase READMEs | why each phase is shaped as it is, including failed approaches |
| `chronicle/CLAUDE.md` | **working on the chronicle rather than the tool: read that first.** Reading order, the five rules of that folder, recipes for adding a person or a session, and the four failures already recorded there. Scoped, auto-loaded, and deliberately shares no facts with this file |
| `chronicle/` | the chronicle: the district, its people, its places and the two webs between them. **Renamed from `session-0/` on 2026-08-13** — entities are permanent, sessions refer to them, and the old name encoded the opposite. **Start at `chronicle/dossier.md`** if you are looking for something mid-session: four sections — what is live now, what is playable now, what is armed and waiting, and the table tables. It is derived and says so, and `MESA.md` was merged into it on 2026-08-18 because two derived files carrying the same tables is how two versions of a district start to exist. One file per entity under `people/`, `places/`, `districts/`, each with typed frontmatter carrying `id`, `kind`, `source` and `status` — schema in `docs/chronicle-model.md`. **`chronicle/quests/` (added 2026-08-21) holds the main quest plus one file per playable night.** `quest.main-the-athanor.md` is the arc — the vitae operation, the cellar, and the resolution of Duchesne's revenge — and its central finding is that **the cell's location was derivable from printed text and nobody had derived it**: `Elevate` requires `sanguine mortal blood` (*Blood Sigils* p.74), the Squat is a printed Sanguine site (Toolkit p.34), and Athanor Corporis production continues only while the source Resonance is unchanged and Hunger stays below 5 (p.73). So the athanor must eat Sanguine forever and is buried under the one address where Sanguine walks in by itself — **and the non-violent way to break the operation is to change his diet.** That file also corrected a mechanical error in `relations/the-operation.md` (the per-dose Aggravated damage is the Calcinatio rule, not Athanor Corporis; what is destroying Cal is Anton feeding on him nightly). The one-night quests are self-sufficient by design — floor plan, cast with printed line and want, clue table, printed stat block for the fight, numbered steps with table timings, and what to write down after — so it is the only file open at the table. **The four building quests were rewritten from scratch the same day on a second brief — investigation and combat — and are in English at Matheus's instruction.** That was the first crack in the old pt-br rule; on 2026-08-24 it became the rule for the whole repo — see §Language. **Do not translate them back.** The trigger was a real defect worth remembering: the parlour quest had the coterie work an unpaid night and end in debt, because *"o Nikodem fica devendo"* — Nikodem ends up owing **them** — had been read backwards. A generated translation can invert a fact while leaving every surrounding sentence plausible, and nothing in this repo checks prose the way it checks numbers. Fights use printed blocks with book and page (BRAWLER and GANG MEMBERS, *Let the Streets Run Red* pp.76 and 99; MOHAWK PUNKS, *Chicago by Night* p.347; Guard Dog and Clergy, core pp.373 and 371) and True Faith is quoted from core p.222. All five were rewritten on that brief, the nightclub last; it invents the cold case Bastiano Ybarra will not close, out of facts already on the page. **`chronicle/quests/handouts/` holds a one-page table sheet per quest**, each ending in a player-facing prop to hand across. `hooks/as-quatro-quests.md` was **deleted on 2026-08-24** as superfluous Portuguese: it had been superseded by `quests/` on 2026-08-21, said so in its own banner, and every night in it lives there expanded. `sessions/001-folha-de-controle.md` went the same day for the same reason — never filled in. **`002-control-sheet.md` followed on 2026-08-25, and there is deliberately no control sheet at all now:** *"I purposefully deleted the control sheet because I saw no usefulness in it."* Mutable state goes `session record -> entity file -> dossier` §1 and passes through no tracker; the thirteen references to the deleted file were cleared from nine files the same day. `hooks/` now means the two long ladders (`the-hunter.md`, `the-blood-trade.md`); the per-building handout was merged into `places/` on 2026-11-17. Printed and invented are separated throughout and `chronicle/provenance.md` is the single copy of which is which. **Never assume a `pt-br` file is a translation of its English neighbour.** Under the *old* language rule (2026-08-12 to 2026-08-24) new material was written in pt-br *first*, so the pt-br copy is where unique content accumulated — which is why most of `chronicle/` is Portuguese and why none of it may be assumed redundant. Commit `b4822eb` treated the pt-br dossier as a translation while splitting it into folders and deleted a whole chapter of floor plans that existed nowhere else; it went unnoticed for months and was found only because Matheus remembered a room. Recovered as `chronicle/places/floor-plans.md`. **Before inventing a fact for this chronicle, grep the history, not just the tree.** **A person can cross the printed/invented line**: Cal Bremer was a printed Toolkit victim and is now an invented thin-blood wearing a printed name (2026-08-13). When that happens, record it at the person, list which printed fields still check out, and fix the *tables* they appear in, not only the paragraph. **`chronicle/relations/` is the source for `people/` and `places/`** — descriptions there may say how somebody comes across, never what they do to whom, so the chain has one copy. `chronicle/narration/` is pt-br and nothing else — the English mirror was deleted on 2026-08-18 after every pair was diffed, and the rule it leaves behind is that **a pt-br/en pair is not a translation in either direction until the headings say so**. **It is read-aloud text for a table played in Portuguese and has not been converted; whether it should be is Matheus's call.** |

## Language — write in English

**Standing rule from 2026-08-24, and it reverses the previous one.** Matheus's
instruction, verbatim:

> *"i dont know why you are taking the liberty to write in ptbr, you reason
> better in english, do it in english unless i say otherwise."*

**Everything Claude writes is English** — code, docs, commit messages, and
**chronicle content too**: session records, entity files, hooks, control sheets.
The one thing that switches this off is Matheus asking for a specific piece in
Portuguese, and then only that piece.

The reason is output quality rather than policy. Generated Portuguese is worse
here and has already inverted a fact: a quest was rewritten from scratch because
*"o Nikodem fica devendo"* — Nikodem ends up owing **them** — had been read
backwards into the table owing Nikodem, turning a paid job into an unpaid shift
with a bill. **Nothing in this repo checks prose the way it checks numbers**, so
the cheapest defence is to write in the language the writing is better in.
`chronicle/quests/` was carved out on 2026-08-21 for exactly this reason; on
2026-08-24 the carve-out became the rule.

**The old rule, for reading old files:** from 2026-08-12 to 2026-08-24, anything
invented for the chronicle was written in pt-br, because the table is played in
Portuguese. That is why most of `chronicle/` is Portuguese, and it is not a
backlog — see the retro-translation note below. `chronicle/narration/en/` was a
twelve-file English mirror of the pt-br narration and it produced the failure the
rule was meant to prevent — the loan shark's page said 2011 in English and 2001 in
Portuguese. **It was deleted on 2026-08-18** after every pair was diffed by heading
and by printed citation, and `narration/` is pt-br and stays pt-br.

**The voice at the table is Matheus's and is Portuguese.** This rule is about the
documents he works from, not about what he says out loud.

Two things stay English regardless, and the reason is the printed/invented line
this project already draws:

- **Printed quotations and citations**, verbatim. A translated quotation is no
  longer evidence you can check against p.13 — it is a paraphrase by us, and
  `provenance.md`'s whole distinction collapses. A translation may sit *beside*
  it, marked as ours.
- **Mechanical vocabulary**, because it is a set of keys into an English
  corpus. `resonance: Fleumático` cannot match `toolkit_victims.json` and
  `search_rules` cannot find the rule. `Phlegmatic`, `Dominate`, `Blood
  Potency`, `Rouse Check` are identifiers. They stay English **in the data**
  and are translated **at display**.

**Existing content is not retro-translated, in either direction.** The rule
applies to what is written from now on. Retranslating verified content to satisfy
a rule is how verified content stops being verified — that was true when the rule
pointed at pt-br and it is equally true now that it points at English. **Do not
start an English-ification pass over `chronicle/`.** When you add to a file that
is already Portuguese, the choice is convert the whole file or leave it in
Portuguese; never leave it half and half. Ask which.

Full reasoning and the layer table: [`docs/chronicle-model.md`](docs/chronicle-model.md) §5.

## Style

**Write in plain, simple English. Matheus's instruction, 2026-08-25:**

> *"I'm noticing your prose going kind of quirky. Can you match my tone? Use more
> plain, universally readable english. EN is not my mother language."*

**English is his second language.** Write short sentences. Use common words. Say
the thing directly instead of building up to it. This applies to chat replies and
to everything written into the repo, chronicle files included.

**What to stop doing**, because these were the habits he was reacting to: long
sentences with several clauses stacked together; em-dash asides in the middle of a
point; italicised one-line conclusions used for effect; heavy bold on phrases that
are not key terms; inverted or literary word order. **Structure is fine and helps** —
headings, tables and short lists make a document easier to scan. The problem is
sentence-level style, not organisation.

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
