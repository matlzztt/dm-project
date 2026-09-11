# How this thing actually works

Written for Matheus. It assumes you can read code and follow an argument, but
not that you have met BM25 or embeddings before. Where there is jargon, the
jargon is defined once and then used.

The existing docs are written as *reasoning* — why a thing is shaped the way it
is. This one is written as *structure* — what the pieces are, what they hand
each other, and what the numbers mean. Read
[`phase-1-pdf-structure-analysis.md`](phase-1-pdf-structure-analysis.md) for the
PDF forensics, and the two phase READMEs for the arguments behind specific
decisions.

---

## 1. The shape of the whole thing

There are three transformations, and every problem in this project lives at one
of the seams between them.

```
   11 PDFs                  Phase 1                  Phase 2
  (1.5 GB, no               extraction               retrieval
   structure)     ──────>   out/*.json      ──────>  index.pkl      ──────> you
                            out/*.jsonl      │       vectors.npz
                            typed records    │       searchable
                            + prose chunks   │       documents
                                             │
                                             │       Phase 3
                                             └────>  generation     ──────> you
                                                     feeding scenes
                                                     validator
                                                     coteries
```

Phase 3 reads Phase 1's records directly rather than going through retrieval,
and that is the point: a generator needs a *field* ('this victim's Resonance is
Choleric'), not a passage that ranked highly. It adds nothing to the index.

**Phase 1 turns typography into structure.** A PDF has no idea what a heading
is. It knows that a glyph in `FuturaPT-Bold` at 14pt sits at coordinates
(72, 431). Everything Phase 1 does is infer "this is a stat block's name" from
facts like that.

**Phase 2 turns structure into answers.** It takes ~9,400 documents and, given
a question, ranks them. Three independent ranking methods run and their results
are merged.

The two phases are joined by files on disk, not by function calls. That is
deliberate — it means you can rebuild one without the other, and it means a
stale file on disk is a real failure mode (which is exactly what bit us today).

### The actual numbers, as of 2026-08-01

| | |
|---|---|
| Books extracted | 19 (3 more readable since 2026-08-12, not yet extracted) |
| Prose chunks | 9,107 |
| Stat blocks | 828 (814 clean, 14 quarantined) |
| Discipline powers | 121 typed records |
| Clans | 16 typed records |
| Predator types | 16 typed records |
| Skills | 27 typed records |
| Thin-blood Merits / Flaws | 16 typed records |
| Verified tables | 24 |
| Toolkit victims / sites | 100 / 100 typed records |
| Documents in the search index | 10,110 |
| Embedding vectors | 13,165 |

Not everything here comes from a PDF. Predator types and the
character-creation limits were **transcribed by hand**, because those pages are
prose — a paragraph and a bullet list per type — with nothing for a
style-driven extractor to key on. `out/predator_types.md`,
`out/character_creation.md`, `out/thin_blood_merits_flaws.md` and
`out/tables_verified.md` are *source*: nothing regenerates them, and they are the most trustworthy data in the project
precisely because a human checked them against the printed page.

---

## 2. Phase 1 — reading the books

### 2.1 The core problem

Open a V5 PDF and extract its text and you get a stream of glyphs with
coordinates. There is no `<h1>`. There is no "this is a field label". A page of
*Chicago by Night* is three columns of prose, a stat block, a running head, a
folio, a sidebar in a different font, and a pull quote in italic crimson — and
in the text layer they are all just runs of characters.

So the extractor has to **reconstruct structure from style plus position.** The
single most important lesson in this codebase, repeated in every README, is:

> Style alone is ambiguous across books; style plus position is not.

Font names differ per book. The same style means different things in different
books. So nothing is hardcoded per book — instead, each book gets *profiled*.

### 2.2 `v5extract.py` — the shared core

Everything imports this. If you change it, all six extraction numbers move.

#### The `Item` — the unit everything else consumes

```python
@dataclass
class Item:
    role: str          # what this text IS, structurally
    text: str          # the text itself, de-hyphenated and cleaned
    pdf_page: int      # 1-based index into the PDF
    printed_page: int  # the number printed on the page
    family: str        # 'Cormorant', 'FuturaPT', 'GillSans'
    y0: float          # top of the item on the page, in points
    y1: float          # bottom
```

A book becomes a flat list of `Item`s in reading order. Every parser downstream
is a state machine over that list.

`pdf_page` vs `printed_page` matters: PDFs include covers and front matter, so
PDF page 214 is printed page 213. The offset is detected per book
(`detect_page_offset`) by finding the page-number glyph near the top or bottom
edge and voting on the difference. Citations use `printed_page`, because that is
what you'd look up in the physical book.

#### The roles

`BookProfile.role(span)` classifies each run of text. These are the roles:

| Role | Meaning |
|---|---|
| `h_chapter` | Chapter title — biggest type, rare |
| `h_section` | Section heading |
| `h_runin` | A heading that opens a paragraph on the same line (V5 does this constantly for power names) |
| `label` | A field label: `Cost:`, `Clan:`, `Attributes:` |
| `body` | Ordinary prose |
| `italic` | In-fiction passages — reads like rules, isn't |
| `aside` / `aside_title` | Sidebar content and its title |
| `drop` | Page furniture: running heads, folios, chapter tabs |
| `bullet`, `space` | Discarded |

#### The `BookProfile` — learned per book

```python
prof = V.profile_book(doc)     # samples ~24 pages
```

It derives:

- **`body`** — the (font, size, colour) triple that accounts for the most
  characters. Everything else is measured relative to this.
- **`accent_colours`** — V5's crimson family, `#76031a`–`#830b20`.
- **`drop`** — styles that are page furniture. Detected three ways, because any
  one alone misses cases: styles that appear near a page edge often; the *same
  string* appearing at an edge across many pages (which is what a running head
  literally is); and large type repeated across a run of pages (Blood Sigils
  prints `THE SCENE` at 44pt on every page of a chapter).
- **`title_styles`** — much larger than body *and* rare. The rarity test matters
  because Cults of the Blood Gods sets whole paragraphs of flavour text in a
  display face; a genuine title style accounts for ~1% of sampled characters,
  a display face used for prose accounts for ~7%.
- **`page_offset`**, **`real_compounds`** (below).

The sampling detail worth knowing: it samples **consecutive pairs** of pages,
not a fixed stride. A stride aliases with recto/verso — Blood Sigils prints its
running head only on odd pages, and an even stride from an even start never
landed on one, so the head was never learned as furniture.

#### Reading order

`column_sorted_blocks` clusters text blocks by their left edge to recover the
column grid, then sorts by column, then vertically. Without this, a three-column
page reads as interleaved nonsense. Note the consequence: **reading order is not
raw page order**, which has caused several false "extraction failures".

#### De-hyphenation — subtler than it looks

V5's narrow columns produce ~2,800 line-break hyphens in the core book alone.
You must rejoin `Anima-\nlism` but not `self-\ncontrol`.

The decisive signal is in `collect_real_compounds`: **a justification hyphen can
only ever appear at a line end.** So any hyphenated pair seen *mid-line*
anywhere in the book is a real compound. That set is built once per book and
used by `join_lines`.

There is a second case: U+00AD, the soft hyphen. That character *is* a
discretionary line break, so its halves rejoin with **no space and no hyphen**.
Cults of the Blood Gods uses these heavily, and stripping them before joining
was what produced `Dexter ity` and `Cha risma`.

### 2.3 The parsers

Four programs consume the `Item` stream. A fifth, `parse_chargen.py`, does not
— it reads hand-transcribed markdown instead, for the reason given above.

#### `parse_disciplines.py` and `parse_clans.py` — chapter-specific

State machines over one known chapter of the core rulebook. They produce *typed*
records: a Discipline power with a cost, a system, a duration; a clan with its
three in-clan Disciplines and its Bane. These are the highest-confidence data in
the project because their structure is known in advance and verified
exhaustively (171/171 clan fragments traced to their printed page).

#### `extract_statblocks.py` — generic, book-agnostic

This is the one I spent today rewriting, so it gets more space.

It finds stat blocks *anywhere* in *any* book by looking for **clusters of known
field labels**. Two vocabularies:

```python
POWER_FIELDS = {"cost": ..., "system": ..., "duration": ..., "dice pool": ...}
NPC_FIELDS   = {"clan": ..., "sire": ..., "attributes": ..., "disciplines": ...}
```

The rules:

- `MIN_FIELDS = 2` — a cluster needs at least two recognised labels. This is
  what makes it safe. V5 is full of colon-led lines that aren't fields
  (`Zhang: ...` dialogue, running heads, TOC entries) and none of them cluster.
- `MAX_GAP = 3` — three consecutive unrecognised items close the cluster.
- Classification: whichever vocabulary contributed more labels wins, so a
  cluster is a `power`, an `npc`, or an `outcome_table`.

**Naming a block** is the hard part, and the source of most historical bugs. The
block's name is a heading that precedes it, but:

- V5 divides write-ups with all-caps markers (`MORTAL DAYS: SELFIES AND
  BRUNCH`), so the nearest heading is often a divider, not a name.
- Pull-quote attributions (`— Honor Mercer, bemoaning her fate`) arrive in a
  heading role.
- Some books set power names in a secondary font with no bold and no colour, so
  `role()` calls them `body` — hence `namelike()`, which recognises a name in
  body clothing by family, length, capitalisation and word count.
- **Reach is bounded to 4 pages.** Without a bound, the nearest heading at *any*
  distance wins: all ten Oblivion powers in Chicago by Night were named after a
  loresheet six pages earlier. The bound is measured, not guessed — 78% of
  blocks are named from their own page, 97.5% within two, and the furthest
  genuine case is four. A bound of one page would cost 87 correctly-named
  blocks.

**Field continuation** — `continues()`. A value can wrap across a column break,
so a body item following a label *might* extend it. But so does the write-up
after the block, and for a long time nothing separated the two: 86 of 679 blocks
had a field full of foreign prose. The current rule requires positive evidence:

```
prose fields (System:, Process:)  → always continue (they run to paragraphs)
value ends in . ! ? " ”           → never continue
value ends in , ; : - — or a
  dangling word (of, and, or)     → continue, any length
continuation starts lowercase     → continue if short, or if it keeps counting
                                    (an enumerated field continues as more
                                     enumeration; prose carries no ratings)
otherwise                         → do not continue
```

That last clause exists because two cases are identical at the join:
`Persuasion (Lovebomb` + `ing) 5, Subterfuge 3;` (a real Skills list broken
mid-word, 119 characters) versus `Clan: Lasombra` + `ed in history books as one
of the most...` (a stranded suffix at the head of a lore paragraph).

**The quality gate.** A flagged block is **excluded from the Phase 2 index** —
quarantine means not shipped as fact. Current checks:

- no name found
- a name shared by more than two blocks (uniqueness beats plausibility — a real
  name identifies one thing; a shared one means the parser fell back on
  something generic)
- a name that is too long, ends like a sentence, or looks like stat data
- more than 40% of fields empty
- `missing_attributes()` — an `Attributes:` line must name all nine Attributes

That last one replaced a check that tested a value's final word against
*English* word frequency, looking for mid-word cuts. It fired 17 times and was
wrong 17 times, because V5's vocabulary is proper nouns English does not
contain: `Sire: Lodin`, `Clan: Banu Haqim`. A check that has never once been
right is not a gate — it is a filter deleting good records.

#### `chunk_book.py` — whole-book prose

Walks an entire book and emits heading-bounded chunks of at most 2,400
characters, tagged `prose`, `flavour` (in-fiction italic) or `sidebar`. This is
what covers the ~95% of each book that isn't a stat block. 9,107 chunks.

### 2.4 The record schemas

**Stat block** (`out/<book>.statblocks.json`):

```json
{
  "id": "chicago-by-night.npc.kevin-jackson.p213",
  "book": "Chicago by Night",
  "kind": "npc",
  "name": "KEVIN JACKSON",
  "chapter": "The Ventrue",
  "section": null,
  "level": null,
  "printed_page": 213,
  "pdf_page": 214,
  "fields": { "clan": "Ventrue", "sire": "Lodin", "attributes": "..." },
  "field_count": 12,
  "needs_review": false,
  "review_reasons": []
}
```

**Prose chunk** (`out/<book>.chunks.jsonl`, one JSON object per line):

```json
{
  "id": "chicago-by-night.the-ventrue.p209.412",
  "book": "Chicago by Night",
  "chapter": "The Ventrue",
  "section": null,
  "subsection": "Prince Jackson",
  "kind": "prose",
  "printed_page": 209,
  "printed_page_end": 210,
  "text": "..."
}
```

`printed_page_end` exists because a heading-bounded chunk can span pages, and a
citation needs the span.

### 2.5 `resolve_xrefs.py`

V5 cites itself constantly — `(see Blood Potency, p. 215)`, `(Vampire: The
Masquerade, p. 298)`. This turns those into links between records, using the
per-book page offset. 92 references, 92 resolved, 40 pointing at another book.

The important design note: the fallback is **bounded**. An earlier version took
the nearest record at any distance and reported 100% resolution, which was
meaningless — `p. 219` "resolved" to a table on `p. 216`. Bounding it to a
two-page span gave a real 66% at the time.

---

## 3. Phase 2 — finding things

Everything Phase 1 produced is loaded into one flat list of documents
(`v5index.load_docs`). A document is:

```python
{"id", "book", "kind", "name", "breadcrumb", "page", "page_end",
 "text", "fields"}
```

Note that a stat block's `text` is its fields joined together — which is why
removing prose from a field directly shrinks what it can match on.

Then three independent ranking methods run, and their results are fused.

### 3.1 Pass one: BM25 (keyword)

BM25 is the standard "bag of words" ranking function. It scores a document for a
query term using three ideas:

**Term frequency, with diminishing returns.** A document mentioning "frenzy" ten
times is more relevant than one mentioning it twice — but not five times more.
`K1 = 1.5` controls how fast the curve flattens.

**Inverse document frequency (IDF).** A term in few documents is more
informative than one in many. "Vampire" is in everything and tells you nothing;
"prestation" is in 8 documents and tells you a great deal.

```python
idf = log(1 + (N - df + 0.5) / (df + 0.5))
```

where `N` is the corpus size and `df` is how many documents contain the term.

**Length normalisation.** A 2,400-character chunk will naturally contain more
words than a 40-character stat block field, so raw counts favour long documents.
`B = 0.75` controls how hard that's corrected.

Put together, for each query term:

```python
score += weight * idf * (tf * (K1 + 1)) /
         (tf + K1 * (1 - B + B * (doclen / avg_doclen)))
```

**This project runs that formula five times over different fields**, with
different weights, and sums them:

| Pass | Weight | Why |
|---|---|---|
| body text | 1.0 | baseline |
| name + breadcrumb | 3.0 | a rules lookup is usually a lookup *by name* |
| stat block fields | 1.6 | field values are dense and specific |
| bigrams (adjacent word pairs) | 3.5 | V5's vocabulary is two-word terms |
| 4-character heading prefixes | 2.0 | `rouse` and `rousing` share `rous` |

The bigram pass is worth dwelling on. "What does a Rouse Check do" returned an
unrelated sidebar called *The OK Check In*, because `rouse` appears in nearly
every Discipline power and `check` is everywhere — individually they carry
almost no IDF. Indexing the *pair* `rouse_check` makes it precise.

Tokenisation strips a trailing `s` only. An earlier version also stripped `es`,
which turned `rouse` into `rou` while `rouses` became `rouse` — so the single
most common mechanic in V5 could not be found by name.

### 3.2 Pass two: embeddings (meaning)

This is the part you asked about specifically, so here it is from the beginning.

#### What a vector actually is

A neural network reads a piece of text and outputs a list of numbers — here,
384 of them. That list is the text's *position* in a 384-dimensional space. The
network was trained so that **texts meaning similar things land near each
other**, regardless of shared vocabulary.

So "how do I calm down a vampire who is frenzying" and a page about *Quell the
Beast* end up close together, even though they share no words at all. That is
the entire point: BM25 physically cannot retrieve a document with zero matching
terms — its score is exactly zero.

#### Measuring "near"

**Cosine similarity** — the cosine of the angle between two vectors. It ignores
magnitude and measures only direction, which is what you want: a long document
and a short query about the same thing should count as similar.

Since the vectors here are pre-normalised to length 1, the cosine is just the
dot product, which is why scoring the whole corpus is one matrix multiply:

```python
sims = self.vectors @ q          # 13,165 × 384  ·  384  →  13,165 scores
```

That runs in milliseconds. The slow part is encoding, which happens once.

#### The model: `bge-small-en-v1.5`

384 dimensions, ~33M parameters, runs on CPU. Two details matter:

**It is asymmetric.** Passages are embedded bare, but queries must be prefixed:

```python
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
```

Omitting this doesn't crash — it just quietly retrieves worse. Exactly the kind
of bug this project is built to avoid.

**It has a 512-token limit** (~2,000 characters), and about a sixth of the
corpus is longer, because a prose chunk runs as long as its section does.
Truncating would silently drop the tail of precisely the long rules sections
most worth retrieving. So each document is split into **overlapping windows** of
1,800 characters with 250 characters of overlap (so a sentence spanning a
boundary survives whole in one of them), every window is embedded, and a
document scores as its **best** window:

```python
np.maximum.at(out, self.owner, sims)   # owner maps window → document
```

Hence **13,165 vectors for 10,110 documents**: 3,046 documents need more than
one window, for 3,055 extra vectors. (These were 11,654 and 8,920 before the
two books added on 2026-08-12; the re-encode ran the same day, so the file on
disk matches the corpus fingerprint.)

#### The fingerprint

Vectors and the lexical index are built from the same `load_docs` output. If the
corpus changes and only one is rebuilt, the vectors would score the *wrong
documents* — and nothing would look broken, because the ids still resolve. So
the vector file stores a hash of the corpus:

```python
h.update(d["id"]); h.update(str(len(d["text"])))   # for every document
```

On load, mismatch raises. That is why every corpus change costs a 15-minute
re-encode. (Today's filename fix did *not* change document order or content, so
the fingerprint was identical and no re-encode was needed — checked rather than
assumed.)

### 3.3 Pass three: definitions

BM25 and embeddings share a blind spot, and it took a while to see it. "What is
a Rouse Check" — `Rouse Check` appears in 416 documents. Term frequency can't
separate the one page that *defines* it from the hundreds that *use* it. And
embeddings fail identically: they rank powers whose **Cost** is "One Rouse
Check" above the page defining the mechanic.

That's not a tuning miss. **Both are similarity measures, and a page that uses a
term genuinely is similar to a question about it.** Neither has any notion of
"this one is the definition". So the notion has to be supplied:

**Heading centrality** — a definition sits under a heading that *is* the term,
not one that merely contains it. Scored as Jaccard overlap:

```
|heading ∩ term| / |heading ∪ term|
```

`Touchstones` vs the term {touch} scores 1.0. `Stains from Touchstone Actions`
scores 0.25. Counting shared tokens instead would rank them equally — which was
the original bug.

**Definitional phrasing** — rulebooks introduce terms in a small number of
grammatical frames: "Willpower measures...", "To make a Rouse Check, the player
rolls a single die." That second frame is load-bearing: `Rouse Check` has no
heading anywhere in the corpus (it's defined under *Rousing the Blood*), so
centrality alone can never find it.

The pass only fires on queries of **≤3 content words**, because past that the
query is describing a situation, not naming a term. Without that bound it fired
on everything and cut held-out paraphrase hit@3 from 33% to 11%.

`CORE_BOOK_BONUS = 0.5` is a small tie-break toward the core rulebook, on the
principle that a game line defines its vocabulary once and its supplements
assume it. It is deliberately small: plenty of terms (Lasombra, the Beckoning,
the Rack) are defined *only* in supplements and must still win outright there.

### 3.4 Fusion — and why the obvious approach fails

Three passes produce three ranked lists. Combining them is where the biggest
single retrieval win came from, and it is not intuitive.

**Blending the scores does not work.** BM25 is unbounded and query-dependent;
cosines are squeezed into roughly [0.30, 0.79] where even an unrelated document
scores 0.5. The obvious fix — normalise each side against its own maximum — also
fails, because BM25's top scores are *densely packed*: dividing by the maximum
leaves a crowd of loosely-related documents at 0.7–1.0, which outvotes a genuine
semantic hit at 0.88.

Concretely: on "does the blood taste different depending on the person's mood",
the embedding pass ranked *Resonance* second. The blend threw it away in favour
of a power called *A Taste for Blood*, which scored 1.0 on the word "taste".

**Reciprocal Rank Fusion** sidesteps calibration entirely by discarding the
scores and using only the *ordering*:

```python
combined[doc] = Σ  weight / (RRF_K + rank_in_that_pass)
```

with `RRF_K = 60`, the standard constant. A document ranked 1st contributes
1/61; ranked 10th, 1/70. No pass's scale can dominate because no pass's scale is
used at all.

That change tripled held-out paraphrase hit@3 (11% → 33%) **on identical
embeddings**. The lesson recorded in `CLAUDE.md` is the general one: before
concluding a signal is weak, check that the thing consuming it isn't throwing it
away.

### 3.5 Confidence

Reported as a band (`low` / `moderate` / `high`) from the best cosine in the
corpus. It cannot come from the fused score — RRF uses only ordering, so the top
result scores ~0.035 whether the answer exists or not.

It is a weak signal and is labelled as such. Measured on 60 answerable questions
against 8 confirmed-absent ones, the ranges *overlap*: absent questions reached
0.704, answerable ones dropped to 0.620. So it separates clearly-missing from
clearly-present and is close to useless in between. A hard threshold at 0.62
would refuse real questions while still admitting half the absent ones.

---

## 4. The interfaces

**`ask.py`** — command line. `python3 ask.py "how does hunger frenzy work"`.
Shows which passes found each result (`kw #1, sem #10, def #1`), because that is
more useful than the fused number: "keyword only" is a standing hint that a
match may be vocabulary coincidence.

**`mcp_server.py`** — the MCP endpoint. MCP (Model Context Protocol) is a
JSON-RPC protocol over stdin/stdout that lets a model call your tools. Three
tools: `search_rules`, `get_clan`, `coverage`.

Three things about it are non-negotiable:

1. **Nothing may print to stdout.** MCP frames JSON-RPC there and one stray line
   kills the session. `sentence-transformers` and `huggingface_hub` log to
   stdout via rich by default, so the environment variables and stderr rebinding
   at the top of that file must stay *above* the imports.
2. **Coverage is declared, not implied.** A search always returns its nearest
   matches, so an unanswerable question produces confident-looking output.
   `coverage()` exists to be called, and the limitation is repeated in every
   tool description because tool descriptions are what a model actually reads.
3. **It caches the index at startup and never reloads.** Rebuild the corpus and
   a running server keeps answering from the old one. Restart it.

**Registration.** One place only: `%APPDATA%\Claude\claude_desktop_config.json`,
with absolute paths. The repo also carried a `.mcp.json` for Claude Code, but it
was deleted on 2026-09-11. Claude Code now runs inside the desktop app and reads
the same config, so the two registrations started two servers in one session,
each loading its own copy of the index.

---

## 4.5 Phase 3 — generating things

Four files, and one design constraint that explains all of them.

**Retrieval can be wrong and you find out in five seconds** — the citation is
right there, you open the book, the miss is obvious. **Generation is wrong
silently.** A stat block this repo prints carries no page number by nature, and
it looks exactly as authoritative as one printed in *Chicago by Night*. So the
rule is: anything mechanical is traceable to a printed rule, and anything
invented is visibly invented.

`v5data.py` is the seam that enforces it. Every mechanic is *read* — the
Resonance-to-Discipline map and the random temperament table from
`tables_verified.json`, the clan Disciplines, predator types, creation limits,
victims and sites from the Phase 1 record files. It raises `MissingData` rather
than defaulting, because a generator running on half the clans still produces
confident-looking characters.

Rules that are prose have no table to read, so they are stated in a sentence
*with the phrase they paraphrase*, and `check_sources()` fails if that phrase
is no longer on the page cited. That converts a hardcoded rule from an
assertion into a check.

| File | What it does |
|---|---|
| `feeding_scene.py` | draws a Toolkit victim and site, rolls temperament on a printed table and says which one, prices the drink |
| `validate_character.py` | legality as `error` (a printed rule contradicted) or `note` (legal, worth knowing); 563 published NPCs are the test set |
| `coterie.py` | a street crew built to the creation limits, each member validated as it is built |

The interesting property is that the validator and the generator check each
other. `coterie.py --check 500` generates five hundred characters and validates
every one; its first run reported 61 errors, which were two real bugs — one in
each file. And `validate_character.py --self-test` runs eleven characters that
are each illegal in exactly one way, so a zero-error report means the error
paths are live rather than merely quiet.

---

## 5. Measurement

`evaluate.py` holds **68 questions in four sets**, and the separation is the
whole point.

| Set | n | Status |
|---|---|---|
| TUNING | 20 | Four boosts were chosen by watching these. Optimistic; not evidence. |
| HELD OUT | 30 | Spent developing the definitions pass. |
| HELD OUT 2 | 10 | Spent on `CORE_BOOK_BONUS`. |
| HELD OUT 3 | 8 | The falsifier. |

**hit@1** = the right answer was the top result. **hit@3** = it was in the top
three.

Two disciplines make these numbers mean something:

**A metric you tuned against is not evidence.** Adding the semantic pass moved
paraphrase hit@3 from 40% to 80% on the tuning set — and from 11% to 33% on
questions written afterwards. Both are real; only the second is a measurement.

**A falsifier needs headroom.** HELD OUT 3 exists because every other definition
question expects a core-rulebook answer, so a rule preferring the core book
*could not fail* against them. Its eight questions name things only supplements
define, so an over-aggressive core preference breaks them visibly. But note: it
first read 25%, and "CORE_BOOK_BONUS didn't harm it" was recorded as evidence.
It wasn't — a set near zero has nowhere left to fall. The 25% turned out to be a
bug in the *expectations*, and only once it genuinely sat at 100% did
"unchanged" carry information.

Current honest numbers (held out, all three passes on):

| | hit@1 | hit@3 |
|---|---|---|
| keyword lookups | 100% | 100% |
| definitions (core terms) | 70% | 100% |
| definitions (supplement-only terms) | 100% | 100% |
| **paraphrased questions** | **0%** | **11%** |

Paraphrase is the one real weakness, and the diagnosis is specific: held-out
paraphrase **recall** is 33% at both @20 and @50. Six of nine answers are never
retrieved at all, so reranking the top 20 cannot reach them. The constraint is
recall, not ranking — which is why the parked experiment is a larger embedding
model rather than a cross-encoder.

---

## 6. Rebuilding, in order

```bash
cd phase-1-extraction
python3 parse_disciplines.py      # ~2s
python3 parse_clans.py            # ~8s
python3 apply_errata.py
python3 extract_statblocks.py     # ~90s, all 11 books
python3 chunk_book.py             # ~30s, all 21 books
python3 build_tables.py
python3 parse_chargen.py          # predator types + creation limits
python3 parse_toolkit.py          # ~8s, Toolkit victims and sites
python3 resolve_xrefs.py

cd ../phase-2-queries
python3 v5index.py                # ~3s
python3 semantic.py               # ~15 min — only if the corpus changed
python3 evaluate.py --ablate
```

Two failure modes to know:

**A corpus change invalidates the vectors.** `semantic.py` refuses to load a
stale set. Intended — but it means `v5index.load()` *raises*, so the MCP server
won't start and simply vanishes from the client's tool list.

**`torch` needs ~1 GB of commit to load.** On this 7.8 GB machine with a game
running, it doesn't get it: the build dies with `WinError 1455` before the first
batch, and `ask.py` fails the same way. Check free memory first.
