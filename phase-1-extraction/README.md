# Phase 1 — Extraction pipeline

Implementation of the design in
[`docs/tool/phase-1-pdf-structure-analysis.md`](../docs/tool/phase-1-pdf-structure-analysis.md).

Scope has grown well past the original prototype. It began as the CORE
rulebook's Disciplines chapter end to end, with the official errata applied as a
patch layer; it now covers **21 books** — typed records for Disciplines, clans,
stat blocks, tables and predator types, plus whole-book prose chunking and
resolved cross-references.

This file is written as *reasoning*, not changelog. It keeps the approaches that
failed, because those are the load-bearing part: nearly every rule here exists
because a plausible-looking alternative was tried and produced confidently wrong
data.

## Status

**CORE Disciplines (verified, complete).** 121 stat records, 11 Disciplines,
29 prose chunks, **0 warnings**, ~2 s. All 4 in-scope errata entries resolved.

**Generic multi-book extraction (working, verified).** 691 stat blocks across
11 books, **679 clean, 12 flagged**. Independently verified: **684 of 685 names
are found in the text layer of the pages they could have come from** (the one
miss is a harness artifact — a heading printed on three lines *and* doubled for
the knockout effect), and on the original four books **99.2% of field content
is traceable word-for-word** to the page it came from (7 fragments of 879
differ, all residual hyphenation). Nothing questionable is shipped silently —
see [Quality gating](#quality-gating).

The quality gate itself was audited in July 2026 and was wrong in both
directions: it quarantined 17 good records on a check that had never once been
right, while 86 blocks with a field full of foreign prose passed it. Both are
written up under [Stat blocks from the new books](#stat-blocks-from-the-new-books),
because the reasoning is more reusable than the fix.

**Whole-book prose chunking (complete, verified).** **9,107 retrieval chunks
across 21 books** — the 5 mechanics books plus the setting, city and cult
supplements — with breadcrumbs, page spans and prose/flavour/sidebar tagging.
99.89% of sampled words trace to their chunk's own page span on the original
five; the 14 added books sampled at **100%** (0 untraceable words of 17,812 on
Anarch and Camarilla). See [Coverage](#coverage).

**Clans (complete, verified).** **All 16 playable clans** — CORE's seven plus
Caitiff and the Thin-Blooded, and the seven the Player's Guide adds — with
in-clan Disciplines, the clan's note on each, and the Bane. **171/171 extracted
fragments trace to the page they are attributed to** (CORE 87, Player's Guide
84), and **16/16 names agree with each book's own table of contents**. See
[Clans](#clans).

**Predator types and character creation (complete, hand-transcribed).** All 16
predator types and the character-creation limits, as typed records. These pages
are **prose, not tables** — a paragraph and a bullet list per type — so they
were transcribed from the printed books by hand rather than extracted;
`out/predator_types.md` and `out/character_creation.md` are source, and
`parse_chargen.py` derives the JSON. Every one of the 16 Discipline pairs
agrees with the Player's Guide summary sheet at p.62, an independent printing,
and that check was shown to fire on four deliberate mutations.

**CORE tables (complete, human-verified).** 28 detected regions resolved into
**24 tables (180 rows)** and 4 false positives. All 24 checked against the
printed book. 371 of 372 text fragments trace to the source text; the single
deviation is the intentional errata fix on p241.

## Install

```bash
pip install pymupdf wordfreq
```

## Run

```bash
python3 parse_disciplines.py   # -> out/powers.json, disciplines.json, prose_chunks.jsonl, report.md
python3 parse_clans.py         # -> out/clans.json, clans_report.md
python3 apply_errata.py        # -> out/powers.errata.json, errata_report.md, errata_log.json
python3 extract_statblocks.py  # -> out/<book>.statblocks.json, statblocks_report.md
python3 chunk_book.py          # -> out/<book>.chunks.jsonl, chunks_report.md
python3 build_tables.py        # -> out/tables_verified.json, tables_review.html
python3 parse_chargen.py       # -> out/predator_types.json, character_creation.json
python3 resolve_xrefs.py       # -> out/xrefs.json, <book>.linked.json, xrefs_report.md
```

`queue_tables.py` is not part of the routine run — it regenerates the human
review queue that produced `tables_verified.md`, and that work is done.

Scripts expect the PDFs at `../pdfs/V5E - All Official Assets/`.
Override with `V5_PDF_DIR=/some/path`. The full pipeline runs in about
2½ minutes, dominated by `extract_statblocks.py` (~90 s) and `chunk_book.py`
(~27 s).

## Files

| File | Purpose |
|---|---|
| `v5extract.py` | Reusable core: style profiling, reading order, normalisation |
| `parse_disciplines.py` | Disciplines chapter -> typed records + prose chunks |
| `parse_clans.py` | Clans chapter -> typed records (Disciplines, Bane) |
| `apply_errata.py` | Parses the 1-page errata and patches records |
| `extract_statblocks.py` | Book-agnostic stat block extraction by label clustering |
| `queue_tables.py` | Table candidates -> crops + drafts for human review |
| `build_tables.py` | Verified table markdown -> JSON + self-contained review HTML |
| `chunk_book.py` | Whole-book prose -> heading-bounded retrieval chunks |
| `parse_chargen.py` | Hand-transcribed predator types + creation limits -> JSON |
| `parse_toolkit.py` | Storyteller's Toolkit victims + sites -> typed records |
| `resolve_xrefs.py` | `(see p. N)` references -> links between records |
| `out/report.md` | Per-run statistics, field coverage, heading reconciliation |
| `out/errata_report.md` | Per-entry errata outcome |
| `out/statblocks_report.md` | Per-book yield, clean vs flagged, field frequencies |
| `out/predator_types.md` | **Source.** Hand-transcribed predator types |
| `out/character_creation.md` | **Source.** Hand-transcribed creation limits |
| `out/chargen_report.md` | Predator types parsed, and the checks that ran |
| `out/toolkit_report.md` | Victims and sites parsed, and what each check witnessed |

## Output shape

`powers.json` — one record per power, ritual or alchemical formula:

```json
{
  "id": "core.potence.power.2.prowess",
  "book": "Vampire: The Masquerade 5th Edition (Core)",
  "chapter": "Disciplines",
  "discipline": "Potence",
  "kind": "power",
  "level": 2,
  "name": "Prowess",
  "amalgam": null,
  "dice_pools": null,
  "cost": "One Rouse Check",
  "system": "When activated, add the Potence rating of the user to their unarmed damage value as well as to feats of Strength, and add half their Potence rating (round up) to their Melee damage.",
  "duration": "One scene",
  "ingredients": null,
  "process": null,
  "extra": {},
  "description": "...",
  "printed_page": 264,
  "pdf_page": 266,
  "errata": [{ "field": "system", "was": "...", "now": "...", "source": "V5 Rules Errata 1.0" }]
}
```

`kind` is `power`, `ritual` (Blood Sorcery) or `formula` (Thin-Blood Alchemy).
`extra` holds any label the book used that isn't in the known schema, so
nothing is discarded silently. `errata` is present only on patched records and
records the prior value.

## How it works

1. **`profile_book`** derives a style profile instead of hardcoding fonts,
   because font names differ per book (CORE is Cormorant-Light 10pt; the
   Player's Guide is EBGaramond-Regular 11pt). It finds the body style as the
   dominant one, the crimson accent family, the page-edge chrome to discard,
   and the printed-page offset.
2. **`column_sorted_blocks`** clusters block left edges to recover the 2- and
   3-column grid explicitly rather than trusting a generic sort.
3. **`page_items`** flattens each page into role-tagged items
   (`h_chapter`, `h_section`, `h_runin`, `label`, `body`, `italic`).
4. **`parse_disciplines`** runs a state machine over that stream: chapter
   titles set the Discipline, `Level N` sections set the level, run-in
   headings open a power, and `Label:` lines fill typed fields.
5. **`apply_errata`** parses the errata page into instructions and applies
   them, distinguishing *applied* from *already-fixed*.

## Generic extraction across books

`extract_statblocks.py` finds stat blocks in any V5 book without per-book code,
by looking for *clusters of known field labels* and classifying each cluster by
which vocabulary it uses:

| Kind | Signature fields |
|---|---|
| `power` | Cost, System, Duration, Dice Pools, Amalgam, Ingredients, Process |
| `npc` | Clan, Sire, Embraced, Ambition, Convictions, Attributes, Skills, Disciplines |
| `outcome_table` | Possible Rewards, Possible Consequences, Additional Rolls |

Requiring **two or more** labels from a known vocabulary is what makes this
safe. V5 books are full of colon-led lines that are not fields — dialogue
(`Zhang:`, `Subject 23:`), running heads, TOC entries — and none of those
cluster with real field names.

Current yield:

| Book | Blocks | Clean | Flagged |
|---|---|---|---|
| Player's Guide | 138 | 138 | 0 |
| Cults of the Blood Gods | 108 | 108 | 0 |
| Blood Sigils | 97 | 97 | 0 |
| Companion | 2 | 2 | 0 |
| **Subtotal** | **345** | **345** | **0** |

These four were the original scope; the setting books add 346 more (below), for
**691 blocks, 679 clean**.

**The Companion result is correct, not a failure.** It is a prose sourcebook:
its clan write-ups use headings (`Who Are the Salubri?`, `Bane`, `Disciplines`)
rather than labelled fields, and its Discipline notes are prose
(`ANIMALISM: The Ravnos maintain...`). Books like this should be chunked as
prose; record extraction has nothing to find. Yield is a property of the book.

### Quality gating

Every record carries `needs_review` and `review_reasons`, so questionable
output is quarantined rather than shipped as fact. A record is flagged when:

- no name was found, or the name is over 60 characters, ends like a sentence,
  starts with a digit, or looks like stat data (`Health 5, Willpower 5`)
- more than 40% of its fields are empty
- its `Attributes:` line does not name all nine Attributes
- the same name is used by more than two blocks in the book, and no other
  naming candidate is left to fall back to

That last check is the one that earns its keep. A wrong name is usually
*plausible in isolation* — `Vampire: The Masquerade` looks like a title, and
every other gate passed it while it was silently naming 14 Blood Sigils blocks.
Uniqueness catches what plausibility cannot: a real name identifies one thing.

### How NPC naming was fixed

Names were the weak point (69 flagged). Six separate causes, each a different
V5 typesetting habit:

| Cause | Fix |
|---|---|
| Cults prints every NPC name **twice at identical coordinates** — black under white, faking a knockout — so the text layer reads `FRANKLIN BRYANT FRANKLIN BRYANT` | drop spans repeating identical text at identical coordinates |
| Names are bold at 1.4× body: too small for a chapter title, too large for a field label, so they fell through to body text | bold and >1.3× body ⇒ block heading |
| Cults sets stat *values* in accent crimson at body size, so wrapped value lines read as headings | a heading opens a paragraph; only its own wrap may continue it |
| The Player's Guide sets epigraphs in accent italic at body size | a run-in heading is never italic |
| Long character write-ups put `MORTAL DAYS:` / `KINDRED NIGHTS:` between the name and the stat block | step back past all-caps `SECTION:` markers when naming |
| Blood Sigils' running head `Vampire: The Masquerade` was never recognised as chrome | see the sampling bug below |

**Page furniture is not only at the top and bottom.** Blood Sigils prints a
decorative chapter banner (`THE SCENE`, `THE SECRETS`) at 44pt plus a matching
tab at 11pt in the *outer margin*, on every page of the chapter. Both were read
as headings, cutting stat blocks in half and then naming the remainder. Two
additions handle it: the edge test now covers left and right margins as well as
top and bottom, and a style is treated as furniture when it carries only a
handful of distinct strings across many pages — a heading appears once or
twice in a book, never on a quarter of its pages.

**The sampling bug is the one worth remembering.** `profile_book` sampled every
6th page starting from an even one. Blood Sigils prints its running head only on
odd pages, so the sampler never once saw it — and a style it never sees cannot
be classified as chrome. Any fixed stride can alias with recto/verso
alternation, which is a near-universal property of printed books. The profiler
now samples *consecutive pairs* of pages so both parities are always covered.

Names now resolve to things like `AMBER FREEMAN (THRIVEHIVE)`,
`DR. JAMES “MORTIUS” HOWITT` and `“PORCELAIN” PATRICIA MONTGOMERY`.

## Clans

`parse_clans.py` extracts the Clans chapters of **two** books: in-clan
Disciplines, the clan's own note on each, and the Bane. This was the one gap
that blocked anything downstream from generating a legal vampire, since
"in-clan Discipline" is the constraint that makes a stat block valid.

All **16** playable clans are now covered — CORE's nine, and the seven the
Player's Guide adds.

| Clan | Disciplines | Book |
|---|---|---|
| Brujah | Celerity, Potence, Presence | CORE |
| Gangrel | Animalism, Fortitude, Protean | CORE |
| Malkavian | Auspex, Dominate, Obfuscate | CORE |
| Nosferatu | Animalism, Obfuscate, Potence | CORE |
| Toreador | Auspex, Celerity, Presence | CORE |
| Tremere | Auspex, Blood Sorcery, Dominate | CORE |
| Ventrue | Dominate, Fortitude, Presence | CORE |
| Caitiff | *(none — by rule)* | CORE |
| Thin-Blood | *(none — by rule)* | CORE |
| Banu Haqim | Blood Sorcery, Celerity, Obfuscate | Player's Guide |
| Hecata | Auspex, Fortitude, Oblivion | Player's Guide |
| Lasombra | Dominate, Oblivion, Potence | Player's Guide |
| Ministry | Obfuscate, Presence, Protean | Player's Guide |
| Ravnos | Animalism, Obfuscate, Presence | Player's Guide |
| Salubri | Auspex, Dominate, Fortitude | Player's Guide |
| Tzimisce | Animalism, Dominate, Protean | Player's Guide |

CLAUDE.md expected these seven to be split across the Player's Guide and the
Companion. They are all in the Player's Guide; the Companion *reprints* three
of them, which is used below as an independent witness rather than as a second
source of record. Indexing both would have put two records under one clan name.

**The Disciplines are exact because the vocabulary is closed.** An entry counts
only when the word before the colon is a known Discipline name. That matters
because the chapter is full of colon-led text that is not a field — the Gangrel
Bane alone contributes `Gangrel:` and `animal features:`, both promoted to
`label` by the layout. Reading the vocabulary from the previous stage's output
rather than listing it here also means it cannot drift away from what was
actually extracted.

**The vocabulary had to grow, and it grew by derivation.** Hecata and Lasombra
both have Oblivion, which CORE never prints — it arrived with the supplements —
so the closed set of eleven would have silently dropped one Discipline from each
and left them with two. Hardcoding `{"oblivion"}` would work today and go stale
at the next book, so `harvest_disciplines()` reads the names from the chapter
that *defines* the powers (the Player's Guide's `Discipline Powers`), which
yields exactly CORE's eleven plus Oblivion. That chapter is structurally
independent of the one listing a clan's Disciplines, so the two agreeing is
still evidence.

### The clan's name is the field nothing was checking

The name is **derived, not hardcoded** — from the `<Clan> Archetypes` heading
beside each clan's mechanics. But *which side* it sits on differs by book:
CORE prints it before the mechanics, the Player's Guide after.

Reusing CORE's rule on the Player's Guide is the interesting failure, because
of how quiet it is. Every record shifts by one: Hecata's Auspex/Fortitude/
Oblivion gets labelled `Banu Haqim`, Tzimisce is dropped entirely, and the
first block is left nameless. Seven well-formed, entirely wrong records — and
**`traced` still reports 84/84 with every "exactly 3 Disciplines" check
satisfied**, because the traceability check verifies that Discipline and Bane
*text* came from the pages claimed and is structurally blind to the name.

So the position is configuration (`Source.archetypes`), not an assumption, and
`name_check()` now tests the name against the book's own table of contents —
the one independent typesetting of those names. On the broken configuration it
fires on all seven. This is the `section` breadcrumb lesson again: look at the
fields nothing checks, because that is where wrong answers accumulate.

The TOC is an imperfect witness and the check is built for that. CORE's own
contents page misspells Ventrue as **`Venture`**, and writes `The Caitiff` and
`The Thin-Blooded` where the chapter headings say `Caitiff` and `Thin-Blood`.
Exact matching would have produced three false failures — and a check that
fires wrongly costs real coverage. It compares similarity instead, which
separates cleanly: the worst genuine pair scores 0.82, while a one-clan shift
scores 0.27. Near-misses are reported as notes so a real drift cannot hide
inside the tolerance.

### Every bug here was a field that would not stop

Not one was a wrong string. All four were a Bane running past its end into the
next clan, which is invisible to any check that samples the start of a value —
a runaway field still begins perfectly.

| Symptom | Cause | Rule added |
|---|---|---|
| Brujah Bane ended `...below one die The Clan of the Beast Animals Ferals Savages` | the Gangrel title spread follows it | a heading ends the field |
| Tremere Bane ran to 5,371 chars and absorbed Ventrue's lore | nothing between them is styled as a heading | a field is one page unless it stops mid-sentence |
| Ventrue Bane crossed a full-page illustration into Caitiff prose | its last line ends `...Bane Severity`, so it read as mid-sentence | a gap of more than one page ends the field regardless |
| Tremere Bane still took `The Clan of Kings / Blue Bloods / Tyrants Warlords Patricians` | title spreads set nicknames in Bodoni, body prose is Cormorant, and neither is a heading | a field stays in one font family |

The last one is the same font-continuity test the pipeline already uses to find
sidebars. The length column in `clans_report.md` is what makes this class of bug
visible at a glance: Brujah at 231 characters beside Tremere at 5,371 is
obviously wrong, while both read perfectly if you only look at their first line.

### Verification

Three independent checks, all in `clans_report.md`:

1. **Traceability** — head, middle and tail of every Bane and Discipline note
   checked against the pages the record claims. **171/171 trace** (87 CORE, 84
   Player's Guide). Treat that number as earned rather than assumed only
   because the same check returned 13, then 8, then 1 failures as the bugs
   above were fixed; it has repeatedly demonstrated it can fail. Note that it
   compares *de-hyphenated* text — without that it reported 13 fragments
   missing that were all in the book, because the raw text layer still had
   `Bane Se-\nverity` split across lines.
2. **Names against the table of contents** — all 16 agree, 3 differing in
   spelling only (see above). This check exists because check 1 cannot see a
   wrong name, and it fires 7/7 on a deliberately broken configuration.
3. **Cross-check against published NPCs** — 125 extracted stat blocks name both
   a clan and Disciplines; **69% of their Discipline mentions are in-clan.**
   This is reported, never enforced: out-of-clan Disciplines are legal and
   common in V5, so a low number is only meaningful in bulk. It is the same
   trick the errata layer plays — an independent part of the corpus naming the
   same facts. Adding the seven clans is what moved the checkable population
   from 104 blocks to 125: an NPC whose clan was unknown could not be checked
   at all, so the coverage gap was also a *verification* gap.

A fourth check was run once and is worth recording rather than automating. The
Companion independently prints Ravnos, Salubri and Tzimisce, so their mechanics
exist in two separately typeset books. **All 9 Discipline mentions agree.** That
is corroboration from a genuinely independent source; it is not in the script
because the Companion has no table of contents at all, so locating its chapters
would need hardcoded page ranges — exactly the brittleness the rest of this
pipeline avoids.

## Whole-book prose chunking

`chunk_book.py` walks an entire book and emits heading-bounded retrieval chunks:
**9,107 chunks, 11.2M characters, across 21 books**, each carrying a breadcrumb
(chapter / section / subsection), a printed page *span* and a content kind.
`out/chunks_report.md` has the per-book table; the largest five:

| Book | Chunks | Printed pages covered |
|---|---|---|
| CORE rulebook | 945 | 373 |
| Chicago by Night | 802 | 344 |
| Cults of the Blood Gods | 757 | 257 |
| Let the Streets Run Red | 683 | 236 |
| Cults Supplement - Trails of Ash and Bone | 625 | 188 |

"Printed pages covered" is the union of chunk page *spans*, not the count of
pages a chunk begins on. That distinction used to be invisible and stopped
being so when chunks got longer: by the old measure Chicago by Night appeared
to fall from 246 pages to 211 while its character count went *up*. A metric
that moves when nothing is lost will eventually be read as a loss.

Three kinds, so retrieval can weight them:

- `prose` — body text, the default
- `flavour` — in-fiction italic passages: useful for tone, noise for rules
  lookups. ~6% of the corpus, and excluded from cross-reference targets, since
  V5 never cites a page for its fiction.
- `sidebar` — boxed asides, detected by font-family continuity

### What the chunker refuses to emit

Two rules drop material, and both were written against a measurement rather
than a page range.

**A page whose text layer is mostly unmappable is not text.** The Player's
Guide index (printed pp.244–246) came out as 10,714 U+FFFD, because PyMuPDF
cannot map its dot-leader glyphs, and `SKIP_CHAPTERS` never saw it: the PDF
outline stops at *Consolidated Antagonists* and the index inherited that name.
The obvious rule — drop chunks by U+FFFD density — would have destroyed a real
record, because the index begins *mid-page* and the first affected chunk was
two-thirds Homuncular Servant stat block. So the rule is per **page**: more
than 20% unmappable and the page is furniture. Across all 21 books exactly
three pages exceed zero, all three are that index, at 0.734–0.746, and every
other page in the corpus sits at 0.000 — the threshold has an empty interval to
itself rather than a fitted boundary.

**A buffer may not span an outline chapter.** A chunk takes its chapter and
printed page from its *first* item, and the outline chapter can change at a
page boundary with no heading item to flush on. Nothing forced a flush there,
and the consequence was invisible until inline emphasis stopped flushing and
buffers began running further: four pages of Chicago Folios fiction opened on
printed p.3, inherited `Table of Contents`, and were discarded wholesale by
`SKIP_CHAPTERS`. `add()` now flushes on a chapter change.

That fix also exposed a defect nothing had ever flagged — **the core rulebook's
index was in the corpus too**. Its dot leaders map cleanly to digits, so no
U+FFFD ever appeared and the density rule could not see it; only correct
chapter attribution let `SKIP_CHAPTERS` recognise the pages as `Index`. A
defect that produces *valid-looking* output is invisible to every check aimed
at invalid output.

Chunks record `printed_page_end` as well as `printed_page`. A heading-bounded
chunk often runs across pages — 30% span two or more — and retrieval needs the
span, not just where it began. That also matters for verification: checking a
chunk against its start page alone reported 0.64% of words as untraceable;
checking against its true span cut that to **0.11%** (107 words of 95,322
sampled), which is residual hyphenation rather than error.

## Coverage

19 of the 30 files in the asset set are extracted. What is left is either
unusable or not a book.

| Group | Books | Chunks |
|---|---|---|
| Core mechanics | core rulebook, Player's Guide, Companion | 1,670 |
| Cults | Cults of the Blood Gods + 3 supplements | 1,950 |
| Chicago | Chicago by Night, Let the Streets Run Red, The Chicago Folios, The Folios Follow-up | 2,240 |
| Sects | Anarch, Camarilla | 704 |
| Other | Blood Sigils, Gehenna War, Blood-Stained Love, Book of Nod (+Apocrypha), Storyteller's Toolkit | 1,488 |

**Three books are not extracted yet: Boston by Night, The Fall of London and In
Memoriam.** They are named explicitly in the MCP coverage declaration, because
"not indexed" and "could not be indexed" are different facts.

Until 2026-08-12 this said the PDFs were *damaged* — all three opened to zero
pages, PyMuPDF reporting `is_repaired=True` with no page tree despite valid
headers and 148 MB / 82 MB sizes. The files were not damaged; they were
**truncated**, and a big file that is 84% present looks exactly like a corrupt
one. Boston's linearization dictionary declares `/L 176479814` against
148,279,296 bytes on disk, and Fall of London declares 58,578,326 against
221,184 — 0.4% of the file. The `.7z` holds all three at their declared sizes,
so the previous unpack had simply not finished. Re-extracting gave 90, 266 and
162 pages, matching the `/N` counts in those same dictionaries; none reports
`is_repaired` and none has a single U+FFFD.

The general lesson is cheap to apply: **compare the file against its manifest
before concluding the file is broken.** A `7z l` and a size diff would have
answered this in seconds at any point in the preceding year, and the same check
found the Storyteller's Toolkit PDF missing from disk outright — which nothing
had noticed, because its records were already extracted and committed.

The remainder are the Storyteller's Screen, the character sheet, the errata
(already applied as a patch layer), the starter-set material and the loose
one-page handouts — none of which is a rules source.

**The Book of Nod yields little, and correctly so**: 60 chunks from 138 pages.
It is verse set over full-page art at ~766 characters per page, so there is
genuinely almost no prose to chunk. Yield is a property of the book.

### Stat blocks from the new books

346 further blocks, 292 of them NPCs — the city books are where the named
characters live.

| Book | Blocks | Clean | Flagged |
|---|---|---|---|
| Chicago by Night | 106 | 105 | 1 |
| Let the Streets Run Red | 105 | 105 | 0 |
| The Chicago Folios | 71 | 70 | 1 |
| Gehenna War | 48 | 38 | 10 |
| Blood-Stained Love | 14 | 14 | 0 |
| Camarilla | 2 | 2 | 0 |
| Anarch | 0 | 0 | 0 |

Gehenna War's ten are honest failures rather than recovered ones: its Blood
Sorcery rituals and Thin-Blood Alchemy formulae print the power name inside
the body paragraph (`Level 1 FLUENT STRENGTH The vampire is able to…`), so
there is no separate item to read it from and no candidate to fall through
to. Six are unnamed and four share their Discipline's name.

**This is the first time the quality gate has fired** — the original four books
flagged nothing at all. 51 of 679 blocks were quarantined, in three groups:

| Reason | n | What it turned out to be |
|---|---|---|
| a field cut off mid-word at a column break | 17 | all false; see below |
| a name shared by 3–8 blocks | 24 | a running head, or a name the parser could not see |
| a name too long to be a heading | 10 | a pull-quote attribution used as a name |

All three were worked through; 691 blocks now extract with 12 flagged. What
each cost is below, because the two surprises are more useful than the fix.

### The quarantine list was measuring the wrong things

**Every one of the 17 mid-word flags was wrong.** The check tested a value's
last word against *English* word frequency, and V5's vocabulary is proper
nouns that English does not contain. `Sire: Lodin`, `Clan: Banu Haqim`,
`Sire: Adahy`, `Convictions: Always turn the other cheek` — all checked
against the printed page, all complete. Rebuilding the test on the book's own
vocabulary did not save it: it then flagged 19, still with no true positive,
because `Duration: N/A` and `Sire: Jezebel Locke` are indistinguishable from a
word-stump by any property of the string.

The check is gone. The repo's rule is that a metric which cannot fail is not
measuring; the mirror of it is that a check which has never once been right is
not a gate — and here it was worse than nothing, because a flagged record is
excluded from the Phase 2 index. It was removing 17 good records from search.

**Meanwhile a real failure was passing.** Replacing it with a check that has a
fixed expectation to fail against — an `Attributes:` line names all nine
Attributes or it is not one — immediately found `LIANNE MILLER` (Chicago
Folios p.103), whose Mental Attributes were dropped outright because the line
carrying them was set in a style that read as a heading. That block was clean
by every other measure.

### The bigger bug was not in the quarantine list at all

Looking for the cut fields turned up something the gate was not watching:
**86 of 679 blocks had a field that had swallowed the prose after the block**,
and only 11 of them were flagged for anything. A stat block's last field —
usually `Disciplines:` — was absorbing up to three following paragraphs of
clan lore. `SYLVIA ROANHORSE`'s Disciplines ran to 1,697 characters; the
median is 39.

The cause was an unconditional append. A field value can wrap across a column
break, so any body text following a label was joined onto it. But the prose
that follows a *block* looks identical to a wrapped value, and nothing
separated them. This is the `parse_clans` Bane bug exactly — a runaway field
still *begins* perfectly, so only its length gives it away — in a parser that
never got the length check.

`continues()` now requires positive evidence: the value must not already end
in sentence punctuation, the item must be a line remainder rather than a
paragraph, and it must not open a sentence of its own. Prose fields
(`System:`, `Process:`) are exempt, because they legitimately run to several
sentences; applying the strict rule to them cut 19 genuine continuations in
the Player's Guide, which is what made the distinction necessary. **44,465
characters of foreign prose came out of 69 field values.**

Three cases took a second pass to get right, and each one is a boundary the
first version put in the wrong place:

| Case | What went wrong |
|---|---|
| `Equipment: Dogeared copied fragments of` / *The Book of Nod* / `, preserved Kindred heart` | V5 italicises book titles *inside* running text, so the value arrives in three items and the middle one satisfies every test in `namelike`. Naming it truncated the field. Continuation is now tested before namehood. |
| `Skills: ...Persuasion (Lovebomb` + `ing) 5, Subterfuge 3; Academics...` | A column break mid-word, with 119 characters after it. The 60-character cap cut it. |
| `Clan: Lasombra` + `ed in history books as one of the most tactically brilliant soldiers...` | Lifting the cap for lowercase continuations put 190 characters of lore back in a `Clan:` field. |

The last two are indistinguishable at the join — both are a lowercase
fragment following a value. What separates them is what the continuation *is*:
an enumerated field continues as more enumeration (`Subterfuge 3; Academics
(Psychology) 3`) and prose does not carry ratings. Past the length cap, a
lowercase continuation now has to keep counting.

**The check that caught all three** was not the extraction numbers, which
never moved: it was asking whether every span the change *removed* could still
be found somewhere in that book's prose chunks. 63 of 65 can. One is a correct
removal (`THIN-BLOOD MERITS:` values that had been glued onto `Disciplines`),
and one is a genuine loss of about 70 characters — a Malkavian loresheet whose
opening `chunk_book` also drops, so the corrupted field had been its only copy
in the index. That is a `chunk_book` gap, not an extraction one: the chunk on
Chicago by Night p.270 begins mid-sentence at "to be. The Cobweb catches" and
ends mid-sentence too.

### Names: uniqueness is the repair, not just the alarm

The shared-name check already knew `LET THE STREETS RUN RED` was not a name.
It said so at the end, as grounds for quarantine. But the real heading was
still on the stack, one place further down — the running head was simply
nearer. Blocks whose name is shared by more than two now fall through to
their next candidate and the count is taken again, which recovers them
instead of discarding them. Anything with no candidate left is still reported
unnamed, and Gehenna War still has six of those.

Three further naming fixes came out of the same pass:

| Cause | Fix |
|---|---|
| Pull-quote attributions are display type, so they arrive in a heading role and named 10 blocks (`— Honor Mercer, bemoaning her fate as a childe of Mark Decker`) | a candidate beginning with a dash is a speaker, not a heading |
| Some books set block names in a secondary family with no bold and no accent, so `role()` calls them body text — Chicago by Night's Oblivion powers, Gehenna War's rituals | a short capitalised line in a non-body family, immediately before the block, is its name |
| With no heading in between, the *nearest* heading at any distance won: all ten of Chicago by Night's Oblivion powers were named `WAUNEKA`, after a loresheet six pages earlier | bound the reach to 4 pages |

The bound is measured, not chosen. Chicago prints the name, then a multi-page
write-up, then the rest of the sheet, so a real name is often pages away: 78%
of blocks are named from their own page, 97.5% within two, and the furthest
genuine case is Kevin Jackson at four. Setting it to one — the intuitive
value — cost 87 correctly-named blocks and was caught only because the flag
count tripled.

Names recovered include `RONALD BOG`, `MISS JANICE`, `EMERSON DAY`,
`ALPHONSE GABRIEL CAPONE`, `TENEBROUS AVATAR` and `STYGIAN SHROUD`.

### The breadcrumb had the same bug, and it was being served

Fixing the names exposed it: `TENEBROUS AVATAR` came back from the query
interface labelled section `WAUNEKA`. The Chicago books set NPC names as
`h_section`, so the section trail latches onto a character and then labels
everything after it — `FELICIA PAGE` was given as the section of 16 later
blocks, one of them 27 pages away, and `JANE Q. PUBLIC` of 21. Unlike the
names, this was never flagged and never quarantined; it went straight into
every result the tool returned.

Distance is the wrong test here, because a real section legitimately spans a
dozen pages (`Ready-Made Characters` covers p.238–250). What separates them is
what the string *is*: **if some block in the book is called that, it is a name,
not a section.** That cleared 251 breadcrumbs and changed none to something
else; the 34 that survive are all genuine (`Murder Mystery > The Parkie Mob`,
`Werewolf Hunting > Blue's Advice`). Blocks that lost one now show their
chapter alone, which was the useful half anyway (`Oblivion Ceremonies`,
`Blood Sorcery Rituals`).

**The `chapter` half of the trail is not fixed, and the same trick will not
fix it.** Chicago by Night's ten Oblivion powers still report chapter
`WAUNEKA`, because the appendix has no chapter heading the profiler can see
and the last one it saw was a loresheet named after that character. Identity
cannot be the test here: `Obfuscate` is both a chapter and a block name, and
clearing on that basis would strip the chapter from every Obfuscate power.
Distance cannot either — genuine chapters run to 115 pages, and this one is
six. The measurement is worth recording for whoever tries: where a chapter
heading is *also* a block name, every genuine case is within 8 pages, so the
two populations do not separate. Fixing it means detecting the appendix's own
heading, not tuning a threshold on the trail.

**Verified against the source, not against the parser.** All 685 names were
searched for in the text layer of the pages they could have come from; one
was not found, and that one is a harness artifact — `BREE “AUGUST” BARNES,
SOLDIER OF THE ANARCH MOVEMENT` is printed on three lines *and* doubled for
the knockout effect, so the concatenation breaks. Seven renamed blocks were
then read on the page in full, including two where the correct answer was not
the obvious one: the sheet on p.205 of Let the Streets Run Red sits *above*
the `ELETRIA` heading and belongs to Allicia, so the attribution the parser
used to trust was naming the wrong character.

**Anarch yielding zero is correct**, for the same reason the Companion does: it
is a prose sourcebook whose characters are described in paragraphs rather than
labelled fields. Its 331 chunks are where its content is.

## Storyteller's Toolkit — victims and sites

`parse_toolkit.py` turns the Toolkit's two random-generator chapters into 100
victim and 100 site records. It is the only parser here whose output nothing in
Phase 2 consumes: the same pages are already prose chunks, and the records exist
because a generator needs a *field* ('this victim's Resonance is Choleric'), not
a passage that ranked highly.

Three things about it are worth reusing.

**The raw text layer is a genuinely independent witness — for what it can
witness.** Every parsed value is compared, punctuation and spacing removed,
against `page.get_text()` for the pages it claims: no profiling, no roles, no
column sorting, so it shares no machinery with the parse it checks. On the first
run it reported 16 values missing, all of which are printed exactly as parsed —
because **reading order is not raw page order**, and a value that wraps across a
column break is contiguous in one and split in the other. The check now verifies
each *fragment* (733 of them) and states plainly that it cannot witness the
join. That is the harness being wrong about the data, again.

**The prose chunker is the witness for the join, and it lost — then it was
fixed, and the count is how we know.** `chunk_book.py` reads the same item
stream with a different state machine, so a disagreement localises a bug in one
of the two. There was exactly one: `85 Stadium`'s supporting cast contains an
italicised cross-reference (*Night Game*, Core p.326); an italic item was
`flavour` rather than prose, so it flushed the chunker's buffer and the
fragments either side fell under `MIN_CHUNK_CHARS` and were dropped outright.
That chunk shipped beginning `Core p. 326)` with its field label gone.

**One visible disagreement, 1,756 actual occurrences.** Inline italic emphasis
— a book title, a cross-reference, a stressed word — is italic in every book,
and each instance was splitting a sentence and discarding whatever landed under
120 characters. Only this one entry had a second parser watching it, which is
the whole argument for keeping a redundant witness: the defect was corpus-wide
and the cross-check saw one instance of it.

`chunk_disagreements` moved 1 → 0 on 2026-08-01. Because `parse_toolkit` reads
the PDF itself rather than the chunks, that zero is independent confirmation
rather than the chunker agreeing with itself.

**The book's own introduction is a free correctness test.** p.8 promises 'an
even breakdown of the four Resonance types' across the hundred victims, so
25/25/25/25 is a claim the book makes about its own table and the parse can fail
it. It catches a lost entry and a Resonance read off the neighbouring line —
neither of which moves the entry count. The sites are uneven by design
(Phlegmatic 43, Animal Blood 4) and are deliberately not checked this way.

Two entries needed the state machine loosened, and both are instructive.
`47 Hospital` prints its Resonance as a roll, each outcome on its own colon-led
line ('1-6: Melancholy,'), and treating any unrecognised label as the end of the
entry cost it its `other systems` field entirely. But the *hundredth* site is
followed by a page of omens, every one of which is also a colon-led line. The
rule that separates them is completeness: an unrecognised label ends the entry
only once every field of that chapter has been filled.

## Cross-references

`resolve_xrefs.py` turns V5's constant `(see p. N)` pointers into links between
records, using the per-book printed-page offset. **92 references found, 92
resolved, 40 of them pointing at a different book** — the sourcebooks cite the
core rulebook constantly (`Vampire: The Masquerade, p. 298`).

The committed report used to read 89/89/37, and it is worth being exact about
why it moved, because the obvious explanation was wrong. It was not the stat
block changes: **the old report was simply stale**, written when `out/` held
only five books' extraction, so its own coverage table listed five. Re-running
the resolver against the current corpus with the *pre-change* stat blocks gives
94 references and 92 resolved; with the current ones, 92 and 92. The change's
real effect is **−2 references, both of them unresolved** — spurious `p. N`
citations that lived inside the lore prose a field had swallowed.

Which means the 100% deserves the usual suspicion: it is 100% because the only
two failures were deleted. The rate before was 92/94.

Resolution went 66% → 100% purely because whole-book chunking gave the
references something to point at; the resolver itself is unchanged. Verified:
all 89 targets contain the cited content, and **88 of 89 land on the exact
cited page** (the last uses the two-page span tolerance).

Resolution prefers a named topic over a bare page: `(See Dominate, p. 254)`
resolves to the Dominate Discipline rather than to whatever else sits on p.254.

An earlier version of the resolver also reported 100%, but falsely: its
fallback returned the nearest preceding record no matter how distant, so
`p. 219` "resolved" to a table on p.216 and `p. 373` to one on p.324. **A
resolver that cannot fail is not resolving anything.** Bounding the fallback to
two pages — roughly how far a record can still be running — dropped it to a
real 66%, and only then did extending coverage raise it honestly to 100%.

`xrefs_report.md` lists the indexed page span per book, so any future
unresolved reference can be read as a coverage gap rather than a parse failure.

## Details worth knowing

**Power names carry no capitalisation.** V5 sets them in a small-caps face
applied to lowercase text, so the text layer yields `bond famulus`. Names are
title-cased on output. Casing of small words follows a stop-word list, so
verify any name you intend to display verbatim.

**De-hyphenation uses a mid-line compound test.** CORE's narrow 3-column
measure produces ~2,800 line-break hyphens, but real compounds
(`blood-hungry`) also break at line ends. A justification hyphen can only
appear at a line end, so `collect_real_compounds` harvests every hyphenated
pair that appears *mid-line* anywhere in the book; those are protected, and
word-frequency data decides the rest. `Animal-ism` rejoins; `self-control`
does not.

**Field labels are matched by text as well as by font.** V5's typesetting is
not perfectly consistent — one `Duration:` in Potence is set in the body font
rather than bold, and Blood Sigils sets `General Difficulty:` in two different
fonts. Font detection alone drops those.

**Fields wrap across columns and pages.** After a power's first field label,
subsequent body text is treated as a continuation of that field rather than as
description, because V5 always lays out description first, then fields.
`Amalgam:` is excluded from this rule since it prints *above* the description.

**A heading occupies the start of its line.** That is what makes a run-in
heading "run-in". Cults of the Blood Gods sets stat *values* in accent crimson
at body size (`Attributes: Strength 3, Dexterity 4...`), so without this rule
the value reads as a heading and cuts the stat block in half.

**Sidebars are detected by font family continuity.** V5 sets sidebars entirely
in a secondary family — CORE's are GillSans against a Cormorant body. But the
Player's Guide *names powers* in GillSans too, so the heading's own family
proves nothing. The test is whether the text that *follows* stays in that same
non-body family. Without it, CORE's `HOW FAST IS FAST?` sidebar in the middle
of Celerity reads as a power and steals the Cost and System belonging to Blink.

**Soft hyphens rejoin with no space.** U+00AD *is* a discretionary line break,
so its halves fuse directly. Stripping it before joining is what produced
`Dexter ity` and `Cha risma` in Cults.

**Display type is not always a heading.** Cults sets flavour prose in
Cornet-Regular at 1.8× body size. Since real titles are rare, a genuine title
style accounts for a sliver of a book's characters (0.6–1.1%) while a display
face used for prose does not (6.7%). Headings are also capped at 90 characters.

## Table review queue

`queue_tables.py` produces 28 candidates for the CORE rulebook. Each entry has:

1. a **cropped PNG** of the region, so the true layout is visible at a glance
2. a **draft markdown grid** — explicitly untrusted
3. the **complete raw region text**

Point 3 matters. On the success-threshold table (printed p.119) the draft grid
loses the right-hand column on alternating rows *and* drops the header row
entirely, while the raw text retains everything including
`difficulty of action / difficulty number`. So the reviewer is retyping a
layout, never hunting for missing values.

### Transcription result

All 28 have now been transcribed by hand into `out/tables_verified.md`, which is
the editable source of truth. `build_tables.py` regenerates
`out/tables_verified.json` and `out/tables_review.html` from it.

| | Count |
|---|---|
| Real tables | 24 (180 rows) |
| False positives | 4 |
| Human-verified against the book | 24 (all) |
| Open items | 0 |

The 4 false positives are three blank character-sheet regions (p426 ×2, p427)
and a two-column prose layout on p372 that merely looked aligned.

**Verification.** 372 text fragments cross-checked against the source text; 371
matched exactly. The single deviation is `Humanity 5` on p241 — the errata
correction, since the printed table lists `Humanity 7` twice. That the
extraction reproduced the exact defect the errata names, and that the fix is the
only string in 180 rows not traceable to the PDF, is good evidence the
transcription is faithful rather than reconstructed from memory of the rules.

### What the human review caught — and the rule it produced

Four corrections came out of the review, and **every one was a row- or
cell-grouping error**, never a wrong string:

| Table | Error |
|---|---|
| p216 Blood Potency | Feeding penalties for BP 6/7 and 8/9 are shared cells that overflow, not per-row values |
| p212 Feeding | "Maximum non-harmful drink" shares "Includes licking wound closed" with "Sip from human"; it was left empty |
| p228 Random Temperament/Resonance | One table with two *paired* columns, wrongly split into two independent roll tables |
| p324 Chasse | The 5-dot row is one row with two lines in its cell, read as two rows |

**The resulting rule: `medium` confidence — raw text with no crop — is only
valid for simple two-column label→value tables.** Grouping is precisely the
information the text layer does not carry: it cannot say whether a value spans
three rows, whether two columns are paired or independent, or whether vertical
space is leading or a row break. Anything beyond a flat label→value list must be
crop-verified or rated `low`.

The p228 miss is the instructive one. I rated it `medium` and did not flag it,
because the raw text listed both columns as consecutive runs and reading them as
two separate tables was self-consistent. Text-only was never safe there, and the
confidence rating — not the transcription — was the actual failure.

Note that `find_tables()` supplied all 28 candidates; the geometric detector
contributed none, because V5 splits a table's columns across *separate* text
blocks, which defeats block-scoped detection. Worth revisiting with
`pymupdf_layout` before investing more in custom geometry.

## Verification

Three independent checks, all in the generated reports:

1. **Heading reconciliation** — 130 run-in headings in the chapter =
   121 stat records + 9 prose sub-headings. Nothing is dropped silently; the
   9 non-powers are listed by name and page in `out/report.md`.
2. **Errata cross-check** — the errata independently names powers, printed
   pages and Discipline levels. All 4 Chapter 8 entries resolved: 1 applied,
   3 already-fixed. Two of those are *structural* (`Add "Level 3" header prior
   to Scry the Soul`), and both confirmed the parsed level, which validates the
   level grouping against an outside source.
3. **Field-integrity scans** — no stray `System:`/`Duration:` labels left
   inside descriptions, no unterminated field values, no residual
   `word- word` hyphen artefacts.

## Known source-level quirks (not bugs)

- **Thin-Blood Alchemy has no `Type:` or `Masquerade threat:` line** in the
  book. Verified against printed p.282; whitelisted in the parser.
- **`Fortify the Inner Facade`** — the PDF's own text layer for that heading
  reads `facade` without the cedilla, though body text elsewhere uses
  `façade`. The extraction is faithful to the source. Worth adding an accented
  alias at indexing time so both spellings retrieve.
- **`Dexterity- or Athletics-based`** (Cat's Grace) is a suspended hyphen in
  the original, correctly preserved.
- **The errata is partly pre-applied** in this PDF printing — 3 of 4 Chapter 8
  entries were already fixed. Do not assume a given PDF matches first
  printing; always run the errata layer and read its report.

## Next

Three items on this list were "embed and index the chunks", "resolve the
`(see p. N)` cross-references" and "chunk the prose-shaped books". All three
are done — Phase 2 indexes 10,110 documents, 93/93 references resolve, and 21
books are chunked. What is actually left:

- ~~Fix the chunker's italic flush.~~ **Done 2026-08-01**, and it was 1,756
  splits across 19 books rather than the one field the cross-check could see.
- **Fill the page gaps.** CORE covers 373 of 393 numbered pages once coverage is
  measured as the union of page spans rather than as chunk start pages; the ~20
  missing are full-page art and chapter dividers. The old figure was 291 of 393
  and the "~100 missing" it implied was mostly a measurement artefact, not a
  gap. Still worth confirming none of the remainder is a chapter the chunker
  skipped for the wrong reason.
- **Extend the errata layer** to the remaining 11 out-of-scope entries once
  their chapters are extracted.
- **The three unextracted books** — Boston by Night, The Fall of London, In
  Memoriam. The PDFs were truncated, not damaged, and are whole as of
  2026-08-12; what is left is a pipeline run over them.
- **Chicago by Night's Oblivion powers still report `chapter: WAUNEKA`.**
  Neither the distance bound nor the identity test can fix it; see
  [Details worth knowing](#details-worth-knowing), and do not reach for a
  threshold.
