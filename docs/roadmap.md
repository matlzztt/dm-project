# Roadmap and current state

**Last updated 2026-08-13 — the board is cancelled and the table is the
priority.** `docs/phase-4-dashboard.md` is deleted; no code was ever written
for it. Matheus's call: *"estaremos jogando fora tempo e dinheiro em algo
secundário. montar a mesa vem primeiro."* The tool (phases 1–3) is finished and
verified; the chronicle is the live work. Everything below still stands
numerically — no corpus change, so every count holds.

*Previously, 2026-08-12: Phase 4 specified. Earlier the same day: HELD OUT 5
written, frozen and measured — twelve supplement paraphrase questions, 0% hit@1 / 25% recall@20,
flat across every pass; and before that, the two recovered books entered the
corpus, the re-encode ran, and bge-base was run to completion and rejected.*

**Before that, 2026-08-11** (Session 0 reorganised into one subject per folder,
and `people/` and `places/` written out from the relationship files — no code
or corpus change, so every number below still stands. Before that, 2026-08-01:
the batched chunker work — index pages, the inline-italic split, and
cast-based mortal placement, one re-encode for all three; then §3 and §4
reconciled against `git log`, which is where the drift showed).
This is the "where are we and what is next" document. `CLAUDE.md` is
the standing guide to working on the repo; this file is the part that changes.

> **2026-08-18 — the chronicle's folders are being restructured, and that plan
> lives in [`restructure.md`](restructure.md), not here.** Batch 0 landed the
> same day: `chronicle/MESA.md` was merged into `chronicle/dossier.md`, which is
> now the single derived sheet — what is live now, what is playable now, what is
> armed and waiting, and the tables. That plan also rewrites **this** file
> (batch 6): §3 *The road ahead* still plans work on a frozen tool, and the
> roadmap should be chronicle-first.
A fresh instance should read `CLAUDE.md` first, then this.

Four parts: the state right now, what the tool can and cannot do, the setting
dossier for the chronicle being run, and the sequenced plan with the work split
between us.

---

## 0. State right now

**Everything is built and consistent.** The corpus gained two books on
2026-08-12 (The Fall of London, In Memoriam) and the re-encode ran the same day:
the index holds 10,110 documents with fingerprint `12599e2470080acb`, and
`vectors.baai-bge-small-en-v1-5.npz` carries 13,165 vectors under that same
fingerprint. `v5index.load()` loads without complaint and the MCP server starts.

*(This section said the opposite until 2026-08-12 — "the vectors are stale and
the next thing to run is the encode" — which was true when written and stopped
being true one commit later, in `bf74f31`, whose subject line is "Re-encode on
the 21-book corpus". Exactly the failure `CLAUDE.md`'s last section is about.)*

**Phase 3 is four generators.** Feeding scenes, the legality validator, the
street coterie and the district builder. All of Phase 1's typed records feed
them and none of them writes to the corpus.

| | |
|---|---|
| Indexed documents | 10,110 |
| Vectors | 13,165 (`vectors.baai-bge-small-en-v1-5.npz`) |
| Prose chunks | 9,107, containing zero unmappable characters |
| Toolkit victims / sites | 100 / 100 typed records, 0 problems |
| Skills / thin-blood traits | 27 / 16, cross-checked against p.62 |
| Generated characters validated | 1,200 across three kinds, 0 errors, on 11 error checks shown to fire |

**The last corpus change was 2026-08-12: two of the three recovered books.**
The Fall of London (634 chunks, 77 stat blocks) and In Memoriam (421 chunks, 60
blocks) were added; both keep ~95% of their own text layer, in line with every
other book. **Boston by Night was deliberately left out** — it keeps only 60.1%
(76,250 of 126,907 characters) because it has no PDF outline at all and sets
body text in three different faces, one of them a whole-page italic. Shipping it
would make `coverage()` declare a book covered while two fifths of it is
missing. The fix is a profiler change and is its own piece of work.

Before that, 2026-08-01: the batched chunker work. Three things landed together,
because each one alone would have cost a ~16-minute re-encode:

- **The Player's Guide index is gone**, and with it the corpus's last 10,714
  U+FFFD. The rule is per page — a page more than 20% unmappable carries no
  readable text — not per chunk, because the index starts mid-page and a
  chunk-level rule would have deleted a Homuncular Servant stat block along
  with it. The **core rulebook had the same defect**, never noticed because its
  dot leaders map cleanly.
- **The `85 Stadium` chunk defect is fixed, and it was never one entry.** Inline
  italic emphasis was being read as block flavour, splitting the buffer and
  dropping whatever fell under 120 characters — **1,756 times across 19 books**.
  `parse_toolkit`'s `chunk_disagreements` went 1 → 0, which is an independent
  code path confirming it.
- **Mortals are placed by a site's printed supporting cast**, falling back to
  Resonance. See §2 for the honest result: better links, *not* less clumping.

The ledger — 8,592 → 8,052 chunks, and three separately measured quantities
rather than one net figure:

| | |
|---|---|
| Text the old chunker never emitted, now recovered | **44,423 chars** in 1,292 paragraphs |
| Index furniture removed (intended) | 23,455 chars in 118 paragraphs |
| Prose lost as short tails under `MIN_CHUNK_CHARS` | 2,183 chars in 17 paragraphs |

The last row is the cost, and it is 0.02% of the corpus: merging shifts where
`split_paragraphs` divides, so an occasional tail now falls under 120
characters and is dropped. That is pre-existing behaviour the merge exposed
rather than introduced, and it was judged worth 44,423 characters of recovery.

One near-miss is worth carrying forward. Letting buffers run longer made them
open earlier, and a chunk takes its chapter from its *first* item — so four
pages of Chicago Folios fiction inherited `Table of Contents` and were silently
discarded by `SKIP_CHAPTERS`. **The counts could not see it**: a merge is
supposed to reduce the chunk count. Only diffing the text found it. Chunks now
flush at an outline chapter boundary.

**Check the fingerprint, not the count, after touching anything Phase 1
writes.** The precedent: adding the 27 Skill names to `character_creation.json`
changed one document's text while leaving the count identical, and the
fingerprint was the only thing that noticed.

**Both transcriptions are parsed** (2026-08-01): 27 Skills and 16 thin-blood
Merits and Flaws, cross-checked against the Player's Guide p.62 summary sheet
and against the printed page for two dot descriptions the transcription had
lost. `coterie.py` and `neighbourhood.py` now produce complete character
sheets.

`vectors.npz` sits beside the live file and is **dead** — it predates the
model-name-in-filename change and was built from an old corpus. `semantic.py`
tries the model-named file first and only falls back to the legacy name, so
nothing loads it. Safe to delete; kept because deleting someone's 17 MB build
is their call.

### The parked experiment — run and rejected, 2026-08-12

An embedding upgrade (bge-small → **bge-base**) was attempted twice, killed at
16% both times, and then finally run to completion on 2026-08-12: 13,165 vectors
× 768 dims in **2,920s — 49 minutes, not the 2h15m estimated below.**

**It is not adopted.** `recall@20` is identical to bge-small on every set and
every group — 100% on the keyword and definition groups, 80% / 33% / 25% on the
three paraphrase sets — so it retrieves *nothing* the smaller model missed. It
does reorder: tuning paraphrase 20→40% hit@1, HELD OUT 2 definition 60→70%,
while tuning keyword hit@1 got worse at 93→80%. But the paraphrase gain is on
the **fitted** set, and on the two paraphrase sets nothing has been tuned
against — HELD OUT and HELD OUT 4 — the two models are bit-identical.

That is the case this experiment was defined in advance to reject, and the
definition is why the result is trustworthy rather than negotiable.

**What it rules out is the valuable part.** The premise was that the answers are
in the corpus and the encoder is too weak to reach them. Tripling the parameters
reached zero of them, so encoder capacity is not the constraint. Look at
representation instead: chunk granularity, the 3,055 windows that spill past the
token limit, or a real mismatch between how a rule is written and how it is
asked about. A cross-encoder rerank stays ruled out for the original reason — it
cannot reach what retrieval never returns.

`vectors.baai-bge-base-en-v1-5.npz` (37.5 MB) is kept rather than deleted:
re-encoding to re-check costs 49 minutes and the disk is cheap. `MODEL_NAME`
stays `bge-small-en-v1.5`. Full table in `phase-2-queries/README.md`.

The original framing, kept because the reasoning still holds:

The bet: paraphrase is the one real weakness, and a larger encoder is the
standard fix. It is unproven and may buy nothing. The cost is ~2h15m of wall
clock — roughly 9× bge-small, more than the 3× parameter ratio suggests, and
that is genuine CPU cost rather than contention.

```bash
cd phase-2-queries
V5_EMBED_MODEL=BAAI/bge-base-en-v1.5 PYTHONUNBUFFERED=1 python3 semantic.py > embed_base.log 2>&1
python3 compare_models.py     # once vectors.baai-bge-base-en-v1-5.npz exists
```

**Judge it on `recall@20`, not `hit@3`.** The reason a bigger encoder was chosen
over a cross-encoder rerank is a specific measurement: held-out paraphrase
recall is 56% at *both* @20 and @50. Four of nine answers are never retrieved at
all, though all four are in the corpus, so reranking the top 20 cannot reach
them. **A model that lifts hit@3 while leaving recall@20 at 56% has reordered
rather than retrieved.** Say that plainly rather than quoting the flattering
number.

Keep it only if recall@20 improves. If it does, set `MODEL_NAME` in
`semantic.py`, re-run `evaluate.py --ablate`, confirm nothing regressed. If it
does not, delete the vector file and record the negative in
`phase-2-queries/README.md`. This repo keeps measured negatives.

**It is also blocked on the paraphrase questions** (§3, "the main blockage"),
because there is no untainted question set left to judge it against.

---

## 0.1 The chronicle this is aimed at

Street level, industrial projects, characters who are confused and possibly
unsired, thin-bloods and neonates with no known connection to Camarilla or
Anarchs — ideally not knowing either exists. *The Wire*: the system is an
impersonal meat-grinder, everyone is replaceable, every piece is connected, and
you are the pawn.

That brief is genuinely useful for planning, because it says what we **don't**
need. No elders, no sect politics, no high-Blood-Potency antagonists, no
Discipline levels above 3. It moves the whole Phase 3 priority order.

---

## 1. What the tool can and cannot do, honestly

### It can

| Task | Measured |
|---|---|
| Look up a V5 term **by name** | 100% hit@1, 100% hit@3 |
| Define a term from a supplement (Lasombra, the Beckoning, the Rack) | 100% hit@1 |
| Define a core-rulebook term | 60% hit@1, 100% hit@3 |
| Give an exact citation — book and printed page | verified against the pages |
| `get_clan` for all 16 clans — in-clan Disciplines and Bane | exact lookup, no ranking |
| Look up any of the 16 predator types | typed records, `kind="predator_type"` |
| Filter by content kind (`npc`, `power`, `table`, `prose`, `sidebar`) or book | — |
| State what it does **not** cover | `coverage()` |

The citations are the point. Extraction is verified against the printed pages —
685 stat block names checked, 171/171 clan fragments traced, 92/92
cross-references resolved. When it says *Chicago by Night, p.347*, that is
where the thing is.

### It cannot

**Answer a question phrased in your own words — unless the caller helps.**
This was the one real weakness and it is now a *conditional* one. Asked bare,
"how do I stop someone remembering me" still usually fails where `Cloud Memory`
succeeds: 0-8% hit@1 on the paraphrase sets, with recall@20 at 25%.

**Add one rephrasing in V5's vocabulary and recall@20 goes to 83%** on both
unspent sets (`rewrite_probe.py`, 2026-08-12), which is why `search_rules` now
takes a `rephrasings` argument and its docstring tells the caller to use it.
The live example: *"can I make someone forget they saw me"* returns three
Gehenna War and Camarilla loresheets on its own, and returns Implant
Suggestion, Guided Memory and **Cloud Memory (core p.256)** when the caller
adds "Dominate Cloud Memory erasing a mortal memory".

So the honest statement of the weakness is now: **the tool cannot bridge the
gap between a player's words and the book's, and the caller can.**

**Cover three books.** Boston by Night, The Fall of London and In Memoriam are
not in the corpus. Their PDFs are readable again as of 2026-08-12; the
extraction run has not happened yet.

**Tell "mentions" from "defines" perfectly.** A page that uses a term genuinely
resembles a question about it. That is what the definitions pass is for, and it
gets core terms right 70% of the time at rank 1.

**Know your chronicle.** It has no memory of your setting, your table, or last
week.

### How to phrase a query so it works

- **Use V5 nouns.** `predator type`, `Blood Potency`, `Thin-Blood Alchemy`,
  `Rouse Check`. Two-word V5 terms are indexed as pairs and are precise.
- **Check the `book` on every result.** A term with equally-titled sections in
  several books can return the wrong book's. This is a known failure: "who is
  the prince of chicago" returns Milwaukee's prince from *Let the Streets Run
  Red* at **high** confidence.
- **`found_by: ["keyword"]` alone is a warning.** It means only the lexical
  pass found it, which is often vocabulary coincidence.
- **Treat `confidence` as weak.** Measured, the bands overlap: absent questions
  reached 0.704 and answerable ones dropped to 0.620. It separates
  clearly-missing from clearly-present and is close to useless in between.

---

## 2. Session 0

**The district is built:** [`chronicle/`](../chronicle/README.md), one
subject per folder as of 2026-08-11 (it was a handful of flat files before
that — see that folder's README for the map). Six places, sixteen mortals, two
Kindred, and a fifteen-link chain of dependency, generated with
`neighbourhood.py --mortals 16 --kindred 2 --places 6 --seed 21` and then
arranged for play. Printed content and invented content are separated
throughout, and every person and place carries its Toolkit page.

**The people and the places are now written, not tabulated** (2026-08-11).
`chronicle/people/` and `chronicle/places/` used to be a table row per mortal
and three paragraphs per site. Each of the sixteen mortals, both Kindred and
all six places now carries a full entry: the printed line and want, which
Disciplines that blood empowers *(core p.227)*, an invented paragraph on how
they behave in a scene, and a one-line pointer into the chain.

`chronicle/relations/` was the only source, and the rule was that
**nothing in `people/` or `places/` may add a person, a link or a motive** —
descriptions say how somebody comes across, the relationship files say what
they do, and each entry points at a link number rather than restating it. So
there is still one copy of the machine. Writing it out did surface one real
inconsistency: the table in `relationships/map.md` numbers its rungs one off
from `the-machine.md` (it counts Paul → the shark and excludes Rick → Hoffer).
Both are internally consistent, so the fix was a note saying which column uses
which numbering, not a renumbering.

Two judgements in it that the generator could not make are recorded in its own
provenance section: the mortals were redistributed by each site's *printed
supporting cast* rather than by Resonance (Resonance alone put eleven of
sixteen in one room), and both Kindred were moved off the tattoo parlour
because Grim Reapers seek hospices and shelters (PG p.107), which the generator
cannot see.

**The first of those is now in the generator, and it did less than hoped**
(2026-08-01). `place_mortals` prefers a site whose printed supporting cast names
the victim's trade — a bartender in a bar whose cast says `bartender` — and
falls back to Resonance. The link is genuinely better where it fires, but it
fires for only ~9% of placements, because a district draws six sites from a
hundred and most pairs do not name each other. Over 400 districts at the
Kettle's size, mean occupancy of the fullest site moved 4.90 → 4.87. On the
Kettle's own seed it went from eleven of sixteen in one room to ten, using five
of six places instead of four.

So **the clumping is not fixed**, and its cause is elsewhere: when only one
drawn site carries a given Resonance, every mortal with that Resonance must go
there and the least-crowded tiebreak has nothing to choose between. What did
change is the reporting. The old line read `16/16 grounded`, which was true
per-item and worthless in aggregate — four humours over a hundred victims makes
a match nearly free. The output now separates the four bases and prints how
full the busiest place is:

```
Mortals placed: 1 by printed supporting cast with Resonance agreeing,
1 by supporting cast alone, 14 by Resonance alone, 0 arbitrarily (of 16).
Spread across 5/6 places; fullest holds 10.
```

Capping occupancy would fix the clumping by trading a printed link for an
arbitrary one. That is a judgement about what the generator should value, so it
is **yours to make** rather than something to slip in.

### What is already in the corpus for this setting

All of this is extracted, indexed and page-verified. Check the page in the book
before you use it; the citation is exact, the relevance is your call.

### The single best resource: the Storyteller's Toolkit

**226 indexed entries, printed pp.3–40.** It is a random-mortal generator in
book form. Each entry is:

```
names        : Damian del Arroz, Rhonda Wallace
who they are : Some people call stripping sex work, but it's just show biz
               except better paid in general
what they want: Something long-term, maybe romantic but maybe professional
resonance    : Sanguine (still got their looks and get good tips from regulars)
```

That is a feeding scene with a mechanical hook attached, ready to use. It also
carries locations — `35 Drug Lab` (p.27), `46 Homeless Shelter` (p.28),
`33 Escort` (p.13), `69 Sanitation Worker` (pp.17–18), `22 Construction Worker`
(p.11). For a chronicle about who you eat and where, this is the spine.

Query it with `search_rules(..., book="Toolkit")` — or, better, draw from it:
`parse_toolkit.py` now turns those pages into **100 victim and 100 site typed
records**, and `phase-3-generators/feeding_scene.py` deals one of each with the
Resonance, the temperament roll, the Disciplines that blood empowers and what a
drink slakes. The remaining 26 indexed entries are the chapter introductions and
the omens table at pp.38–39.

### A street crew, already statted

**"Son's Coterie", Chicago by Night pp.347–348.** Four low-Blood-Potency
Kindred with street names: `ZION "SNOWMAN" MIDDLETON` (Gangrel),
`SYDNEY "ONE-ROUND" MIDDLETON` (Brujah), `ELIJAH "BAGGIE" FRANKLIN` (Gangrel),
`MAKAYLA "MALORT" ELLERY` (Nosferatu). Blood Potency 1 across the board. Rename
them and they are your rival crew.

### A whole black-market economy

**Blood Sigils pp.18–30** is the closest thing V5 has to a *Wire* supply chain,
and it is all reusable templates rather than named characters:

| Template | Page |
|---|---|
| Jobber, Patsy | p.18 |
| Fritae, Crafty Blood Forger | p.22 |
| Cellar Rat | p.25 |
| Tout, Thin-Blood Alchemist Tattooist | p.29 |
| Vitae-Dealing Ghoul, Vitae-Dealing Vampire | p.30 |

Vitae as a product, with dealers, forgers, runners and addicts. Drop it into the
projects and the meat-grinder builds itself.

### Mortal antagonists

**Chicago by Night pp.344–348, "Antagonist Stats"**: `MOHAWK PUNKS`,
`SECURITY GUARDS`, `JOE Q. AVERAGE`, `CROOK'S MEAL`, `FELICITY MILLER`. Generic,
low-power, exactly what a street chronicle needs.

Also `Blood Addict` (Gehenna War p.124) and `Blood Chemist` (Player's Guide
p.133).

### 99 street-level Kindred

Of the 563 clean NPC records, **119 are plausibly street-level** — thin-bloods,
Caitiff, or Blood Potency ≤1 / 12th generation and higher. The thin-bloods
specifically:

`BEN GALURA` (Chicago by Night p.177, 14th gen), `"FLYBOY" NOAH GREWAL` (p.180,
16th), `JESSICA FLORES` (Let the Streets Run Red p.200, 14th), `VITAS VARNAS`
(Chicago Folios p.24), `THE MEYERS` (p.33), `BABS` (p.51), `CLAUDI AYMERICH`
(p.63), `MARLENE DRAKE` (Cults p.266).

Caitiff: `"MALDAVIS" CAROL DAVIS` (Chicago by Night p.102), `BENNETT STEADMAN`
(p.105), `NICKOLAS "SWEETIE PEPPER" WHITE` (p.110), `DEVIN BOYCE` (Chicago
Folios p.104), `ZAL` (p.109), `TIM ROCHE` (p.48), `LEAH` (Cults p.165).

### Rules you will actually reach for

| Thing | Where |
|---|---|
| Thin-Blood characteristics | core p.111 |
| Thin-Blood Alchemy | core pp.282–283; Blood Sigils p.95 |
| Caitiff | core p.107; Player's Guide p.125 |
| Predator Types | core p.175; Player's Guide pp.106–107; Cults p.150 |
| Coterie types | core p.197; Chicago by Night p.259; Blood Sigils p.160 |
| Feeding, Herd | Let the Streets Run Red pp.57–58, 75–76 |
| Second Inquisition | Camarilla p.74; core p.360 |

### What is *not* there

No projects-specific setting material. V5's street level is Chicago and
Milwaukee, and the corpus has no housing-project sourcebook because none exists.
You are building that yourself — the corpus gives you mechanics, mortals and
templates, not your neighbourhood.

---

## 3. The road ahead

### Principle

The brief changes the order. A generic NPC generator was the planned first
target; it is now the wrong one. What this chronicle needs, in order, is
**mortals to feed on**, **a legal way to build thin-bloods and neonates**, and
**a web of connections between small people**. Elders and sect politics can wait
indefinitely.

What follows is ordered by *dependency*, not by appeal: what can be built now,
the one thing everything else waits on, what waits on it, the blockers that are
independent of that, and what those in turn hold up.

### Delivered, in order

The project is three days old. Reconstructed from `git log`, because the
sequencing below kept drifting from what was actually committed.

**2026-07-30 — Phases 1 and 2, from nothing to a working search tool.**
Extraction baseline and the query layer on top of it, then everything that
made the answers trustworthy: rank-fused hybrid retrieval, the definitions
pass, the MCP endpoint with declared coverage and graded confidence, and the
corpus growing **5 books → 19**. Then a run of corrections that matter more
than the features — the stat block quality gate audited from 51 flagged down
to 12 over 691 blocks, a re-audit that caught three regressions the first fix
introduced, the truncated chunk filename that had split one book into two, and
`HELD OUT 3`'s expectations corrected from a bogus 25% to a real 100%.

**2026-07-31 — the plan, and Phase 3.**

| | |
|---|---|
| **The chronicle brief** | `d9987cf`; re-ordered everything below around a street-level game |
| **Predator types + creation limits** | yours; 16 types, 16/16 Discipline pairs agreeing with an independent printing |
| **Toolkit victims and sites** | 100 + 100 typed records, 733 fragments checked against the raw text layer, 0 problems |
| **Feeding-scene generator** | `feeding_scene.py` |
| **Legality validator** | `validate_character.py`; 0 errors over 338 checkable published NPCs, on 11 error checks each shown to fire |
| **Street coterie generator** | `coterie.py`; 500 generated characters validated, 0 errors |

The predator-type specification was wrong and the correction is worth keeping:
it asked for a *table* transcription, on the reasoning that "the risk is
grouping, not characters." There are no tables on those pages — every predator
type is a paragraph and a bullet list. The evidence was in hand: the retrieval
result for `predator type` came back with `kind = prose`, and that was read
past.

**2026-08-01 — transcriptions, a district, and the chunker.**

| | |
|---|---|
| **27 Skills, transcribed** | yours, `56b4c7a` |
| **16 thin-blood Merits and Flaws, transcribed** | yours, `3dba109` |
| **Both parsed** | `ce628c0`; cross-checked against the Player's Guide p.62 summary sheet, so characters now get full sheets |
| **District generator** | `897d634`; places, a mostly-mortal cast, and the web between them |
| **Session 0: The Kettle** | `de15cc1`, rewritten in `3fb2125` |
| **UTF-8 from the CLI tools** | `e48d943`; and the diagnosis that separated it from real corruption |
| **The batched chunker work** | `712460f`; three fixes, one re-encode — see §0 |

**2026-08-11 — Session 0 reorganised and written out.** No code, no corpus, no
re-encode; every count in §0 is untouched.

| | |
|---|---|
| **One subject per folder** | four flat files plus an `unverified-session-0/` directory became `session-0/{setting,places,people,relationships,hooks,narration,player-guide,reference}/`, one file per subject |
| **Narration for every space** | `6642d9e`, and a Portuguese translation file-for-file in `narration/pt-br/` (`3dc2761`) |
| **`people/` and `places/` written from `relationships/`** | sixteen mortals, two Kindred and six sites, each with a printed line, what its blood empowers, an invented scene-level description, and a pointer into the chain — see §2 |

---

### Ready to be delivered — nothing blocks these

Roughly in order of value.

1. ~~**Coterie types**~~ **Done 2026-08-12.** `parse_coteries.py` reads all 21
   from the Player's Guide pp.158-168 and `coterie.py` attaches one to every
   crew. The page references in the old entry were partly wrong and are worth
   correcting: core p.197 prints 15 of the same types but its **dot values do
   not survive extraction**, and Blood Sigils p.160 is coterie *roles*
   (Experiment, Moral Center), not types. **Your decision was answered by the
   book rather than by me** — a type requiring Status or Mawla assumes somebody
   in a sect knows the crew exists, which leaves **13 of the 21** for a crew
   with no sect contact, and that filter is read off the printed prerequisites.
   Override it with `--allow-sect` if you disagree.
2. ~~**Place a Kindred by predator type**~~ **Done 2026-08-12.** Six of the
   sixteen types name a kind of place in print; the other ten describe a method
   and fall back to Resonance, and the report says which. It also caught six
   wrong page citations in the predator-type transcription — the Grim Reaper is
   p.108, not p.107 as this file said.
3. ~~**Cross-references at query time**~~ **Done 2026-08-12.** 71 documents
   carry 89 `see_also` links, grouped by cited page, shown by `ask.py` and by
   `search_rules`. They are the one part of a result the book *states* rather
   than the ranker guessing, so they are worth showing even on a weak match.
   Retrieval numbers are unchanged — verified, not assumed.
4. **More verified tables** *(yours, whenever)* — anything you consult
   mid-session and would rather trust than search. Flag unusual structure; all
   four errors human review has ever found were *grouping* errors.
5. **Decide whether districts should cap occupancy** *(yours — a judgement, not
   a bug)*. Placing mortals by printed supporting cast did **not** fix the
   clumping (4.90 → 4.87 mean occupancy of the fullest site). Capping would fix
   it by trading a printed link for an arbitrary one, which is a call about
   what the generator should value. See §2.
6. **The chronicle restructure** *(mine, specified 2026-08-12)* —
   [`chronicle-model.md`](chronicle-model.md). Entities become permanent and
   sessions become thin records that refer to them, because `session-0/` as a
   *container* means session 7 creates a second Nikodem and breaks the one-copy
   rule by directory layout rather than by anyone's mistake. Entity data moves
   into frontmatter, which Obsidian edits natively and which makes a checker
   possible at all. Markdown only — no code, no corpus, no re-encode.
   **Steps 1–3 are mine; rewriting prose into pt-br is yours**, being a
   judgement about voice. **This is now the top item, not the sixth**: with the
   board gone, the folder layout *is* the interface.
7. ~~**Phase 4, the board**~~ — **cancelled 2026-08-13**, brief deleted, no
   code ever written. Setting up the table beats building a second interface to
   it, and Obsidian already opens these files. The durable half of that brief —
   entities as markdown with typed frontmatter — moved into
   [`chronicle-model.md`](chronicle-model.md) and is item 6.

Delivered out of this list on 2026-08-01: ~~thin-blood merits and flaws~~
(transcribed and parsed) and ~~the chunker's one known defect~~ — which was
not one field, but the same inline-italic split discarding text 1,756 times
across 19 books.

---

### The main blockage — partly lifted 2026-08-12, still worth your evening

**Status: unblocked by a stopgap, not solved.** `HELD OUT 4` — twelve
paraphrase questions written by Claude from the core rulebook, ranker never
consulted — is in `evaluate.py` and `phase-2-queries/heldout4_paraphrase.md`.
It reads **8% hit@1, recall@20 and @50 both 25%**, and is flat across every
pass, so bge-base and the other retrieval work can now be judged.

Two things it cannot do, which is why ten from you is still on this list:

- **The author is also the tuner**, and its phrasing comes from the same
  distribution the embedding model was trained on. It may be systematically
  easier than a real table's, and there is no way to see that from inside.
- **At 8% it detects gain but not harm.** A set that low has nowhere to fall —
  the exact property that made HELD OUT 3's original 25% worthless as evidence.

Ten questions in your own words, from moments at your own table, are the thing
that fixes the first. Format and method below, unchanged.

All four earlier evaluation sets had been used to tune something, so the project
had no clean measuring instrument left. Until there is one, no retrieval change
can be honestly judged.

Format, one per question:

```
question   : how long does a vampire stay in torpor
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 223
why        : p.223 defines torpor duration by Humanity; p.241 has the table
             but not the rule
```

Phrase them the way a player at your table would — no V5 jargon. That is the
measured weak spot (0% hit@1, 11% hit@3) and the only place a real improvement
is still available.

**Do not source the answer from what the tool returns.** Find the passage in the
book and read it. Otherwise the test agrees with the tool by construction and
measures nothing.

---

### Blocked by the main blockage

- ~~**Paraphrase retrieval: the larger embedding model.**~~ **Run and rejected
  2026-08-12.** It was judged on `recall@20` exactly as specified, and that
  column is identical to bge-small on all eight set/group rows — nothing new
  retrieved anywhere. Held-out paraphrase recall is **33%** at both @20 and @50
  (the 56% this file carried predates the 21-book corpus), so six of nine
  answers are still never retrieved and no rerank can reach them. Details in
  §0's parked-experiment entry.
- ~~**What to try instead of a bigger encoder**~~ **Measured 2026-08-12, and
  both corpus-side candidates are dead.** `granularity_probe.py` asks whether
  the answer's own *paragraph* — the granularity a re-chunk would produce —
  would have outscored the document that actually won, for every question whose
  answer is currently never retrieved. **No, 14 of 14.** Paragraph granularity
  gains +0.018 mean cosine on the answer; the gap to the winner is +0.056, so
  it closes under a third of it and never overtakes.

  The window hypothesis fails in the opposite direction from the one predicted:
  documents *over* the 1,800-character limit are **60% of the answers that are
  found and only 29% of those missed**, so multi-window documents are retrieved
  more often rather than less, and missed answer documents are *shorter* on
  average than found ones (1,489 against 1,736 characters). The "long documents
  dilute the embedding" story is simply not what the corpus does.

  Cost: a few hundred paragraph encodings, no re-encode, nothing written. That
  is the point of defining the test before spending the 16 minutes.

  **What was left was the query side, and it works.** Some topically-plausible
  passage is nearer the question than the answer is, by about 0.056 cosine, and
  no way of cutting the corpus up moves that — but a *second phrasing* is a
  second draw from the same space. `rewrite_probe.py`, measured 2026-08-12:

  | set | | hit@1 | hit@3 | recall@20 |
  |---|---|---|---|---|
  | HELD OUT 4 | question alone | 8% | 8% | 25% |
  | HELD OUT 4 | + one rephrasing | **0%** | 25% | **83%** |
  | HELD OUT 5 | question alone | 0% | 0% | 25% |
  | HELD OUT 5 | + one rephrasing | 17% | 33% | **83%** |

  **`recall@20` 25% → 83% on both sets nothing has been tuned against.** That
  is the metric bge-base was rejected for failing to move, and this is the only
  thing that has ever moved it. Nineteen of 24 answers that were previously
  unreachable at any depth to 50 now come back in the top 20.

  Three things to be honest about. **HELD OUT 4's hit@1 went 8% → 0%** —
  fusing two queries can demote a result the first phrasing found at rank 1, so
  this buys recall and can cost precision at the very top. **The rewrites were
  written by the party that also wrote the questions**, and though they were
  written from each question's own words and frozen in `rewrites.json` before
  measuring, that still makes the figure an optimistic bound. And **it is a
  protocol change, not an index change**: `evaluate.py` still reads 8% and 0%
  because it measures the bare question, which is exactly what it should
  measure. The gain is only available when the caller supplies the rephrasing.
- **Any other retrieval tuning at all.** Weights, fusion constants, the
  definitions pass — HELD OUT 4 and HELD OUT 5 exist now, so these are
  falsifiable again, with the caveat that at 8% and 0% respectively they detect
  gain and not harm.
- **HELD OUT 5 (2026-08-12) narrows the diagnosis rather than widening it.**
  Twelve paraphrase questions whose answers are printed only in supplements —
  the falsifier for a book-selection error, which HELD OUT 4 structurally could
  not be. It reads **0% hit@1, recall@20 and @50 both 25%**, flat across all
  four pass configurations. Nine of twelve answers are never retrieved at any
  depth to 50, though an on-vocabulary probe reaches all twelve. So two
  independently written sets now agree: **recall is the constraint, and no pass
  in this repo moves it.** The failures are near misses of a specific kind —
  question 1 returns a section literally titled "No Prince" from the wrong
  book, with the right answer at rank 5.

---

### Other blocks — independent of the questions

These block things of their own, and none of them wait on the questions.

- ~~Three source PDFs are damaged.~~ **Done 2026-08-12, two of three.** They
  were truncated, not damaged — the `.7z` unpack had never finished, so Fall of
  London was 221 KB of a 58 MB file and PyMuPDF found no page tree. Re-extracted
  from the archive; 90 / 266 / 162 pages, clean text layers. The Fall of London
  and In Memoriam went through the pipeline the same day and are in the corpus.
- **Boston by Night extracts at 60% and is held out.** 76,250 of its 126,907
  characters survive chunking, against 93-95% for every other book, and 28 of
  its 90 pages produce nothing. It has no PDF outline (0 entries) and sets body
  text in three faces, one of them whole pages of italic, so `profile_book`
  locks onto one and loses the rest. This is a profiler change: expect all six
  extraction numbers to move, and batch it with other corpus work.
- **Ranking across 21 books has near misses.** 'Who is the prince of chicago'
  returns Milwaukee's prince from Let the Streets Run Red at *high* confidence,
  though Chicago by Night names Prince Jackson. More books make near misses
  closer, so the confidence signal got less useful as coverage grew.
- **The held-out keyword questions cannot fail.** All nine are near-exact
  heading matches, so they score 100% by construction and measure nothing.

---

### Other blocks from other blocks

- ~~A full character sheet waits on the Skill list.~~ **Unblocked 2026-08-01**
  — you transcribed the 27 Skills, `parse_chargen.py` derives them, and
  `coterie.py` and `neighbourhood.py` now print complete sheets.
- **Coverage of Boston by Night** now waits on the profiler, not on the PDF.
  Every "what does Boston by Night say" question still returns the nearest thing
  in the other twenty-one, which is exactly the failure mode `coverage()` exists
  to declare — and `coverage()` names Boston explicitly for that reason.
- **A useful confidence signal** waits on the ranking problem above. The bands
  overlap measurably — absent questions reached 0.704, answerable ones dropped
  to 0.620 — so it separates clearly-missing from clearly-present and is close
  to useless in between.
- **Judging whether harder keyword questions changed anything** waits on both
  the keyword set being rewritten *and* the paraphrase questions, since a set
  spent on tuning is a set spent.

---

### Ongoing — yours: capture failures

When the tool gets something wrong at the table, capture it exactly:

```
query    : who is the prince of chicago
returned : Milwaukee's prince, Let the Streets Run Red, HIGH confidence
expected : Prince Jackson, Chicago by Night
```

One concrete failure is worth more than any amount of my speculation. That exact
report is what produced `CORE_BOOK_BONUS` and the multi-word heading guard.

---

## 4. Sequencing at a glance

```
done  07-30  me   Phase 1 extraction + Phase 2 retrieval, 5 books -> 19;
                  hybrid rank fusion, definitions pass, MCP endpoint
             me   the corrections that made it trustworthy: stat block
                  gate 51 flagged -> 12 over 691, three regressions the
                  first fix introduced, the forked chunk filename,
                  HELD OUT 3's expectations (a fake 25% -> a real 100%)
      07-31  --   the chronicle brief; everything below re-ordered
             you  predator types + creation limits
             me   Toolkit victims/sites, feeding scenes,
                  validator, coterie generator
      08-01  you  the 27 Skills and the 16 thin-blood traits, transcribed
             me   both parsed -> characters now have full sheets
             me   neighbourhood generator: places, a mostly-
                  mortal cast, and the web between them
             me   Session 0: The Kettle, then rewritten
             me   UTF-8 from the CLI tools
             me   the batched chunker work, one re-encode:
                    - Player's Guide index dropped; corpus U+FFFD now 0,
                      and the core rulebook had the same defect
                    - the Stadium split, which was 1,756 splits across
                      19 books discarding text, not one field
                    - mortals placed by printed supporting cast
                  8,592 -> 8,052 chunks; 44,423 chars recovered
      08-11  me   Session 0 reorganised: one subject per folder,
                  narration for every space + a pt-br translation
             me   session-0/people and /places written out from
                  relationships/: entries rather than table rows,
                  no new links, no code and no re-encode

      08-12  me   place a Kindred by predator type (6 of 16 types name a
                  place in print), and six wrong predator-type page
                  citations it caught -- Grim Reaper is PG p.108
             me   coterie types: parse_coteries.py, 21 types, checked
                  against the book's own summary table; 13 of them need
                  no sect standing

      08-12  me   Phase 4 specified, then reframed the same day on your brief:
                  not a V5 table screen but a general file-backed board over
                  typed entities. Docs only -- no code, no corpus
             me   docs/chronicle-model.md: entities permanent, sessions refer
                  to them; frontmatter as the data layer; invented content
                  written in pt-br from now on. Specified, not migrated

      08-13  you  session 0 played: they woke in the Foundry, fed on rats,
                  drained muggers in an alley, ended up at the club
             you  the year: early 2000s, 2005 at the latest
             you  the shipment is thin-blood vitae; the shark is Kindred and a
                  government asset; Cal Bremer retconned into the athanor
             me   the operation written, the lost floor plans recovered from
                  git, the basement and coal tunnel drawn, narration for both
                  descents, the dossier, and the trigger ladder
      08-13  you  PHASE 4 CANCELLED. "montar a mesa vem primeiro."
                  Brief deleted; the table is the priority from here

      08-26  you  THE YEAR IS 2002, replacing "early 2000s, 2005 at the
                  latest" above. Eighteen chronicle files updated; the copper
                  economy had to change with it (2002 is near a fifteen-year
                  price low, the spike starts end of 2003)
             me   and it settles Chicago: Lodin destroyed 1993, "the Primogen
                  Council ruled without a Prince's presence for a decade",
                  Peterson claims the throne only in the Second Inquisition
                  chaos, which core p.360 dates after 2004. SO THERE IS NO
                  PRINCE IN 2002, no Sheriff and no Scourge. Three files had
                  argued from Camarilla p.100 that the Prince is answerable;
                  two corrected, one pending because it is still proposed

next         you  a comprehensive session-0 report (owed, and it unblocks
                  chronicle/sessions/000)
             you  was one of the muggers Matt Hoffer? It breaks two links
             you  who Embraced Cal -- if it was the shark, the operation stops
                  being exploitation and becomes creation
             me   the chronicle restructure (chronicle-model.md) -- entities
                  out of session folders, onto that schema. Now item 1
             you  decide whether districts should cap occupancy: placing by
                  printed cast did NOT fix the clumping (4.90 -> 4.87)
             you  more verified tables

was BLOCKING me   ~~a clean question set~~ done 08-12: HELD OUT 4, twelve
                  paraphrase questions, 8% hit@1 / 25% recall@20, flat across
                  every pass
             me   ~~bge-base~~ done 08-12 and REJECTED: recall@20 identical to
                  bge-small on all eight rows. Encoder size is not the
                  constraint; try representation next
             you  ten paraphrase questions in your own words (one evening) --
                  still wanted: HELD OUT 4 was written by the same party that
                  tunes against it, and at 8% it cannot detect harm
             me   ~~a supplement paraphrase set (HELD OUT 5)~~ done 08-12:
                  twelve questions, answers in eight supplements, 0% hit@1
                  and 25% recall@20, flat across every pass. All twelve
                  probe-reachable, so the zero is real retrieval failure

separately   me   ~~re-extract the three damaged PDFs~~ done 08-12: truncated,
                  not damaged. Fall of London + In Memoriam are in the corpus
                  (10,110 docs). Boston held out at 60% extraction -> profiler
             me   Boston's profiler defect; the stale 'Ways Out' section name
             me   rewrite the keyword set so it can fail
```

The critical path is no longer blocked: HELD OUT 4 is a usable instrument and
bge-base can be judged against it today. What your ten questions still buy is
**independence** — an instrument written by the person the tool is for, rather
than by the party that tunes it — and a set with enough headroom to show a
change doing harm. Everything under "next" is genuinely ready today.

Two entries left this block on 2026-08-01 and are noted because their absence
is otherwise confusing: *the 27 Skills → a full character sheet* was listed
under "separately" long after it had been delivered, contradicting the line
four rows above it, and *the chunker's Stadium defect* appeared twice.

## 5. Operational reminders

- **Restart the MCP server after any Phase 1 change.** It caches the index at
  startup and never reloads; a running server keeps answering from the old one.
- **A corpus change invalidates the vectors**, and `v5index.load()` then
  *raises*, so the server does not start and vanishes from the client's tool
  list. Re-run `semantic.py` (~15 min) before restarting.
- **Close the game before a build.** `torch` needs ~1 GB of commit to load; on
  7.8 GB with CK3 running it does not get it, and both `semantic.py` and
  `ask.py` die before doing any work.
- **Batch Phase 1 changes** so the corpus is rebuilt once rather than three
  times.
