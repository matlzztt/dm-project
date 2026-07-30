# CLAUDE.md

Working notes for Claude on this repo. Read this before changing extraction code.

## What this is

A knowledge system over the *Vampire: The Masquerade* 5th Edition rulebooks, so
a Storyteller can generate mechanically-valid content and look rules up mid-session.
Matheus runs the games; he knows the lore deeply and the mechanics less so, which
is what the tool is for.

- **Phase 1 — extraction** (`phase-1-extraction/`): built and verified.
- **Phase 2 — query interface** (`phase-2-queries/`): working lexical baseline.
- **Phase 3 — generators**, **Phase 4 — dashboard**: not started.

Design rationale and the full structural analysis of the PDFs live in
[`docs/phase-1-pdf-structure-analysis.md`](docs/phase-1-pdf-structure-analysis.md).
Each phase README explains *why* the code is shaped as it is; they are written as
reasoning, not changelog, and are worth reading before editing.

## Setup

```bash
pip install pymupdf wordfreq
```

The V5 PDFs are **not** in the repo (copyrighted, 1.5 GB). Extract
`V5E - All Official Assets.7z` to `pdfs/V5E - All Official Assets/`, or point
`V5_PDF_DIR` at wherever they live. Every script honours it.

## Run the pipeline

```bash
cd phase-1-extraction
python3 parse_disciplines.py    # CORE Disciplines -> typed records   (~2s)
python3 apply_errata.py         # patch records with official errata
python3 extract_statblocks.py   # stat blocks, any book               (~25s)
python3 chunk_book.py           # whole-book prose chunks             (~12s)
python3 build_tables.py         # verified tables -> JSON + review HTML
python3 resolve_xrefs.py        # '(see p. N)' -> links between records

cd ../phase-2-queries
python3 v5index.py              # build the search index               (~3s)
python3 ask.py "how does hunger frenzy work"
python3 evaluate.py             # measured retrieval quality
```

## Regression baseline — check these after any change to `v5extract.py`

| Command | Expected |
|---|---|
| `parse_disciplines.py` | `powers=121 disciplines=11 chunks=29 warnings=0` |
| `apply_errata.py` | `in_scope=4 -> {'already-fixed': 3, 'applied': 1}` |
| `extract_statblocks.py` | 345 blocks total, **0 flagged** |
| `chunk_book.py` | 3,250 chunks across 5 books |
| `resolve_xrefs.py` | `references=89 resolved=89` |
| `evaluate.py` | keyword 80% hit@1 / 100% hit@3 |

`v5extract.py` is shared by everything. A change to `role()` or the profiler
will move all six numbers. If any of them shifts, find out why before moving on —
several of today's bugs were caught exactly this way and would otherwise have
been silent.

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

**Suspect the harness before the data.** Three "extraction failures" turned out
to be bugs in the check: reading order differs from raw page order (columns), a
soft hyphen tokenises `reach­ing` as two words, and a fresh directory was
missing hand-verified input. Fix the harness, then re-measure.

**The errata is a free correctness test.** `apply_errata.py` reports
`applied` vs `already-fixed`. It independently names powers, pages and
Discipline levels; if extraction drifts, entries stop matching. Note that this
PDF printing already incorporates most of the errata — do not assume otherwise.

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
  by more than two blocks caught it at once.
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
- **`*report*.md`** — committed deliberately, so a diff shows when a code change
  moved the counts.

## Next steps

1. **Add a semantic retrieval pass.** The single highest-value item. Paraphrase
   queries sit at 20% hit@1 because lexical search cannot bridge "calm down a
   frenzying vampire" to *Quell the Beast*. `Index.search` already combines
   weighted passes, so an embedding score joins as one more term. This was
   blocked in the previous environment by no model-download access.
2. **A definitions index.** `Rouse Check` appears in nearly every power, so term
   frequency cannot separate the page that *defines* it from the hundreds that
   *use* it. Headings-as-glossary, scored apart from usages.
3. **Use the resolved cross-references at query time** — records carry `xrefs`;
   a result could pull in the rule it depends on.
4. **Extend to the remaining books** — city books and story modules are
   unextracted. Art-heavy layouts (Fall of London, 20 images/page) are the most
   likely place for column detection to break.

## Style

Matheus prefers concise, direct answers with minimal preamble. Report what
changed and what it cost; skip the recap.
