# Restructuring the chronicle — the plan

**Written 2026-08-18, and all six batches ran the same day.** A working file
with an end: **what is left is the two things Matheus owes** (below), and when
those land, delete this document. It is in English because it is working communication,
like the roadmap and the guides; everything it produces for the table is pt-br.

The goal is one sentence: **every fact has exactly one owner, and every file
knows which of three readers it is for.** Redundancy in this repo has never been
a tidiness problem — it is the documented failure mode. `b4822eb` deleted a
chapter of floor plans because two files looked like copies of each other and
were not. `narration/loan-shark.md` said 2011 in English and 2001 in Portuguese
and nothing could see it. `CLAUDE.md` and the deleted `HANDOFF.md` disagreed
about the NPC count for weeks.

---

## The organising question

Not "what is this file about" — **"who opens it, and when?"** Subject-based
folders are right for writing and wrong for playing, which is why the derived
sheet exists at all. Three readers:

| Tier | Reader | When | Files |
|---|---|---|---|
| **Mesa** | Matheus, mid-session, ten seconds to find an answer | playing | `dossier.md`, `hooks/`, `narration/` (pt-br), `places/floor-plans.md`, `reference/rules-quickref.md` |
| **Escrita** | Matheus and Claude, between sessions | preparing | `people/`, `places/`, `relations/`, `districts/`, `sessions/`, `provenance.md`, `player-guide/` |
| **Máquina** | Claude only, on arrival | never at the table | `CLAUDE.md` (both), `docs/`, `docs/tool/` |

**A file that cannot name its tier is the problem to solve.** Three of them
could not: `relations/map.md` (now trimmed to escrita), `hooks/three-threads.md`
(deleted, its live third into the fifth quest), and `chronicle/README.md`'s
rules section (deleted, `CLAUDE.md` §3 owns them).

---

## What the survey found

72 markdown files, 9,258 lines in `chronicle/`, plus 3,036 in `docs/`.

| # | Finding | Size | Batch |
|---|---|---|---|
| 0 | `dossier.md` and `MESA.md` were two derived files carrying the same tables | 610 lines → 353 | **done** |
| 1 | The folder's rules are written **twice** — five in `CLAUDE.md` (en), four in `README.md` (pt-br). They have already diverged in count | ~40 lines | 1 |
| 2 | `hooks/three-threads.md` is superseded by two later files and says so about itself; only its third thread is still unique | 70 lines | 2 |
| 3 | `relations/map.md` re-renders the spine and the link table that `the-machine.md` owns, and marks two of its own sections stale | 489 lines | 3 |
| 4 | `narration/en/` is twelve files with no consumer, and one of them was a superset of its pt-br twin | 644 lines | 4 |
| 5 | 38 of 72 files carry no frontmatter; typed prefixes exist only in `people/`, `places/`, `districts/` | — | 5 |
| 6 | `player-guide/` and `reference/` still title themselves "Session 0", the name retired on 2026-08-13 | 3 titles | 5 |
| 7 | `docs/` is 3,036 lines, of which ~2,700 describe a tool that is frozen, sitting in front of the one document about the thing being played | — | 6 |

**The cast table exists in `people/README.md` and `dossier.md` §4.** That one is
deliberate — the roster is the index of a folder and the dossier is the table
sheet — but it is two copies, and `chronicle/CLAUDE.md` §4 already says to update
both when a person changes. It stays on the watch list.

---

# What actually happened

All six batches ran on 2026-08-18. Below, each batch keeps its reasoning and
gains a **Ran** line. Two things did not run and both are Matheus's.

**Still owed, and both are his:**
1. **The roadmap's content** (batch 6, step 2) — *"não sei ainda"*. `docs/`
   is split, `docs/tool/` exists, but `roadmap.md` still plans work on a frozen
   pipeline because what replaces it is a statement about what he intends to do.
2. **Reading the trimmed [`../chronicle/relations/map.md`](../chronicle/relations/map.md)** once. It is the only file
   that lost content he might have been using.

**One deviation from the plan, and it is deliberate:** batch 4 step 4 said to
fold `narration/provenance.md` into `chronicle/provenance.md`. It was kept
instead. It is pt-br and scoped to what the *narration text* states, infers and
invents, which is a different question from the printed/invented line the main
document owns — folding it would have meant translating pt-br into an English
file to remove a duplication that is not one.

---

## Batch 0 — the dossier ✅ *done 2026-08-18*

`MESA.md` merged into `dossier.md`, which is now four sections: what is live now
· what is playable now · what is armed and waiting · the tables. Its narrative
half was deleted rather than moved: every chapter was checked against the folder
first and every one was already owned by a file that owns it. Nine links
repointed across seven files, plus three stale relative links fixed
(`../places/` from `narration/en/`, `../relationships/` in `appearance.md`) that
had been broken since the `relations/` rename.

---

## Batch 1 — the rules exist twice

**Why first:** it is the cheapest, and it is the only finding where the two
copies have *already* disagreed — `README.md` says four rules, `CLAUDE.md` says
five. Whichever a reader hits first, they get an answer that is complete on its
own terms and wrong.

**Steps**
1. `chronicle/CLAUDE.md` §3 keeps the five rules. It is the machine tier and the
   rules are working instructions.
2. `chronicle/README.md` drops its four-rule section entirely and gains one
   line: *as regras de trabalho desta pasta estão em `CLAUDE.md` §3.*
3. `README.md` keeps what only it does: the "por onde entrar" table and the
   folder map. It becomes ~45 lines.

**Check:** `grep -c "regras desta pasta" chronicle/README.md` returns 0, and no
rule text appears in two files.

**Who:** Claude. Nothing here is a judgement call.

**Ran.** `chronicle/README.md` is 64 lines, keeps the entry table and the folder
map, and carries a one-line summary of the five rules with a pointer. The rules
themselves exist once, in `chronicle/CLAUDE.md` §3.

---

## Batch 2 — `hooks/`

**Why:** it is the folder Matheus opens most and the one with the least
convention. Five files, three naming styles, two without frontmatter, and one
that is mostly obsolete.

**The obsolete one, precisely.** `three-threads.md` thread 1 (the ranter) is now
`the-hunter.md` and §1 of the dossier. Thread 2 (two Grim Reapers) is superseded
by `relations/the-operation.md` — the file *itself* says *"every clause above is
now a cover story"*. **Thread 3 is the only live unique content in it**: Ybarra
is bought and still working the case, and Jie Lin is in the way, which is the
one tension in the district that touches neither the operation nor the hunter.

**Steps**
1. Move thread 3 out **before** deleting anything. It becomes the fifth entry in
   `as-quatro-quests.md` — the Boate, which is the one place with people, a
   printed hunting rule and no quest — or its own short hook. *Matheus decides
   which; it changes what the file is called and I should not pick.*
2. Delete `three-threads.md`. Repoint the four links to it.
3. Frontmatter on `the-blood-trade.md` and `three-threads.md`'s replacement.
4. One naming convention. Proposal: **pt-br slugs, no prefix** — `the-hunter.md`,
   `as-quatro-quests.md`, `the-four-buildings.md`, and rename
   `the-blood-trade.md` → `the-blood-trade.md`, which is pt-br content
   wearing an English filename today.

**Check:** every file in `hooks/` has frontmatter, a pt-br slug, and is linked
from `dossier.md` §2 or §3; the link checker returns zero.

**Who:** Matheus decides step 1's shape. Claude does 2–4.

**Ran.** Matheus chose **the fifth quest**. `hooks/as-quatro-quests.md` gained
*BOATE · O carro que o Jie Lin não cita* — shape **uma troca**, four posts that
all see each other (the inverse of the parlour), the printed Sanguine rule
*(Toolkit p.31)*, and the designed error: buying Ybarra works and changes
nothing. It invents nobody. `three-threads.md` deleted and eleven references
repointed; `the-blood-trade.md` → `the-blood-trade.md` with frontmatter.

---

## Batch 3 — `relations/map.md`

**Why:** 489 lines, and its own header admits two sections are stale. It is a
play aid nobody has played from since the operation was written, and it
re-renders the spine and the fifteen-link table that `the-machine.md` owns.

**What is actually unique in it** — and this is the part to keep: the derived
views. *Who controls which room*, *who would notice whom missing*, *where
direction is genuinely ambiguous*, the colour convention from core pp.142–143,
and the Mermaid rendering. Those are computed from the machine, not restated
from it, and one of them (*who would notice whom missing*) already answered a
question during the operation work.

**Steps**
1. Delete the re-rendered spine (§*The spine*) and the link table (§*The table —
   who, whom, why*). `the-machine.md` owns both.
2. Delete §*The dead layer* — it is the pre-operation drawing and is wrong in
   two places by its own note.
3. Keep the four derived views and the Mermaid. Target ~150 lines.
4. Retitle it for what it is: a **derived view**, not a map of the district.

**Check:** no sentence in `map.md` appears in `the-machine.md`; the four derived
views still resolve every name they use.

**Who:** Claude, but Matheus should look at the trimmed file once — this is the
only batch that deletes something he may have been using.

**Ran. 489 → 278 lines**, retitled *The Kettle — the derived views*, with the
chain kept as a single line at the top for anyone who came only for that. All
six anchor links into it from `people/` and `places/` still resolve.

---

## Batch 4 — `narration/en/`, and the trap in it

**The obvious move is wrong, and the survey caught it.** Eleven English files,
644 lines, no consumer: the table plays in pt-br, the language rule says new
material is born in pt-br, and the one known translation drift came from exactly
this pairing. Archiving the lot looks free.

**It is not.** Comparing headings across the eleven pairs, ten match — and
`chicago-period.md` does not:

| | pt-br | en |
|---|---|---|
| lines | 66 | **130** |
| headings | 4 | **7** |

The English copy has three sections with no Portuguese counterpart — *What to
say instead*, *The one Chicago problem, and the fix*, and *One dial with a real
date on it*. **This is `b4822eb` exactly, running the other direction**: the
rule "never assume a pt-br file is a translation of its English neighbour" turns
out to be symmetric, and nobody had checked it in this direction.

**Steps**
1. **Reconcile `chicago-period.md` first.** The three orphan sections are
   material Matheus has never seen in the language he plays in. They get written
   into the pt-br file — as new pt-br writing, not a translation pass — and that
   is his call on voice.
2. Re-run the heading diff across all eleven pairs as a script, not by eye, and
   record it. Any other asymmetry gets the same treatment.
3. **Only then** move `narration/en/` to `chronicle/archive/narration-en/` with
   a one-line note saying what it is and that the pt-br root is the live copy.
   Move, not delete — the cost of keeping it is one folder nobody opens; the
   cost of being wrong again is a chapter.
4. `narration/provenance.md` and `narration/en/provenance.md` are a third and
   fourth copy of the printed/invented line. Fold their unique content into
   `chronicle/provenance.md`, which is declared as the single copy.

**Check:** the heading-diff script reports zero asymmetric pairs before anything
moves.

**Who:** step 1 is Matheus's (voice). Claude does 2–4.

**Ran, and step 1 was answered rather than done.** Matheus read the three orphan
sections and judged them not worth carrying: *"inútil, delete"*. So the mirror
went in full — twelve files — after two checks: headings diffed pair by pair, and
every printed citation and verbatim English quote searched for in the pt-br twin.
Four quotes appeared only in English and all four were re-quotations of
`districts/district.the-kettle.md`. **Deleted rather than archived**, because git
already is the archive and rule 5 tells you to look there. `narration/README.md`
records the deletion and the recovery command.

---

## Batch 5 — naming and frontmatter sweep

**Why:** 38 files have no frontmatter, so Obsidian cannot query them and an
agent has to read prose to learn what a file is. Typed prefixes exist in three
folders and nowhere else.

**Steps**
1. Every file gets `id` and `kind`. `kind` ∈ `person · place · district ·
   session · hook · narration · reference · guide · index`.
2. Keep typed prefixes where they exist; **do not add them** to `narration/`,
   `hooks/` or `player-guide/` — those are documents, not entities, and a
   prefix on a document is noise. The frontmatter carries the type.
3. Fix the three "Session 0" titles in `player-guide/` and `reference/`. The
   folder stopped being a session on 2026-08-13 and the titles did not.
4. Rename `districts/the-edges.md` → `districts/the-edges.md`. It is content about
   the four ways out, not an index, and a `README` that is not an index is the
   kind of thing you only find by opening it.
5. Put the cast-table duplication (`people/README.md` §*O elenco* vs
   `dossier.md` §4) on the watch list with a line in both saying which is which.

**Check:** `head -1` of every `.md` in `chronicle/` is `---`, except the two
`CLAUDE.md` files.

**Who:** Claude. Mechanical.

**Ran.** 22 files gained `id`/`kind` frontmatter — every file in `chronicle/`
now has it except `CLAUDE.md`, which is instructions rather than content. Kinds
in use: `person · place · district · session · hook · narration · relations ·
provenance · reference · guide · index`. The three "Session 0" titles are fixed,
and `districts/README.md` → `districts/the-edges.md`.

---

## Batch 6 — `docs/` at the root

**Why:** the chronicle is the product and the tool is frozen, and `docs/` is
3,036 lines of which ~2,700 are about the tool. `roadmap.md` alone is 829 lines
and its §3 *The road ahead* plans work on something that is not being worked on.

**Steps**
1. `docs/tool/` gets `architecture.md`, `evaluation-sets.md`,
   `writing-a-question-set.md`, `phase-1-pdf-structure-analysis.md`, and the
   tool half of `roadmap.md`. One line at the top of the folder: *the pipeline
   is frozen; this is how it works and why.*
2. `docs/roadmap.md` is rewritten chronicle-first and short: where the chronicle
   is, what is next, what is owed. It is the file that answers "what do I do
   next", and today it answers it about retrieval.
3. `docs/chronicle-model.md` and `docs/working-together.md` stay at the top
   level — they are about the thing being played and about how we work.
4. Update the ownership table in the root `CLAUDE.md`.

**Deliberately not in scope:** splitting the root `CLAUDE.md` (824 lines). It is
machine tier, Matheus does not read it at the table, and its length is the
accumulated record of things that went wrong — which is the one place in this
repo where length is earning something. Revisit only if it starts contradicting
itself.

**Who:** Claude drafts, Matheus reads §2 — the new roadmap is a statement about
what he intends to do next and I should not invent it.

**Ran, except step 2.** `docs/tool/` now holds the four pipeline documents plus
a README saying the pipeline is frozen and why they are kept. `docs/` is down to
three files about the thing being played, plus this one. **`roadmap.md` was not
rewritten** — that is the first thing owed, above.

---

## The standing rules this leaves behind

Four, and they are the generalisation of what the survey actually found:

1. **A derived file earns its place by being the only one of its kind.** Two
   derived files carrying the same table is how two versions of a district start
   to exist. This is why `MESA.md` is gone.
2. **A file must know its reader.** Mesa, escrita, or máquina. If it is for the
   table it is pt-br, short, and linked from the dossier. If it is for the
   machine it can be long and English and nobody minds.
3. **Symmetry is not translation, in either direction.** Diff the headings
   before assuming a pair is a pair. The pt-br file is usually the superset —
   and `chicago-period.md` proves "usually" is not "always".
4. **Deleting is the fix; annotating is the bug.** A file that needs a "this
   section is out of date" note should have been edited. `map.md` has carried
   one since the operation was written.

---

## Order, and what it costs

| Batch | Cost | Risk | Blocked on |
|---|---|---|---|
| 1 · rules exist twice | 20 min | none | — |
| 2 · `hooks/` | 1 h | low | Matheus: where thread 3 goes |
| 3 · `map.md` | 45 min | **medium** — it deletes content | Matheus reads the result |
| 4 · `narration/en/` | 1 h + writing | **medium** — this is where the chapter was lost | Matheus: the three orphan sections in pt-br |
| 5 · frontmatter sweep | 1 h | none | batches 2 and 4 (avoid renaming twice) |
| 6 · `docs/` | 1 h | low | Matheus: what the new roadmap says |

Run 1 → 2 → 4 → 3 → 5 → 6. Batch 5 last of the mechanical ones so nothing is
renamed twice, and batch 4 early because it is the one with a real finding in it
that is currently invisible to the person who plays the game.
