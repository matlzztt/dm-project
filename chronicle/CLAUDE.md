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

A **Vampire: The Masquerade 5e** chronicle. Six blocks of Chicago in 2002 called **the Kettle**, a dead foundry, nineteen people, eleven places, a
fifteen-link chain of who-answers-to-whom, and an operation above it selling
thin-blood vitae as a street drug. Matheus runs it, in Portuguese, for players
who woke up in the foundry with no sire and no explanation.

The tool in `../phase-*/` built parts of it and can answer rules questions
about it. **It is finished and frozen.** Do not propose work on it.

---

## 2. Read in this order — 20 minutes, and skipping is how you get it wrong

1. **[`dossier.md`](dossier.md)** — the panel Matheus plays from, and the whole
   shape in four sections: what is live right now (§1), the quests in summary
   (§2 — the runnable text is in [`quests/`](quests/README.md)), the ladders
   that are armed and waiting (§3), and the table tables — cast, places, chain,
   cellar, rules (§4). **`MESA.md` was merged into
   it on 2026-08-18**; two derived files carrying the same tables is how two
   versions of the district start to exist.
2. **[`districts/district.the-kettle.md`](districts/district.the-kettle.md)** —
   why this district exists: the basin, the three economies, the free zone. The
   dossier deliberately no longer explains any of it.
3. **[`relations/the-machine.md`](relations/the-machine.md)** — the fifteen
   mortal links. This is the horizontal web and it is the district's spine.
4. **[`relations/the-operation.md`](relations/the-operation.md)** — the vertical
   one: the shark, the product, the athanor, the cell.
4b. **[`relations/the-first-two.md`](relations/the-first-two.md)** — the third
   web, two people wide and the oldest: **Anton sired Renee**, and the shark took
   Anton with two free Dominate powers on three nights, leaving three memory gaps
   nobody has ever pressed. Added 2026-08-24.
5. **[`provenance.md`](provenance.md)** — what is printed, what is invented, and
   every correction made to date. **Read this before you write anything.**

Then, when you need them: [`places/floor-plans.md`](places/floor-plans.md) for
geography, [`people/README.md`](people/README.md) for the list of people,
[`quests/`](quests/README.md) for **the main quest**
([`quest.main-the-athanor.md`](quests/quest.main-the-athanor.md) — the operation,
the cellar and the end of Duchesne's arc) plus **four quests written for the night
of session 2** (2026-11-17, replacing the old five), the arc's table sheet in
[`quests/handouts/`](quests/handouts/README.md) — and
[`hooks/`](hooks/the-blood-trade.md) for the two long ladders,
[`sessions/`](sessions/) for what happened.

**Running a scene inside one of the buildings**, rather than reading: that
building's file in [`places/`](places/README.md), section *Running a scene
here* — the printed hunting rule, the situation, a d6 and where it pushes.
[`places/README.md`](places/README.md) has the index from what a scene needs to
who provides it. `hooks/the-four-buildings.md` held this until 2026-11-17 and
was merged into those files.

**`dossier.md` is derived and says so.** It re-renders; it is never the source.
If it disagrees with `people/`, `places/` or `relations/`, those win and the
dossier is the bug. It is also the one file Matheus opens at the table, so a
stale row there is felt immediately — **§1 is the part that has to be edited
after every session**, and it is the only content in it that cannot be rebuilt
from another file.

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

**3 · Write in English. Matheus's instruction, 2026-08-24, and it reverses the
old rule.**

> *"i dont know why you are taking the liberty to write in ptbr, you reason
> better in english, do it in english unless i say otherwise."*

**Everything Claude writes for this chronicle is English** — session records,
entity files, hooks, control sheets, notes, quests, the lot — **unless he asks
for a specific piece in Portuguese.** The reason is quality, not policy: generated
Portuguese is measurably worse here, and this folder has the scar to prove it
*(the parlour quest was rewritten because "o Nikodem fica devendo" — Nikodem ends
up owing **them** — had been inverted into the table owing Nikodem, turning a paid
job into an unpaid shift with a bill)*. **The voice at the table is his and stays
Portuguese; the documents he works from are English.**

Two things stay as they were:

- **Printed quotations and mechanical vocabulary** (`Blood Potency`, `Rouse
  Check`, `Phlegmatic`, `Athanor Corporis`) are English because they are evidence
  and keys, and frontmatter is always English.
- **Portuguese that already exists is not translated back.** `narration/` is
  pt-br and stays pt-br; so does every entity file, hook and diagram already
  written in it. **Prop text inside a handout stays in the voice of whoever wrote
  it in-world** — Beto's list is Portuguese because Beto is. And when you add to
  a file that is already Portuguese, ask before making it bilingual: the choice
  is convert the whole file or leave it, never half.

**The old rule was the opposite** — *"new invented content is written in pt-br"*,
from 2026-08-12 — and it governed from then until 2026-08-24, with `quests/`
carved out on 2026-08-21 as the first crack in it. That history is why so much
of this folder is Portuguese, and it is not a mistake to be cleaned up.

Full reasoning in [`../docs/chronicle-model.md`](../docs/chronicle-model.md) §5.

**4 · Never assume a `pt-br` file is a translation of an English one, in either
direction.** Under the old rule (2026-08-12 to 2026-08-24), new material was born in pt-br, so the Portuguese copy
is *usually* the superset — and "usually" is not "always". The English
`narration/chicago-period.md` carried three sections the pt-br one never had, and
nobody had checked that direction until 2026-08-18. **Diff the headings before
assuming a pair is a pair.**

`narration/` is now pt-br and nothing else: the twelve-file English mirror was
deleted on 2026-08-18, after diffing every pair by heading and by printed
citation, and it is in the git history if it is ever wanted.
[`narration/the-basement.md`](narration/the-basement.md) never had an English
original and must not be given one.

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

Then **update the one cast table**, in [`dossier.md`](dossier.md) §4, and the
*Who is standing in it* table of their place file if they stand somewhere.
[`people/README.md`](people/README.md) is only a list of links since
2026-11-17; add a link there for a new person. A derived table that lies is
worse than no table, which is why there is now one.

### Record a session

`sessions/NNN-name.md`, frontmatter `kind: session`. **A session refers; it
never re-describes.** If the night changed somebody, the change goes in *their*
file and the session says that it changed. See
[`sessions/001-the-fourth-presence.md`](sessions/001-the-fourth-presence.md) for the
shape to copy — what happened, what it moved and where that now lives, the
printed rules the night touched, and a section of questions left open rather than
answered. [`sessions/000-session-zero.md`](sessions/000-session-zero.md) is a
stub holding only the facts that move entities, pending Matheus's full report.

**Write the record from his log, and keep the log.** Session 1's raw notes are
`sessions/001-dossie.md`, half English half Portuguese, with floor plans pasted
in. It stays on disk: the record is derived from it and says so, the same way
`dossier.md` is derived from the entity files. **Do not silently correct the
log** — where it disagrees with itself (three cameras or four) or with existing
material (which alley), that is a question for Matheus and belongs in the
record's open section.

**There is no control sheet, and that is deliberate.** Matheus's decision,
2026-08-25: *"I purposefully deleted the control sheet because I saw no usefulness
in it."* Both are gone — `001-folha-de-controle.md` on 2026-08-24 for never having
been filled in, and `002-control-sheet.md` on 2026-08-25 for the same reason before
it ever was. **Do not propose a third.**

**Mutable state lives in three places and none of them is a tracker:**

| What changes | Where it is written |
|---|---|
| What a night did — Hunger spent, Bonds advanced, who met whom | the **session record**, `sessions/NNN-name.md`, which is the source for its own night |
| A character's durable sheet — clan, predator type, Blood Potency, Humanity | that person's **entity file** frontmatter |
| The current position of every clock, and what the players know | **`dossier.md` §1**, derived from the two above |

**The direction is `session record → entity file → dossier §1`**, and it does not
pass through a sheet. *A tracker nobody fills in at the table is not a source; it
is a fourth place for the district to disagree with itself.*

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
3. Write it in English (rule 3), mark `[printed]` / `[invented]` per fragment
   if it is a plan or a diagram, and add a provenance note.
4. Update the derived files.

---

## 5. Where the chronicle stands right now (2026-08-26)

**Session 1 has been played and recorded** —
[`sessions/001-the-fourth-presence.md`](sessions/001-the-fourth-presence.md), written
from Matheus's raw log in `sessions/001-dossie.md`, which stays on disk as the
source. Five things changed that a fresh instance will otherwise get wrong:

- **The coterie lives in the Squat**, third floor, invited by Renee. Seven
  predators now feed off one building, and the players sleep two floors above Cal
  without knowing he is there.
- **They have met Anton and Renee.** Anton broke a player's elbow with Prowess and
  then taught him to mend it; Renee was disappointed they were not the authorities
  and gave them a floor anyway.
- **The Malkavian is Zwei, she sensed four, and the fourth
  shut her down.** See §6.
- **Sessions 0 and 1 are one night.** Duchesne's step-1 photograph has *not*
  happened; it happens at the dawn after session 1, over an alley the coterie had
  already emptied. **Rick saw them** — not feeding, but climbing the Squat's
  back stair with Anton and Renee, from the parlour's back doorway across the
  alley, so he knows where they sleep. *(It said "front door" until 2026-11-22;
  the parlour cannot see the Squat's front.)*
- **They waded the sub-basement water.** The cell's lock was a rule — the dead do
  not breathe — and it does not apply to them. The iron bar they felt on door 1
  is **Anton's**: down only while he is inside (decided 2026-11-21). **Cal is
  strapped to a dentist's chair on an IV, and if freed he stays** (Matheus,
  2026-11-21).
- **Jonas is the one who refused to kill**, and
  **nobody fed in session 1**.
- **The nightclub is north and outside the district**, moved 2026-08-24. What lies
  south is deliberately open and is Matheus's.
- **The session-0 bodies are on the Foundry site** — one on a warehouse roof, one
  through a window panel — moved there by a player, onto the slayer's own ground.
- **Two mutual Blood Bonds are forming inside the coterie**, at 2/3 and 1/3
  *(Blood-Stained Love pp.11-12)*.

**There is no control sheet for the next night, and there will not be one.** Both
were deleted — `001-folha-de-controle.md` on 2026-08-24, `002-control-sheet.md` on
2026-08-25, Matheus's call both times and for the same reason: neither was ever
filled in at the table. **The session record carries the night, the entity files
carry the sheets, `dossier.md` §1 carries the clocks.** See §4, *Record a session*.

**The daytime work landed on 2026-08-26**, and `wip-daytime-networks.md` was
deleted the same day, which is what its own frontmatter told the next instance to
do. What it was carrying now lives in three places: the new interlude below, the
new person file below, and the open questions in `dossier.md` §1.

**Proposed and not adopted:**
[`sessions/001-interlude-the-networks-above.md`](sessions/001-interlude-the-networks-above.md)
— the same day seen from the shark's network and the Camarilla's, hour by hour,
plus the corrected menu of who eventually comes. Its §7 lists the edits adopting
it would imply, and its §1 carries the no-Prince finding.
[`people/person.hazel-mroz.md`](people/person.hazel-mroz.md) — the Nosferatu who
reads the autopsy report, and Dennis Kubiak, her technician in the county morgue.
**Everything about her is invented and reversible**, including the name.

**Adopted 2026-11-14:**
[`sessions/001-interlude-the-day-between.md`](sessions/001-interlude-the-day-between.md)
— the Tuesday between sessions 1 and 2. The Foundry's printed teenagers find Matt
Hoffer, the police stay three nights, Duchesne climbs to rung 3, and the
Camarilla's people bury the file within the week. **It is canon and it was not
played**: the coterie slept through it. Its §9 edits are made. **Session 2 opens
at dusk on that Tuesday.** Its §8 questions are still open.
**Session 2 prep:** [`sessions/002-prep-the-first-night-of-police.md`](sessions/002-prep-the-first-night-of-police.md),
written 2026-11-14. **Prepared, not played** — never copy from it into entity files.

**The shark is Lasombra as of 2026-08-25** — decided, applied across every file
that named a clan, and the working file that argued it deleted on adoption. The
surviving reasoning is [`people/person.the-shark.md`](people/person.the-shark.md)
§§1–2. **Three things it changed that a fresh instance will otherwise get wrong:**
he physically cannot use a telephone without a **Technology test at Difficulty 2 +
Bane Severity** *(Player's Guide p.29)*, which is why the operation runs on a
**Blood Bound ghoul, a numeric pager and a call box** rather than on Dominate —
Dominate cannot carry a conditional standing instruction *(core p.256)*; he cannot
be recorded, which is now why he has never been in the Kettle; and **he is Sabbat,
which is his biography and never a faction** — nobody else in the chronicle knows
the word.

**Resolved 2026-08-24:** Leona's clan (**Toreador**); predator type, Blood
Potency, Hunger and Humanity for four of five (**Zwei** — Malkavian, Scene
Queen, BP1, Hunger 0, Hum 7 · **Leona** — Toreador, Scene Queen, BP1, Hunger 0,
Hum 7 · **Andreas Maller** — Nosferatu, Trapdoor†, BP1, Hunger 0, Hum 7 ·
**Jonas** — Hecata, Grim Reaper, BP1, Hunger 1, Hum 8). All five now have entity
files in `chronicle/people/`; refer to them by character name, not player name,
from here on. † Trapdoor is a best-fit guess for Andreas's concept, *"he only
eats men,"* which has no printed gender-based Prey Exclusion — flag for
Matheus if he meant a different printed type.

**Still open, and they are Matheus's:** **Leonor Sinclair's predator type**
(Ventrue, BP1, Hunger 0, Hum 7 — everything else on her row is settled); the
nature (not the category) of Zwei's Malkavian affliction — **the category is
Physical**; and what lies south of the Foundry now that the club has moved
north.

### The 2026-08-13 state, still current except as above

**Decided:** the year (**2002**, fixed by Matheus on 2026-08-26, replacing "early 2000s, ≤2005"); the shipment is
thin-blood vitae; the shark is Kindred and a government asset; the district is a
recently-designated Anarch free zone; Cal Bremer is the athanor, retconned from
a printed mortal; Anton is Blood Bound to the shark; Nikodem knows everything
and holds the key to the dry door; Duchesne killed the wrong vampire; the cell
is the Squat's flooded sub-basement, reached through water or through the coal
tunnel from the corner. **Resolved 2026-08-24:** Matt Hoffer was one of session
0's muggers and is dead (links 1 and 2 broken); the shark is a full vampire;
Cal's sire is a best guess — not the shark, kept as exploitation
rather than creation, invented and reversible. **Resolved 2026-08-25: the shark is
LASOMBRA**, reversing the previous night's Ventrue decision — the clan Bane makes
his absence from the district a printed fact rather than an authorial one, and in
2002 it makes him Sabbat with no antitribu argument needed. **Nobody in this
chronicle knows what a Sabbat is except him, and the word never appears in a
scene** (Matheus, 2026-08-25).

**Open, and Matheus's to answer — do not decide these:**

- Whether a bricked-up branch of the coal tunnel reaches another basement.

**Owed:** a full session-0 report. **The player characters now exist as
entities** in `chronicle/people/` (2026-08-24) — the gap that remains is
Leonor Sinclair's predator type.

**Being thought about, not decided:** the blocks around the Kettle.
[`districts/the-edges.md`](districts/the-edges.md) sketches the four ways out and the
unspent printed sites behind each. It is a working file and invents nobody;
read it before adding anything outside the six blocks. Two standing decisions
of 2026-08-13 govern it — a little of all four directions, and **everything
mortal for now**, so printed sites whose cast contains a Kindred are parked
rather than used.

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
- **There has been exactly one vision, and it found four.** *"The Malkavian
  sensed three"* was never played — it came from a prepared read-aloud in
  `hooks/the-blood-trade.md` §1 and was written into four files as if it had
  happened. Corrected 2026-08-24. **She does not listen to the bowl, she becomes
  it** (Matheus's formulation, and the *Shivers* of *Disco Elysium*): there is no
  distance from a thing you are, so the limit is not range but **opposition** —
  and the shark, a full vampire (**Lasombra**, clan decided 2026-08-25), shut her
  down on one roll with two dice failing, not two attempts.
- **Mark prepared narration as prepared, when you write it.** That is the whole
  lesson of the above, and it is the prose analogue of every "a metric you tuned
  against is not evidence" rule in the root guide. A planned scene and a played
  scene look identical once they are written in the same voice.
- **The no-sect-contact premise is ending, and that is deliberate.** It was how the
  chronicle opened, not a law about how the world works. **Matheus, 2026-08-25:**
  *"the consistency of the world can't be superceded by the initial rules of the
  chronicle... the players made such a mess that the Camarilla is bound to notice
  and act."* Do not defend the old premise. **World consistency wins.**
- **A free zone is a boundary, not a blindfold.** The Camarilla agreed not to come.
  They never agreed to stop reading, and the Masquerade covers the whole city.
  Chicago's police are rigged by them *(core pp.49-51)*, so a file describing a
  drained body with bite marks gets buried. **Burying it is what starts the problem,
  not what ends it** — somebody had to read it to know it needed burying, and that
  person now has a question mortals can no longer ask. Because nobody holds a free
  zone **there is no one local to ask**, so someone has to come and look. Who and
  when is Matheus's — see
  [`districts/district.the-kettle.md`](districts/district.the-kettle.md) and
  `dossier.md` §3.
- **There is no Prince of Chicago in 2002, and this file said there was until
  2026-08-26.** Printed: Lodin was destroyed by Lupines in the Lupine War of 1993
  *(Chicago by Night pp.206-209; Folios Follow-up p.93, p.102)*, *"the Primogen
  Council ruled without a Prince's presence for a decade"*, and Joseph Peterson
  only claimed the throne in the chaos of the Second Inquisition *(pp.206-209)* —
  which core p.360 dates *"after 2004"*. Kevin Jackson comes later still. **So
  2002 is inside the interregnum: the council rules, and there is no Sheriff and
  no Scourge, because both are the Prince's officers** *(Camarilla pp.104-106)*.
  It matters because *Camarilla* p.100 makes the **Prince** answerable for a
  Masquerade flicker, and three files leaned on that. **With a council instead,
  nobody is answerable and nobody can be ordered anywhere** — so what eventually
  comes to the Kettle is not sent, it is somebody's private decision.
- **The shark cannot see a police file, and an earlier draft said he could.**
  Federal asset, city department — wrong network. He learns what Paul tells him and
  nothing else. When the case vanishes without his help, **that is the frightening
  part**, not the convenient one.
- **Nobody knows what a Sabbat is except the shark.** He is Lasombra and, in
  2002, therefore Sabbat — the Camarilla accession is more than a decade away; the book gives no exact year *(Chicago
  Supplement — The Folios Follow-up p.142)*. **It is his biography, not a
  faction.** The word does not appear in a scene. **This rule still stands even
  though the no-sect-contact premise is ending** — what arrives in the Kettle is
  the Camarilla, and nobody involved has a reason to say "Sabbat" out loud.
  Matheus, 2026-08-25.
- **He cannot use a phone, and that is printed.** Difficulty 2 + Bane Severity on
  a Technology test *(Player's Guide p.29)*. The operation's upward channel is a
  ghoul, a pager and a call box — **not** Dominate, which cannot carry a
  conditional standing order *(core p.256)*.
- **The shark is off the map on purpose.** Do not give him a face, a name or a
  scene without Matheus asking. **Knowing about the coterie is not a face** — he
  answered the vision by cutting it off, not by speaking, and that is the right
  shape for him.
- **Thin-bloods cannot create Blood Bonds** (core p.111). Two locks in the
  operation depend on it.
- **The shark is not Anton's sire, and Anton has three holes in his memory.**
  He was taken with `Compel` + `Cloud Memory` — **both Dominate 1, both `Free`**
  — on three nights (core p.256). Cloud Memory's own text says *"if pressed the
  victim realizes they have a few minutes missing"*, and **nobody has ever
  pressed him.** It is the cheapest route into the operation and it is printed:
  [`relations/the-first-two.md`](relations/the-first-two.md) §2.
- **Anton sired Renee**, and neither of them says so. Generations 12 and 13
  always said it; it was read rather than invented, 2026-08-24.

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
- Do not let `dossier.md` become anybody's source.
