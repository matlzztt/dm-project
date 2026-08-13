# CLAUDE.md — working on the chronicle

Scoped guide for Claude when the work is **the Kettle** rather than the
extraction pipeline. Claude Code loads this automatically alongside the root
[`../CLAUDE.md`](../CLAUDE.md); that one is how to run the tool, this one is how
to write the chronicle.

> **This is not a handoff file.** `HANDOFF.md` was deleted from this repo for
> being a second "read me first" that went stale by design, and that judgement
> still stands. This exists because the root guide compresses the entire
> chronicle into one table row, and because the chronicle became the product on
> 2026-08-13 while the tool was frozen. It says nothing the root guide says.
> **If you find yourself duplicating a fact between the two, delete it here.**

---

## 1. What this is, in five lines

A **Vampire: The Masquerade 5e** chronicle. Six blocks of Chicago in the early
2000s called **the Kettle**, a dead foundry, nineteen people, six places, a
fifteen-link chain of who-answers-to-whom, and an operation above it selling
thin-blood vitae as a street drug. Matheus runs it, in Portuguese, for players
who woke up in the foundry with no sire and no explanation.

The tool in `../phase-*/` built parts of it and can answer rules questions
about it. **It is finished and frozen.** Do not propose work on it.

---

## 2. Read in this order — 20 minutes, and skipping is how you get it wrong

1. **[`MESA.md`](MESA.md)** — the table sheet. Cast, places, clocks, what the
   players know. Gives you the whole shape in one screen.
2. **[`dossier.md`](dossier.md)** — the district read end to end. Everything in
   §1–10, with the "what changed" table at the top.
3. **[`relations/the-machine.md`](relations/the-machine.md)** — the fifteen
   mortal links. This is the horizontal web and it is the district's spine.
4. **[`relations/the-operation.md`](relations/the-operation.md)** — the vertical
   one: the shark, the product, the athanor, the cell. In pt-br.
5. **[`provenance.md`](provenance.md)** — what is printed, what is invented, and
   every correction made to date. **Read this before you write anything.**

Then, when you need them: [`places/floor-plans.md`](places/floor-plans.md) for
geography, [`people/README.md`](people/README.md) for the roster,
[`hooks/`](hooks/three-threads.md) for what is live,
[`sessions/`](sessions/) for what happened.

**`dossier.md` and `MESA.md` are derived and say so.** They re-render; they are
never the source. If one disagrees with `people/`, `places/` or `relations/`,
those win and the derived file is the bug.

---

## 3. The five rules of this folder

**1 · `relations/` is the source for `people/` and `places/`.**
A person's file may say *how they come across*. It may not say *what they do to
whom* — that is a link, links live in `relations/`, and a description that
restates one creates a second copy that will drift. Entity files carry a
one-line **In the machine** pointer with the bracketed link numbers instead.

**2 · Printed and invented never blur, and `provenance.md` is the one copy.**
Printed text is quoted verbatim in English with book and page. Invented prose is
in italics. A person *can* cross the line — Cal Bremer did — and when that
happens you record it **at the person**, list which printed fields still check
out, and fix **the tables they appear in**, not only the paragraph about them.

**3 · New invented content is written in pt-br.** Printed quotations and
mechanical vocabulary (`Blood Potency`, `Rouse Check`, `Phlegmatic`, `Athanor
Corporis`) stay English because they are evidence and keys. Frontmatter is
always English. Working communication — this file, commit messages, the root
guide — is English. Full reasoning in
[`../docs/chronicle-model.md`](../docs/chronicle-model.md) §5.

**4 · Never assume a `pt-br` file is a translation of an English one.** Under
rule 3, new material is born in pt-br, so the Portuguese copy is where unique
content accumulates. `narration/` is pt-br at the root and the English originals
are under `narration/en/` — that is the way round actual use runs.
[`narration/the-basement.md`](narration/the-basement.md) has no English original
and must not be given one.

**5 · Before inventing a fact for this district, grep the history, not just the
tree.** See §7.

---

## 4. How to do the four things you will be asked to do

### Add or change a person

Edit one file: `people/person.<slug>.md`. Frontmatter carries the data:

```yaml
id: person.nikodem-petrovsky     # never changes, even if the name does
kind: person
name: Nikodem Petrovsky
trade: dealer
source: toolkit.victim.030-drug-dealer   # or: invented
resonance: Phlegmatic
district: district.the-kettle
place: place.tattoo-parlor
rung: 3                          # position on the spine, 1 top / 16 bottom
relations: [13, 14]              # link numbers in relations/the-machine.md
status: alive                    # alive | captive | dead | gone | unknown
```

Then **update the tables they appear in**: the roster in
[`people/README.md`](people/README.md) and the cast in [`MESA.md`](MESA.md).
Both are derived, and a derived table that lies is worse than no table.

### Record a session

`sessions/NNN-name.md`, frontmatter `kind: session`. **A session refers; it
never re-describes.** If the night changed somebody, the change goes in *their*
file and the session says that it changed. See
[`sessions/000-session-zero.md`](sessions/000-session-zero.md), which is a stub
holding only the facts that move entities, pending Matheus's full report.

### Answer a rules question

Use the `v5-rules` MCP server — `search_rules`, and **pass a rephrasing**:

```
search_rules("can the boy in the cellar bond anyone",
             rephrasings=["thin-blood Blood Bond Catenating Blood"])
```

That is not decoration. Measured, it takes `recall@20` from 25% to 83% on the
two question sets nothing has been tuned against. **Check the `book` and `page`
on every result before citing it**, and quote printed text verbatim in English.
A plausible-looking wrong rule is worse than no answer, and this chronicle is
full of places where the printed rule turned out to be *better* than the
invention that would have replaced it.

### Invent something new

In this order:
1. **Grep the history.** `git log -S"<term>" --all` and
   `git rev-list --all | while read c; do git grep -l "<term>" $c; done`.
2. Check whether a printed rule already covers it — three times in one session
   the rulebook had a cleaner answer than the invention (`Athanor Corporis`,
   `Lifelike`, the Anarch free zone).
3. Write it in pt-br, mark `[fonte]` / `[inventado]` per fragment if it is a
   plan or a diagram, and add a provenance note.
4. Update the derived files.

---

## 5. Where the chronicle stands right now (2026-08-13)

**Decided:** the year (early 2000s, ≤2005, pre-smoking-ban); the shipment is
thin-blood vitae; the shark is Kindred and a government asset; the district is a
recently-designated Anarch free zone; Cal Bremer is the athanor, retconned from
a printed mortal; Anton is Blood Bound to the shark; Nikodem knows everything
and holds the key to the dry door; Duchesne killed the wrong vampire; the cell
is the Squat's flooded sub-basement, reached through water or through the coal
tunnel from the corner.

**Open, and Matheus's to answer — do not decide these:**

- Was one of the muggers drained in session 0 **Matt Hoffer**? Breaks links 1
  and 2. Marked `undecided:` in his frontmatter.
- **Who Embraced Cal?** If the shark did, the operation stops being exploitation
  and becomes creation.
- **Full vampire or thin-blood with `Catenating Blood`** for the shark?
- Whether a bricked-up branch of the coal tunnel reaches another basement.

**Owed:** a full session-0 report. **The player characters do not exist as
entities** — that is the largest gap in the chronicle.

**Unverified:** every `source:` id in frontmatter was written programmatically
from the Phase 1 records but **no checker has confirmed it**. By this repo's
standards that is an assertion. Writing that checker is the next piece of work
and is recorded in [`../docs/chronicle-model.md`](../docs/chronicle-model.md) §7.

---

## 6. Things that are true and easy to get wrong

- **The Foundry is Animal Blood.** It feeds and empowers nothing anyone here
  has. That is deliberate — it is the first lesson.
- **Nobody stands in blood matching their site.** People were placed by printed
  supporting cast, not Resonance. Feed on the person, not the room.
- **Cal is not a Resonance source any more.** A vampire carries none. The
  district lost one of its few Choleric outside the parlour.
- **Cal does not look like a vampire.** `Lifelike` makes him medically alive —
  pulse, warmth. Players will think they found a hostage.
- **The Malkavian sensed three, not four.** The shark has never set foot in the
  district, and the bowl only hears what is inside it.
- **The shark is off the map on purpose.** Do not give him a face, a name or a
  scene without Matheus asking.
- **Thin-bloods cannot create Blood Bonds** (core p.111). Two locks in the
  operation depend on it.

---

## 7. What has already gone wrong here

Four failures, all of them cheap to repeat.

**A folder reorganisation deleted a chapter and nobody noticed for months.**
Commit `b4822eb` split three large documents into folders and treated the pt-br
dossier as *the translation of* the English one. It was a superset. An entire
`# O mapa e as plantas` chapter — district map, walking distances, six floor
plans — existed only there and went with the file. Recovered 2026-08-13, and
only because Matheus remembered a flooded basement. **Ask what a change
removed, not only what it changed.** Diffing headings takes one command.

**A fact was invented that the project already had.** The Squat's flooded
basement was on its floor plan the whole time; a search of the *current tree*
found nothing, so a sub-basement was invented under the wrong building. §4 rule
1 exists because of this.

**A translation drifted silently.** `narration/loan-shark.md` said 2011 in
English and 2001 in Portuguese. Nobody introduced it; a translation pass
produced it and nothing could see it.

**Documentation went stale and was believed.** This is the repo's oldest
failure mode and the root guide's last section is entirely about it. If a number
or a date moves, `grep -rn "<old value>" --include=*.md .` before you finish.

---

## 8. Do not

- Do not build a UI, a dashboard, or a board. It was cancelled on 2026-08-13
  with the brief deleted. *"Montar a mesa vem primeiro."*
- Do not propose work on the extraction pipeline or retrieval. Frozen.
- Do not retro-translate existing verified English prose. Retranslating verified
  content is how it stops being verified.
- Do not resolve the open questions in §5 yourself.
- Do not write generated Portuguese prose into `narration/` and present it as
  finished. Voice is Matheus's call — write it, mark it, and say it needs his
  pass.
- Do not let `MESA.md` or `dossier.md` become anybody's source.
