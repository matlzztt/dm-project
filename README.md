# V5 Toolkit

A knowledge system over the *Vampire: The Masquerade* 5th Edition rulebooks, so
a Storyteller can look rules up mid-session and generate mechanically-valid
content. Matheus runs the games; he knows the lore deeply and the mechanics
less so, which is what the tool is for.

**Status (2026-08-01):** Phases 1 and 2 built and measured. Phase 3 has four
generators — feeding scenes, a legality validator, a street coterie and a
district of places and mostly-mortal NPCs — and none of them changed the
corpus.

---

## Where to look

| If you want | Read |
|---|---|
| To work on this repo | [`CLAUDE.md`](CLAUDE.md) — the standing guide. Start here. |
| To understand how it works | [`docs/tool/architecture.md`](docs/tool/architecture.md) |
| What is next, and who does it | [`docs/roadmap.md`](docs/roadmap.md) |
| **The chronicle being played** — the district, its nineteen people, the chain and the operation | [`chronicle/README.md`](chronicle/README.md), and [`chronicle/dossier.md`](chronicle/dossier.md) at the table |
| How we divide the work, and past mistakes | [`docs/working-together.md`](docs/working-together.md) |
| Why the extraction is shaped as it is | [`phase-1-extraction/README.md`](phase-1-extraction/README.md) |
| How the generators are kept honest | [`phase-3-generators/README.md`](phase-3-generators/README.md) |
| Why retrieval is shaped as it is | [`phase-2-queries/README.md`](phase-2-queries/README.md) |
| How chronicle content is structured | [`docs/chronicle-model.md`](docs/chronicle-model.md) — specified, not migrated |
| **Which language to write in** | **English, since 2026-08-24** — see below |
| The PDF forensics behind Phase 1 | [`docs/tool/phase-1-pdf-structure-analysis.md`](docs/tool/phase-1-pdf-structure-analysis.md) |

The phase READMEs are written as *reasoning*, not changelog. They keep the
failed approaches because those are the load-bearing part.

## Language

**Write in English.** Matheus's instruction of 2026-08-24, and it applies to
everything Claude produces here — code, docs, commit messages, and **chronicle
content too**: session records, entity files, hooks, control sheets. The
exception is Matheus asking for a specific piece in Portuguese.

It replaces the rule of 2026-08-12, under which invented chronicle content was
written in pt-br because the table is played in Portuguese. The reason for the
reversal is output quality: generated Portuguese is worse here and has already
inverted a fact in a document, and nothing in this repo checks prose the way it
checks numbers.

**Existing Portuguese is not translated back.** Most of `chronicle/` is pt-br,
`narration/` is pt-br and stays that way, and the voice at the table is Matheus's
and is Portuguese. Full rule and reasoning in
[`CLAUDE.md`](CLAUDE.md#language--write-in-english) and
[`chronicle/CLAUDE.md`](chronicle/CLAUDE.md) §3.

---

## What is in the corpus

| Asset | Count | How it is verified |
|---|---|---|
| Books extracted | 21 | Boston by Night is readable but held out — chunking recovers only 60% of it |
| Prose chunks | 9,107 | words traced to their chunk's own page span; 0 unmappable characters corpus-wide |
| Stat blocks | 828 (814 clean, 14 quarantined) | 685/685 names found in the text layer of their pages — that check was run on the 691-block corpus and has **not** been re-run over the 137 blocks added 2026-08-12 |
| Discipline powers | 121 | 0 warnings; every heading reconciled |
| Clans | 16 | 171/171 fragments trace to their page; names agree with each book's TOC |
| Predator types | 16 | Discipline pairs agree with an independent printing |
| Skills | 27 | names and categories agree with the p.62 summary sheet |
| Thin-blood Merits/Flaws | 16 | every printed exclusion resolves to a real trait |
| Toolkit victims / sites | 100 / 100 | 733 fragments checked against the raw text layer |
| Verified tables | 24 | hand-transcribed and checked against the printed book |
| Cross-references | 92/92 resolved | bounded fallback, so a miss is reported as a miss |
| **Indexed documents** | **10,110** | — |
| Embedding vectors | 13,165 | fingerprinted against the corpus they were built from |

No OCR anywhere — every V5 PDF has a real text layer. The official errata is
applied as a patch layer, so the base is correct by construction rather than
shipping known-wrong rules.

## What it can and cannot do

Measured on held-out questions, so these are not the flattering numbers:

| | hit@1 | hit@3 |
|---|---|---|
| Look up a V5 term by name | 100% | 100% |
| Define a term only a supplement covers | 100% | 100% |
| Define a core-rulebook term | 70% | 100% |
| **A question in your own words** | **0%** | **11%** |

Paraphrase is the one real weakness and it is severe. Ask with V5 nouns
(`predator type`, `Blood Potency`, `Rouse Check`), not in your own phrasing.
Every result carries its book and printed page — check them.

One book is not covered: Boston by Night.
Their PDFs were truncated on disk and are now whole (2026-08-12), so this is a
pending extraction run rather than a permanent gap.

## Phases

1. **Extraction** (`phase-1-extraction/`) — PDFs to typed records and prose
   chunks. Built and verified.
2. **Query interface** (`phase-2-queries/`) — hybrid retrieval plus an MCP
   endpoint. Built and measured.
3. **Generators** (`phase-3-generators/`) — the point of the project. Feeding
   scenes from the Storyteller's Toolkit, a character-legality validator that
   reports rather than enforces, a street coterie generator that validates
   every character it builds, and a district generator: places, a mostly-mortal
   cast, and the web between them. Characters come with full Skill spreads.
**There is no phase 4.** A board over typed entities was specified on
2026-08-12 and cancelled on 2026-08-13, before any code existed — setting up
the table beats building a second interface to it, and Obsidian already opens
these files. The idea worth keeping, entities as markdown with typed
frontmatter, lives in [`docs/chronicle-model.md`](docs/chronicle-model.md).

## Quick start

The V5 PDFs are **not** in the repo (copyrighted, 1.5 GB). Extract
`V5E - All Official Assets.7z` to `pdfs/V5E - All Official Assets/`, or point
`V5_PDF_DIR` at them.

```bash
pip install pymupdf wordfreq
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers

cd phase-2-queries
python3 ask.py "how does hunger frenzy work"

cd ../phase-3-generators
python3 feeding_scene.py
python3 coterie.py
python3 neighbourhood.py
```

Full pipeline and regression baselines are in [`CLAUDE.md`](CLAUDE.md).
