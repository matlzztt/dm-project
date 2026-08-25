# Phase 1a — PDF Structure Analysis & Extraction Pipeline Design

**Date:** 2026-07-30
**Corpus:** `V5E - All Official Assets.7z` → 60 PDFs, 5,488 pages, 1.13 GB uncompressed
**Method:** PyMuPDF probe across all 60 files (8 evenly-sampled pages each), plus deep inspection of the CORE Disciplines chapter, dark-panel spreads, tables, and cross-references.

---

## Headline findings

1. **Every PDF has a real embedded text layer. No OCR is needed anywhere.** Sampled character density runs 732–4,325 chars/page across all 57 content books. Zero scanned/image-only books. This removes the single biggest risk in the README's plan. (The only low-text files are non-prose assets: `Cover` 0 chars, `Relationship Map Sheet` 160, `CHARACTER SHEET` 620 — blank forms and art, as expected.)
2. **Typography is a deterministic structural signal.** Each book uses a small, consistent set of (font, size, colour) styles that map cleanly onto heading levels, run-in power names, and field labels. Structure can be recovered by rule, without an ML layout model.
3. **The README's "20–30% manual curation" estimate is too pessimistic for prose and too optimistic for tables.** Expect **<5%** curation on body text and stat blocks, but **near-100%** on rules tables.
4. **Tables are the only genuine hard problem.** They are borderless, and PyMuPDF's detector both under-finds them and mis-merges cells.
5. **Font names are book-specific**, so the pipeline needs an auto-derived style profile per book rather than one hardcoded ruleset.

---

## 1. Corpus inventory

| Tier | Books | Pages |
|---|---|---|
| Core rules | CORE Rulebook (430), Errata (1), Storyteller's Toolkit (40), Storyteller's Screen (5) | 476 |
| Mechanics sourcebooks | Player's Guide (250), Blood Sigils (186), Cults of the Blood Gods (278), Companion (65) | 779 |
| Faction/setting | Camarilla (201), Anarch (201), Sabbat (134), Second Inquisition (166), Gehenna War (162) | 864 |
| City books | Chicago by Night (357), Let the Streets Run Red (252), Chicago Folios (177), Folios Follow-up (222), Boston by Night (90), Fall of London (266) | 1,364 |
| Cults supplements | Trails of Ash and Bone (196), Children of the Blood (110), Forbidden Religions (95) | 401 |
| Story modules | 14 modules, incl. Crimson Gutter (170), In Memoriam (162), Blood-Stained Love (158), New Blood (158) | ~980 |
| Sheets / handouts | Character sheet, 7 premades, cards, reference guides, Month of Darkness, loresheet | ~60 |

Page geometry is near-uniform US Letter (612×792 pt, ±10). Two exceptions: **Book of Nod** (432×648, digest-size, only 2 fonts, 732 chars/page — a poetry book, low mechanical value) and **Boston by Night** (595×842, A4, 12 pt body — a different production pipeline).

**Producers:** 41 of 60 came from Adobe PDF Library 15/16/17 — professional, consistent output. Outliers worth flagging: `ilovepdf.com`, `pdf-lib`, `Nitro PDF Pro`, and one `Adobe Acrobat Image Conversion Plug-in` file. These were likely re-processed after the fact and deserve individual spot-checks before bulk ingestion.

---

## 2. Text-layer quality

Confirmed on the CORE Disciplines chapter (Animalism, PDF pages 246–248): reading order across the 3-column layout is **correct** in PyMuPDF's default sort. Column 1 flows fully before column 2; the boxed `EXAMPLE:` sidebar is emitted in place rather than spliced mid-sentence.

Dark-background spreads (white text, `color=0xffffff` — 62 of CORE's 430 pages, e.g. the Concepts "Example of Play") are **full-page inverted designs, not floating overlays**, so they extract in correct order too. White text should be kept, not filtered.

### Artefacts requiring normalisation

| Artefact | Example | Fix | Effort |
|---|---|---|---|
| Letter-spaced running heads and folios | `C O R E B O O K`, `D I S C I P L I N E S`, `2 4 4` | Drop by style (small GillSans, crimson or grey, page-edge y-position) | Trivial |
| Duplicated bullet glyphs | `■\n■` (one `ZapfDingbatsITC` + one body-font copy) | Collapse to single `-` | Trivial |
| Soft hyphenation at line breaks | `crea-\ntion`, `Disci-\npline`, `charac-\nter` | Rejoin when next line starts lowercase **and** the joined form is a known word; otherwise keep the hyphen (`blood-hungry` is real) | Low, but must be careful |
| Cross-references to printed pages | `(see p. 226)` | Resolve via per-book offset (§4) | Low |

**Hyphenation is overwhelmingly a CORE-book problem** — ~2,760 line-break hyphens (2.8 per 1k chars) because of its narrow 3-column measure. Player's Guide, Blood Sigils and Cults sit at 0.0–0.1 per 1k chars. So the de-hyphenation dictionary check only needs to be careful on one book.

---

## 3. Typographic structure map

The Disciplines chapter resolves into an unambiguous hierarchy:

| Role | Style (CORE) | Example |
|---|---|---|
| Chapter title | `BodoniSvtyTwoITCTT-Book` 22 pt, black | `General Rules` |
| Section heading | `Cormorant-Bold` 14 pt, crimson `#790914` | `Characteristics`, `Amalgam Powers`, `Level 1` |
| Power / run-in name | `GillSans-Bold-SC700` 7 pt small-caps, crimson | `bond famulus`, `learning disciplines` |
| Field label | `Cormorant-Bold` 10 pt, black | `Type:`, `Dice Pools:`, `Cost:`, `System:`, `Duration:` |
| Body | `Cormorant-Light` 10 pt | — |
| Flavour / example | `Cormorant-LightItalic` 10 pt | — |
| Running head | `GillSans-SemiBold` 7 pt crimson | discard |
| Folio | `GillSans-SemiBold` 8 pt grey `#868786` | discard |

**Power names are set in lowercase small-caps**, so casing alone won't identify them — font detection is required. This is the main reason a naive `pdftotext`-plus-regex approach would fail.

### Styles vary by book — profiles must be derived, not hardcoded

| Book | Body style | Accent colour | Chapter title |
|---|---|---|---|
| CORE | Cormorant-Light 10 | `#790914` | BodoniSvtyTwoITCTT-Book 22 |
| Player's Guide | EBGaramond-Regular 11 | `#76031a` | BodoniSvtyTwoITCTT-Book 20 |
| Companion | EBGaramond-Regular 11 | `#76031a` / `#830b20` | BodoniSvtyTwoITCTT-Book 20 |
| Blood Sigils | EBGaramond-Regular 11 | `#76031a` | Cormorant-Bold 16 |
| Cults of the Blood Gods | Cormorant-Regular 10 | `#7e1321` | Cornet-Regular 16/18 |
| Errata | CormorantGaramond-Regular 11 | none | BodoniSvtyTwoITCTT-Book 30 |

Stable invariants to build the profiler on:

- Body text is a **single dominant style holding >80% of characters** on content pages — trivially auto-detectable.
- Headings are **larger than body and/or in the crimson accent family** (all six books use a dark red in the `#76031a`–`#830b20` range).
- Field labels are **bold + terminal colon**. Match on the label text pattern, *not* the font: Blood Sigils sets `General Difficulty:` in **both** `EBGaramond-Bold` and `Calibri-Bold` on different pages. Authoring is inconsistent; the text pattern is not.

### Stat blocks are schema-shaped

Discipline powers follow a rigid, machine-parseable template:

```
Level N
  <power name>            (small-caps, crimson)
  <prose description>
  - Amalgam: <Discipline N>       (optional)
  - Dice Pools: <Attribute + Skill/Discipline>
  - Cost: <Rouse Checks / free / ...>
  - System: <resolution rules>
  - Duration: <One Scene / Passive / ...>
```

Discipline headers carry `Type:`, `Masquerade threat:`, `Blood Resonance:`. Analogous label sets appear elsewhere: `Clan:`, `Prerequisites:`, `Bane` (Player's Guide); `General Difficulty:`, `Ingredients` (Blood Sigils rituals); `Standard Dice Pools:`, `Physical/Social/Mental` (Cults, NPC blocks).

**This is the highest-value extraction target** — these blocks can go straight into typed records (JSON), not just prose chunks, which is exactly what Phase 3 generators need to stay mechanically valid.

---

## 4. Navigation and cross-references

**Bookmarks/TOC:** 37 of 60 files have a PDF outline, and 34 have 10+ entries — many deep (Cults 529 entries at depth 5; Fall of London 542 at depth 6; Chicago by Night 367 at depth 5). CORE has 223 entries at depth 5, with per-Discipline granularity (`Disciplines → Animalism`, `Auspex`, `Celerity`, `Dominate`…). **Use the outline as the primary sectioning spine wherever it exists.**

**23 files have no outline**, but most are single-page sheets and handouts where it doesn't matter. Of the 36 books of 40+ pages, only **5** lack an outline, and one of those is a duplicate: **Companion** (65 pp, mechanics — the significant one), **Second Inquisition** (166 pp), **Boston by Night** (90 pp), **Storyteller's Toolkit** (40 pp), and `Story Guide - Printer-Friendly` (45 pp, duplicate of an outlined file). Also worth flagging: **Folios Follow-up** (222 pp) has an outline of only 2 entries, so it is effectively unsectioned. These six need heading-driven sectioning via the font profile.

**Printed-page offset is constant per book**, so `(see p. 226)` resolves deterministically:

| Book | PDF 1-index − printed page | Agreement |
|---|---|---|
| CORE | +2 | 50/50 sampled pages |
| Player's Guide | +2 | 29/29 |
| Blood Sigils | +2 | 22/22 |
| Companion | 0 | 8/8 |
| Cults of the Blood Gods | +1 | 27/29 |

Detect the offset once per book by reading the folio style, then store both `printed_page` and `pdf_page` on every chunk. CORE contains ~90 `see p. N` references; sourcebooks 12–32 each — small enough to resolve into real chunk links, which meaningfully improves retrieval (a query about Disciplines can pull in the Blood Potency rules it depends on).

---

## 5. Tables — the one real problem

Scanning CORE pages 116–205 (the Rules and Characters chapters, where tables concentrate) `find_tables()` found only **3** tables with ≥3 rows and ≥2 columns. That is a clear under-detection: V5 uses borderless tables with whitespace-only column separation.

Worse, the tables it *does* find are corrupted. The success-threshold table extracts as:

```
['Routine (striking a stationary target, ...)',              '1 success']
['Straightforward (seducing someone ... 2 successes\nmood', None]        <- value swallowed into col 1
['Moderate (replacing a car's sound system, ...)',           '3 successes']
['Challenging (locating the source of a whisper ... 4 successes', None]  <- same failure
```

Alternating rows lose the right-hand column: the value gets absorbed into the left cell's text. Silently wrong data — the worst failure mode for a rules reference.

**Recommendation:** do not trust automated table extraction. Instead:

1. Detect table *candidates* by geometry — clustered short text blocks with consistent x-positions and no sentence-terminal punctuation.
2. Emit each candidate to a review queue as a proposed markdown table alongside a rendered page image.
3. Hand-confirm. **Measured: 28 table candidates across the whole 430-page CORE rulebook**, on 24 distinct pages — dozens, not hundreds, so a few hours of work. These are the assets most likely to be queried verbatim at the table, so verifying them is worth the time.

The review queue is built (`phase-1-extraction/queue_tables.py`). The decisive design choice is to emit the **complete raw text of each table region** alongside the untrusted draft grid. On the p.119 example above, the draft loses the right column on alternating rows *and* drops the header row, while the raw text retains everything including `difficulty of action / difficulty number`. The reviewer retypes a layout rather than hunting for missing values.

One correction to the plan in this section: geometric detection of table candidates **does not work block-scoped**, because V5 splits a table's columns across separate text blocks. All 28 candidates came from `find_tables()`; the custom geometry pass contributed none. Worth trying `pymupdf_layout` before investing further in bespoke geometry.

**Outcome (2026-07-30): the CORE tables are done.** 28 regions resolved into 24 tables (180 rows) and 4 false positives, all reviewed against the printed book. 371 of 372 text fragments trace back to the PDF text layer; the one deviation is the p241 errata fix.

The review produced a rule worth carrying into every later book. **All four errors found were row- or cell-grouping errors, never wrong strings**: a note shared across three rows, a value shared between two rows, a paired two-column table mistaken for two independent ones, and a two-line cell read as two rows. Grouping is exactly what the text layer cannot express — it does not encode whether a cell spans rows, whether adjacent columns are paired, or whether vertical space is leading or a row boundary. So transcribing from raw text alone is safe *only* for flat two-column label→value tables; anything else must be checked against the rendered image. This also revises §5's framing: the risk in tables is not misread characters, it is misread structure.

---

## 6. Recommended pipeline

```
7z archive
  └─> pdfs/                          [41/60 mirrored; all 8 priority books verified byte-identical]
        │
        ├─ 1. profile_book()         derive per-book style profile
        │      • body style = dominant (font,size)
        │      • accent colour family, heading size tiers
        │      • folio style -> printed-page offset
        │      • drop-styles: running head, folio
        │
        ├─ 2. section()              PDF outline where present (37 files)
        │                            font-driven headings where absent (6 real books)
        │
        ├─ 3. extract_spans()        PyMuPDF dict mode, default sort
        │      • normalise: de-space tracked caps, collapse ■■, de-hyphenate
        │      • tag each span with its structural role
        │
        ├─ 4a. parse_statblocks()    -> typed JSON records (Disciplines, rituals,
        │                               clans, NPCs, loresheets, merits/flaws)
        ├─ 4b. chunk_prose()         -> markdown chunks, heading-bounded
        └─ 4c. queue_tables()        -> human review, page image + draft markdown
                │
                └─> chunks with metadata: book, chapter, section, printed_page,
                    pdf_page, role, resolved xrefs
```

**Toolchain:** PyMuPDF 1.28 alone covers steps 1–4. No OCR, no layout model, no cloud service. Keep `pymupdf_layout` in reserve if column detection fails on the city books (not yet tested — those use denser layouts).

**Chunking strategy:** hybrid, driven by content type rather than a fixed token window.

- **Stat blocks → one chunk per power/ritual/clan/NPC**, plus a typed record. Self-contained by design; the book already did the chunking.
- **Prose lore → heading-bounded chunks**, split at the section-heading tier, with the chapter/section path prepended as context. Sub-split anything over ~800 tokens at paragraph boundaries.
- **Tables → one chunk per table**, never split.
- **Flavour/italic fiction → tag separately and index at lower weight.** It is ~15% of the corpus, useful for tone in generators, noise for rules lookups. Keeping it separately tagged serves the README's token-efficiency goal directly.

---

## 7. Revised effort estimate

| Work | README estimate | Revised |
|---|---|---|
| OCR / text recovery | implied risk | **none needed** |
| Prose extraction curation | 20–30% | **<5%** — normalisation is rule-based |
| Stat block extraction | not scoped | **low** — rigid schema, high confidence |
| Table extraction | not scoped | **~100% manual review**, ~60–100 tables |
| Per-book style profiling | not scoped | 60 profiles, mostly automatic; ~6 outlier books need hand-tuning |

Net: Phase 1 is **less risky than the README assumed**, with the risk relocated from "can we read the PDFs at all" to "tables must be hand-verified."

---

## 7a. Prototype outcome (built 2026-07-30)

The Disciplines prototype in [`phase-1-extraction/`](../../phase-1-extraction/README.md) confirms the design. Results: **121 stat records** (110 powers, 26 rituals, 7 formulae — 121 total across 11 Disciplines), **29 prose chunks**, **0 warnings**, ~2 s runtime.

Design points that survived contact with the data:

- Style-derived profiling works; no fonts are hardcoded.
- Explicit column clustering recovers reading order on the 3-column grid.
- Discipline stat blocks parse into typed records with 93% `System` coverage. Lower coverage on `Cost` (76%) and `Dice Pools` (37%) is faithful to the source — many powers have no dice pool, and rituals use `Ingredients`/`Process` instead of `Cost`.

Three refinements the analysis did not anticipate:

1. **De-hyphenation needs a corpus signal, not just a dictionary.** Word frequency alone rejoins `self-control` incorrectly. A justification hyphen can only occur at a line end, so harvesting every hyphenated pair that appears *mid-line* in the book gives a protected-compound list. That plus frequency data resolved all cases.
2. **Field labels must be matched by text as well as by font.** One `Duration:` in Potence is set in the body font. Font detection alone silently loses it. This confirms and generalises the Blood Sigils observation in §3.
3. **Stat block fields wrap across columns and pages.** Once a power's first field label is seen, following body text is a continuation of that field, not description — except `Amalgam:`, which prints above the description.

**The errata cross-check proved its worth as a correctness test.** All 4 Chapter 8 entries resolved: 1 applied, 3 already-fixed. Two are structural (`Add "Level 3" header prior to Scry the Soul`) and independently confirmed the parsed level grouping. It also revealed something not visible from the PDFs alone: **this printing already incorporates most of the errata**, so the patch layer must distinguish *applied* from *already-fixed* rather than assuming first-printing text.

## 7b. Multi-book generalisation (built 2026-07-30)

The profiler runs unmodified on all 8 priority books, and `extract_statblocks.py` extracts stat blocks from any of them with no per-book code: **352 blocks, 283 clean (80%)**, 69 flagged for review. Full details in the [pipeline README](../../phase-1-extraction/README.md).

Two findings that revise this document:

**§3's "profiles must be derived" holds, but the style→role mapping needed five corrections that only multi-book contact revealed.** Each was a case where one book's convention collided with another's:

| Signal | Why the naive rule failed |
|---|---|
| Small-caps faces | Render the initial at full size and the rest at ~70%, so a size-based test splits `System` into `S` + `ystem`. Size must not enter the test. |
| Accent colour at body size | Names powers in the Player's Guide, but marks stat *values* in Cults. Position decides: a heading starts its line. |
| Font family | Marks sidebars in CORE (GillSans vs Cormorant body) — but the Player's Guide names powers in GillSans too. The test is whether the *following* text stays in that family. |
| Oversized type | Titles in most books, flavour prose in Cults (Cornet-Regular at 1.8× body). Character share separates them: 0.6–1.1% vs 6.7%. |
| Bold at body size | Field labels — but also inline self-citation, `**Vampire: The Masquerade** (p. 272)`, which reads as a `Vampire:` field. Labels must open their line. |

The general lesson: **style alone is ambiguous across books; style plus position is not.** Every fix above resolves a style collision by adding a positional or corpus-level constraint rather than a per-book exception.

**Update (2026-07-30): naming resolved, 346 blocks, 334 clean (96.5%), all 346 names traceable to the printed book.** Six more style collisions surfaced, all of the same shape, plus two findings that generalise beyond V5:

- **V5 fakes knockout text by printing the same string twice at identical coordinates.** Cults of the Blood Gods sets every NPC name black-under-white, so the text layer contains `FRANKLIN BRYANT FRANKLIN BRYANT`. Any extraction pipeline for design-heavy PDFs needs to deduplicate spans by (text, position) — this corrupts content silently wherever it occurs, not just in names.
- **A fixed page-sampling stride can alias with recto/verso alternation.** The profiler sampled every 6th page from an even start; Blood Sigils prints its running head only on odd pages, so the sampler never saw it once, and an unseen style cannot be classified as chrome. That head then named 14 stat blocks. Alternating page furniture is near-universal in printed books, so sampling must cover both parities — the profiler now takes consecutive *pairs*.
- **Page furniture is not only at the top and bottom.** Blood Sigils prints a chapter banner at 44pt and a matching tab at 11pt in the *outer margin* on every page of the chapter; both read as headings and split stat blocks. Detecting chrome needs the left and right margins as well, plus the observation that a style carrying only a handful of distinct strings across many pages is furniture rather than a heading.
- **The most valuable integrity check is uniqueness, not plausibility.** `Vampire: The Masquerade` passed every heuristic gate (short, title-cased, found on the page) while being wrong 14 times. Flagging any name shared by more than two blocks caught it immediately. Where a value should identify one thing, test that it does.

**Not every book is record-shaped.** The Companion yields 2 stat blocks in 65 pages, and that is correct — it is prose, with clan write-ups under headings rather than labelled fields. §6's pipeline should route books to record extraction or prose chunking based on measured label density, not attempt both everywhere.

## 8. Recommended next steps

1. ~~**Prototype on CORE Disciplines**~~ — **done, see §7a.** (PDF pp. 245–290 = printed pp. 243–288). The outline gives 13 level-3 subsections: `General Rules` + 11 Disciplines (Animalism, Auspex, Celerity, Dominate, Fortitude, Obfuscate, Potence, Presence, Protean, Blood Sorcery, Thin-Blood Alchemy) + `Rituals`. A style-based scan of that range finds **136 small-caps crimson run-in headings** — 3 belong to General Rules, so **~133 named powers, rituals and formulae**, each already carrying its `Dice Pools / Cost / System / Duration` schema. Best-understood section, richest schema, immediately useful. Target: typed JSON for every power + prose chunks for the framing lore.
2. ~~**Validate against the Errata**~~ — **done, see §7a.** All 15 entries parse; the 4 touching Disciplines are resolved and the other 11 are logged for the chapters they belong to.
3. ~~**Build the table review queue**~~ — **built; 28 candidates awaiting review.** Working through them once establishes the format.
4. ~~**Then generalise** the profiler across the remaining mechanics-tier books~~ — **done, see §7b.**
5. **Defer** Book of Nod (poetry, negligible mechanics) and the story modules until Phase 2 retrieval is proven.

## 9. Open items

- 19 of 60 PDFs still to mirror into `pdfs/` — writes to the mounted folder are slow (~1 large file per 30 s). All 8 priority mechanics books (CORE, Errata, Player's Guide, Companion, Blood Sigils, Cults, Camarilla, Anarch) are present and size-verified, so this does not block prototyping. The remainder are story modules and city books.
- City-book column layouts (Chicago, Boston, Fall of London) not yet reading-order tested. Fall of London averages 20 images/page and Under a Changing Moon 113/page — art-heavy layouts are the most likely place for column detection to break.
- Four files from non-Adobe producers need individual spot-checks.
