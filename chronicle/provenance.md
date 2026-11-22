---
id: index.provenance
kind: provenance
district: district.the-kettle
---

# Provenance

What's printed, what's invented, and how the invented parts were built — for
every file under `session-0/` except `player-guide/` and `reference/`, which
carry their own provenance notes because they reason about rules text rather
than about this district.

---

## The chain

The generator produced the fifteen links in
[`relationships/the-machine.md`](relations/the-machine.md) and their
direction. Everything specific in it — the copper, the coffee tin, the
notebook, the carbon copy, the beating in the doorway, all of it — is
invented, written to replace generator output that cycled five sentence
shapes three times each. The dependency structure is unchanged and can be
regenerated; the substance cannot.

## Placement

The generator places a mortal at a site whose printed Resonance matches their
own, and it reported 16/16 grounded. It also put **eleven of the sixteen in
the Tattoo Parlor**, which is correct and unusable: the parlour is the only
one of the six sites carrying Choleric or Phlegmatic, and most of the cast is
one of those. [`people/mortals.md`](people/README.md) redistributes using
each site's **printed supporting cast** instead — the Squat's line already
names activists, junkies and a dealer's hangers-on, so Cal Bremer and Jon
Bailey belong there on the book's own say-so. That is still printed data,
just a different column.

The cost is real and worth stating: those people no longer stand in blood
that matches their Resonance, so if you use a site's Resonance for a feeding
scene, check the individual's instead. Their own Resonance is unchanged and
is in the tables in `people/mortals.md`.

## Hunting grounds

The generator sent both Kindred to the Tattoo Parlor because its Resonance
feeds their Disciplines. Both are Grim Reapers, who by their printed
description seek "hospice care facilities, assisted living homes and
shelters" *(Player's Guide, p.107)* — so
[`people/kindred.md`](people/README.md) moves them to the Foundry and the
Squat instead. The generator cannot see this: it matches Resonance to
Discipline, which is a real printed rule, but it does not know a predator
type has a preferred *kind of place*.

## Everything else invented

The district's name and history
([`setting/the-kettle.md`](districts/district.the-kettle.md)), the italic description
under each place (`places/`), the two Kindred's interior lives
(`people/kindred.md`), the whole of *The machine* and its sideways links and
dead layer (`relationships/`), the three threads (`hooks/three-threads.md`,
deleted 2026-08-18 — see below),
and where the players fit (`player-guide/where-players-fit.md`). The printed
tables of people and places are untouched.

## The descriptions in `people/` and `places/` (2026-08-11)

Every person and every place now carries a written description, where before
they carried a table row and a paragraph. **`relationships/` is the source for
all of it.** The rule followed, and worth keeping if you extend this:

- **No new facts about the machine.** Nothing in `people/` or `places/` adds a
  person, a link, a motive or a location. Where a description says what
  somebody is *doing*, that is stated in
  [`relationships/the-machine.md`](relations/the-machine.md) or
  [`relationships/map.md`](relations/map.md); where it says how they
  *come across*, that is invented on top and is in italics like everything
  else invented here.
- **Pointers, not retellings.** Each entry carries a one-line **In the
  machine** note with the bracketed link numbers rather than restating the
  link. The relationship files stay the single copy — if a link changes there,
  nothing in `people/` or `places/` contradicts it.
- **The rung numbers are derived**, from the spine in
  [`relationships/map.md`](relations/map.md): rung 1 is Paul Carson at the
  top, rung 16 is Rick Aycoke at the bottom. Bracketed link numbers are *The
  machine*'s own, which run the other way.
- **One printed fact was added**, and it is from a different page than the
  rest: which Disciplines each Resonance empowers — Choleric: Celerity,
  Potence · Melancholy: Fortitude, Obfuscate · Phlegmatic: Auspex, Dominate ·
  Sanguine: Blood Sorcery, Presence · Animal Blood: Animalism, Protean
  *(core p.227, verified table `p227-t10`)*. It is on every person and every
  place because it is the one thing a Storyteller needs at the moment of
  feeding and it was previously nowhere in this folder.

The **placement caveat above still applies to every one of those Resonance
lines**: these people were moved off Resonance-matched sites, so a person's
Resonance and their site's frequently disagree. Feed on the person, not the
room.

## `people/appearance.md` (2026-08-13)

A derived sheet of what the eighteen look like, written to be pasted into
another model. It follows the same rule as the descriptions above — **no new
facts about the machine** — and narrows it further: it adds *only* physical
appearance. The bold clause in each entry is the Toolkit's printed `who` line
for that archetype; everything else is invented. Two physical facts already
existed elsewhere (Cal Bremer's age and weight in `people/mortals.md`, Jie
Lin's red jacket, which is printed) and are carried over rather than restated
differently.

**Its language has flipped twice.** It was first written in English on the
argument that its consumer is a model rather than the table; Matheus asked for
pt-br the same day, on the reasoning that it is invented chronicle prose about
people at his table and pasting it into a tool doesn't change what it is — so
the English draft was replaced rather than kept beside it. **On 2026-08-24 the
chronicle's default reversed** ("it's all English in this repo unless said
otherwise"), and this file converted back to English under that blanket rule
rather than under a fresh, file-specific instruction. The pt-br version, and
the original English draft before that, are both in git history.

Two things stay English inside it, both for the reasons §5 gives: the Toolkit's
printed `who` line, verbatim, with our translation beside it and marked as
ours; and the mechanical vocabulary — `Caitiff`, `Resonance`, and each
archetype's printed name, which are keys into `toolkit_victims.json`.

`relationships/map.md` adds nothing new on top of that: it is a play aid
re-rendering `relationships/the-machine.md` as a diagram and a table, and it
says so again at its own foot for anything it had to *derive* (count, sort,
invert) rather than just re-render.

`narration/` is a separate pass with its own provenance note
([`narration/provenance.md`](narration/provenance.md)) because it works from
`places/` and `setting/the-kettle.md` as its only sources and adds a layer of
its own (period and city texture) that is clearly marked there.

## A chapter this folder lost, and did not notice for months (2026-08-13)

[`places/floor-plans.md`](places/floor-plans.md) — the district map, the
walking-distance table, six building floor plans, *onde está o quê*, *quem
consegue te ver*, and its own provenance section — was written with the
district and **deleted by commit `b4822eb`**, the one that broke three large
documents into this folder structure. It has been restored verbatim from git,
with one edit: the Squat's rent date, which the year decision made relative.

**How it went missing is the part worth keeping.** The chapter existed **only
in the pt-br document**. The English one never had floor plans — so the split
treated `session-0-the-kettle-narration.pt-br.md` as *the translation of* the
English narration, migrated the parts that had English counterparts into
`narration/pt-br/`, and dropped the rest with the file. The pt-br document was
not a translation. It was a superset, and nobody checked.

An audit of that commit, run now, says the damage was exactly this:

| Deleted file | Sections with no counterpart after the split |
|---|---|
| `session-0-the-kettle-narration.md` (en) | **0** |
| `session-0-the-kettle.md` (en) | 10, all structural — they became folders and headings |
| `session-0-the-kettle-narration.pt-br.md` | **38**, including the whole `# O mapa e as plantas` chapter |

Two standing rules, both of which `CLAUDE.md` already states for code and
neither of which was applied to prose:

- **Ask what a change removed, not only what it changed.** A reorganisation is
  a change that deletes text, and the check is cheap: diff the headings.
- **Never assume a pt-br file is a translation of an English one.** Under the
  language rule new material is written in pt-br *first*, so the pt-br copy is
  where unique content will accumulate. Treating it as derived is how it gets
  thrown away.

**And it cost a real invention.** The operation's cell was written into an
invented flooded sub-basement under the Foundry, because a search of the
current tree found no flooded basement anywhere. The Squat has had one on its
floor plan the whole time — `subsolo: alagado, inacessível` — and it is a
better room in every respect. The cell has been moved and
[`places/the-foundry.md`](places/place.the-foundry.md) records the correction in
place. The lesson is narrow and useful: **before inventing a fact for this
district, grep the history, not just the tree.**

## The basement, the tunnel, and two documents that are not sources (2026-08-13)

Three files were added after the floor plans came back, and each has a reason
to exist that is not "more detail".

**`places/floor-plans.md` gained a basement**, appended below a `NOVO` marker so
the recovered chapter above it stays verbatim. New and invented: the vault under
the pavement and the coal chute; the boiler house on its raised pad; **two**
steel doors; the water at 1.10 m; the sump nobody restarted; the forty-metre
coal tunnel with its bricked-up branches; the barred gate and the area stair at
the corner. **Nikodem Petrovsky holds the key to door 2**, which closes the
question `the-operation.md` §6 had left open and promotes him from distributor
to second operator. Two routes to one room that never meet — the compartmenting
is marked `[deduzido]` in the dossier, because it is a reading of the design
rather than something anybody states.

**`narration/the-basement.md` is the first narration file written in pt-br with
no English original**, which is the language rule working as intended rather
than a missing file. It says so at the top, and `narration/README.md` now warns
against creating a `pt-br/` copy of it — that mistake is what deleted the floor
plans in the first place. It is also the only narration file with plot in it,
fenced off at the end under the dossier's own phrase, *"a partir daqui tem
trama"*, so the two descents stay usable on any night.

**`dossier.md` is derived and declares itself one.** It is not a source: where
it disagrees with `districts/`, `places/`, `people/`, `relations/` or `hooks/`,
they win. That is the rule `relations/map.md` already applies to itself, and it
is the only thing keeping a readable summary from quietly becoming a second copy
of the district.

*Rewritten 2026-08-18, and the shape changed rather than the facts.* Until then
it re-rendered the district end to end — the name, the timeline, the six places,
the machine, the operation, the dead — plus a table of everything decided on
2026-08-13. Every one of those chapters was checked against the folder before
being cut and every one was already carried by a file that owns it, the
"what changed" table included (that is this document's job). What replaced them
is a panel: what is live now, what is playable now, what is armed and waiting,
and the tables. `MESA.md` was merged into its §4 and deleted the same day.
**Nothing printed or invented moved; a derived file stopped re-explaining the
district and started pointing at it.**

## The operation, and the first retcon of printed material (2026-08-13)

[`relationships/the-operation.md`](relations/the-operation.md) is the
second web: the vertical one, above and below the mortal chain. It carries its
own provenance section and that is the single copy. Two things belong here
because they are about this folder's rules rather than about the operation.

**This is the first time `session-0/` has moved something across the
printed/invented line.** Cal Bremer is victim `65 Punk` in the *Storyteller's
Toolkit* (p.17) and is now a thin-blood. His printed fields — name, mohawk,
`Choleric`, *"wants to get clean; the junk dulls the sound"* — are untouched
and are in fact what the retcon is built on. But he has stopped being a printed
mortal and become an invented vampire wearing a printed name, and **a reader who
trusts `people/mortals.md`'s opening sentence would be wrong about him**. That
sentence has been corrected rather than annotated.

The rule this establishes, since it will happen again: **a retcon of printed
material is recorded here, at the person, with the printed fields listed
explicitly** — so the next reader can see exactly which parts still check out
against p.17 and which are ours.

**One consequence nothing else would have caught:** Cal was rung 7 with
`Choleric` blood, and a vampire is not a Resonance source. The district lost
one of its few Choleric outside the tattoo parlour, and `people/mortals.md`'s
roster table said otherwise until it was fixed. A retcon changes the tables the
person appears in, not only the paragraph about them.

**The new file is in pt-br**, per [`../docs/chronicle-model.md`](../docs/chronicle-model.md)
§5 — it is invented chronicle prose. The surgical edits it required in the
existing English files stayed English, because retranslating verified content
to satisfy a rule is how verified content stops being verified. So
`relationships/` is now bilingual, and that is what the rule produces rather
than a mistake; the migration in `chronicle-model.md` will have to decide what
to do about it.

## The year, and two dates that contradicted it (2026-08-13)

**Superseded 2026-08-26: the year is now 2002, exactly.** See *The year is 2002*
below. The rest of this section is the 2026-08-13 record and is kept because the
two date fixes it describes are still in force.

**The chronicle is early 2000s and no later than 2005** — Matheus's decision of
2026-08-13. `narration/chicago-period.md` had proposed "somewhere between 2000
and 2010" and it now states the cap.

Two invented dates predated that pass and were impossible under it, and both
are fixed:

| Was | Now | Where |
|---|---|---|
| no bank branch since **2011** | since **1998**, four years after the foundry, following the payroll out | `places/loan-shark.md`, `narration/loan-shark.md`, both provenance files |
| landlord stopped collecting in **2019** | **two winters ago** | `setting/the-kettle.md`, `places/the-squat.md`, `narration/the-squat.md` |

The Squat's date went relative rather than to another year on purpose: *The
machine* already dates Frank's reason — Cal's beating — as "two winters ago",
so a hard year was a second copy of a date the chain states relatively. The
bank kept a hard year because it is genuinely historical and now has a cause
instead of just a number.

**The pt-br narration had already drifted**, which is the whole argument for
one copy: `narration/loan-shark.md` said 2011 and
`narration/pt-br/loan-shark.md` said **2001**. Nobody introduced that; a
translation pass produced it and nothing could see it. Both now say 1998.

One consequence falls out of the year and is recorded in
`narration/chicago-period.md`: the 2006 indoor smoking ban has not happened, so
the tattoo parlour is smoky inside and the doorway crowd is not a smoking
crowd.

## The four borders, and a tunnel that was printed all along (2026-08-13)

[`districts/the-edges.md`](districts/the-edges.md) is a **working sketch, not
canon** — the four ways out of the Kettle and what unspent Toolkit sites sit
behind each one. It invents **no person and no place**. Every site it names is
a printed record with its number, page and supporting cast, exactly as the six
existing places entered; nothing there is drawn until a border is opened.

Matheus's decisions of 2026-08-13 that shape it: **a little of all four
directions**, and **everything mortal for now**. So two printed sites whose
own supporting cast contains a Kindred — `061 Motel, Dire` (*nomad vampire*)
and `087 Subway Station, Decommissioned` (*Nosferatu in a territorial mood*) —
are listed and explicitly parked rather than quietly dropped, because the
reason they are out is a decision and not a fact.

**The coal tunnel was invented and the book prints it.** `chronicle`'s tunnel
under the pavement was written as invention on 2026-08-13; `027 Coal Tunnels`
(Toolkit p.26) is a printed site whose cast is `None living` and whose system
says those who know them cross the downtown core basement to basement unseen.
This is the fourth time in this project a printed rule turned out to be
cleaner than the invention that replaced it, after `Athanor Corporis`,
`Lifelike` and the Anarch free zone. **Nothing has been changed on the strength
of it**: re-pointing `place`'s tunnel from `invented` to
`toolkit.site.027-coal-tunnels` is a claim about a printed record and needs the
page checked first, and how far the walled branch actually runs stays an open
question that is Matheus's (dossier §10).

**Spent so far: 6 of 100 sites, 16 of 100 victims.** `neighbourhood.py` does
not know which, so any second district re-draws people who already exist here.
Check a generated draw against the `source:` values in `people/` and `places/`
frontmatter by hand before writing anything.

## The four buildings, and four printed hunting rules (2026-08-13)

`hooks/the-four-buildings.md` *(merged into `places/` on 2026-11-17; each
building's part is now its file's "Running a scene here" section, and the
index and diagram are in `places/README.md`)* was a Storyteller
handout: one signature situation and a d6 per building, plus a five-second
index from *what the scene needs* to *who*. Matheus's three decisions shape it
— it **points rather than repeats** (only the printed `who` line is carried,
because that is the one thing you cannot improvise), one situation plus a d6
per building, and it assumes **the state after session 0** rather than being
evergreen. That last choice means it ages, and it says so in its own first
paragraph with the date.

**The four situation types were proposed before the printed site records were
read, and three of the four turned out to be printed.** Tattoo Parlor (p.35):
hunting is very hard unless you are the tattooist. Church, Storefront (p.26):
someone here has True Faith, and suborning the preacher is worth a dot of
Influence. Loan Shark's "Office" (p.31): you can only hunt here by muscling
into the racket **above** the loan shark. Squat (p.34): −1 Difficulty, 50%
heroin or oxy. So *transaction / witness / debt / feeding* is not an imposed
typology — it is what the Toolkit already says those four rooms do.

The loan shark's rule is the one worth keeping in view: the racket above the
shark is the top of the chain, and he has never been in the Kettle. The book
therefore states, mechanically, that the room only opens when the table goes
after somebody who is not on the map.

**Nothing new was invented at the entity level**: no person, no place, no link.
The invented layer is the situations, the d6 tables and the escalation between
buildings, all pt-br. One derived fact is worth reusing — **13 of the 15 links
cross buildings**, only Hoffer→Jie Lin and Braden→Ybarra share a room, so no
building can be resolved on its own.

## The handout gained faces, and the slayer started hunting (2026-08-13, later)

Two changes on Matheus's note after reading the first version.

**Each person in `hooks/the-four-buildings.md` now carries three lines**: the
printed `who`, the printed `wants` — both English verbatim with page — and one
pt-br appearance line. **The `wants` field was there the whole time** and the
first version did not use it; it is the single most useful field in the Toolkit
for this purpose, because it states a motive that is printed rather than
invented. Nikodem *"got a line on a big shipment but it's above their pay
grade"* **is the shipment**, printed, from before this chronicle existed. Cal's
*"To get clean; the junk dulls the sound"* was printed about a punk and now
means something else entirely.

**The appearance line is a compression of `people/appearance.md` and is the one
duplication in that file.** It was added deliberately, against the "point, do
not repeat" decision of the same day, because using the handout showed the
missing piece was a face. The file states in its own header that
`appearance.md` wins on any disagreement — an ordering, not a hope.

**`hooks/the-hunter.md` is new**: Ronald Duchesne begins stalking the players.
Six rungs measured in weeks, each with what he does, what the table can notice,
what raises it and what lowers it. Three things it is careful about:

- **It is the ramp, not the decision.** Whether to tell him about Cal is already
  written in `the-blood-trade.md` §4 and is not restated.
- **His motive is not revenge.** Printed, he wants to kill the thing that killed
  his brother — and he believes he already did, having burned the wrong vampire.
  So the alley bodies tell him it did not end. He arrives with a file, not fury,
  which is the only version of him that fits this chronicle's register.
- **Killing him is argued against on bookkeeping, not morals.** He is rung [2]
  and collects for the ledger; Paul [1] wants the commission and notices a
  missing collector within a week. Removing a line from a district that is
  itself an accounting system is how the top of the chain first looks here.

Numbers for him are borrowed from a printed block, `SECURITY GUARDS`, **Chicago
by Night p.346** (Physical 5, Social 3, Mental 2; Health 7, Willpower 5;
Athletics 6, Brawl 6, Firearms 6, Investigation 4, Larceny 5, Streetwise 4),
verified against `chicago-by-night.statblocks.json`, chapter *Antagonist Stats*,
`needs_review: false`. **One change is marked as ours and not printed**: Mental
2 → 3.

## The main quest — The Athanor (2026-08-21)

[`quests/quest.main-the-athanor.md`](quests/quest.main-the-athanor.md). The arc
the chronicle was always pointing at: the operation, the cellar, and the end of
Duchesne's three-year mistake, on Matheus's brief — *his true target is also the
alchemical alembic, and if he learns he has been paid by the people exploiting
it, there is no telling what he does.*

**Almost nothing in it is new.** What it adds is a reading of printed text that
nobody had made:

- **The vocabulary was already printed.** *Blood Sigils* p.8's Magic Words
  glossary names every role in this operation — **El** (*"Short for Elevate"*),
  **Cook**, **Athanor** (*"when the alchemist cooks the formula inside their own
  body, this is the Athanor Corporis method"*), **Dropper** (*"Vampire who sells
  vitae from other Kindred"* — the shark, in one printed word), **Cellar rat**,
  **Fritae**, **Fair Trader**. Learning those words is now the investigation.
- **The cell's location explains itself, and is derived rather than invented.**
  `Elevate` requires `sanguine mortal blood` (p.74); the Squat is a printed
  **Sanguine** site (Toolkit p.34); Athanor Corporis production continues only
  *"as long as they keep the mix of the source blood the same: no feeding on
  different Resonances, and don't let yourself get to Hunger 5"* (p.73). **The
  athanor must eat Sanguine every night forever, and he is buried under the one
  address in six blocks where Sanguine walks in by itself.** Nobody designed
  that; it fell out of two pages.
- **The non-violent solution is therefore printed too:** change his diet. And it
  is detectable from the street first, because *"badly made El… actively
  degrades Dexterity with a −1 penalty"* (p.74).

**Invented here:** the seven-rung revelation ladder, **Duchesne's five endings**
(Executioner, Convert, Inquisitor, Burner, Broken Man), Cal's four fates, and
the Act I outsider crew. **No new person, place or link.** Stat blocks borrowed
with pages and with our changes marked: GANG MEMBERS (*LSRR* p.99), BRICKS
(*LSRR* p.150, Disciplines replaced for Anton), SECURITY GUARDS (*Chicago by
Night* p.346, Mental 2→3 for Duchesne).

**All fifteen printed citations in that file were checked against the indexed
corpus at their exact printed page**, not from memory.

### A mechanical correction it produced

[`relations/the-operation.md`](relations/the-operation.md) §3 said Cal takes
Health damage from being bled per dose. **That is the Calcinatio rule; Cal is
Athanor Corporis, and tapping himself costs him no Health** — *"Tapping
**Calcinatio** athanors for elixirs does 1 Aggravated Health damage per Formula
level per dose"* (*Blood Sigils* p.73). **The conclusion survives and the
mechanism improves**: what is destroying him is Anton feeding on him nightly, 1
Hunger for 1 Hunger (core p.213), against Aggravated damage a vampire mends
slowly and with blood. Corrected in place, marked, and it needs Matheus's voice
pass.

## Four low-stakes quests, rewritten twice (2026-08-13)

[`quests/`](quests/README.md). **Rewritten twice on 2026-08-21.** First from the
single `hooks/as-quatro-quests.md` into one file per quest (**that file was
deleted on 2026-08-24** — it was superseded, self-declared redundant, and kept on
disk, unedited apart from a banner, because it was never committed and deleting
it would destroy the only copy). Then **from scratch, in English, on a new brief
— investigation and combat** — after Matheus rejected the parlour quest as
incoherent: it had the coterie work an unpaid night and end in debt, which was a
**mistranslation on our side**, not a design choice. The source read *"o Nikodem
não paga em dinheiro — fica devendo"* and *"a mesa tem um favor a receber do elo
[3]"*: **Nikodem ends that night owing them.** It had been inverted. The four
current quests carry printed stat blocks with book and page — BRAWLER and GANG
MEMBERS (*Let the Streets Run Red* pp.76, 99), MOHAWK PUNKS (*Chicago by Night*
p.347), Guard Dog and Clergy (core pp.373, 371) — and True Faith quoted from core
p.222. The original 2026-08-13 quests were written on Matheus's earlier brief:
one questline per building, low stakes, resolvable in a night, ending in
supernatural ambiguity at most, allowed to touch the wider World of Darkness.
Existing cast only; no person, place or link invented.

**Written and then dialled down the same day, on Matheus's note — "menos
sobrenatural".** The first version gave each quest three open readings (mundane,
supernatural, neither) and left the Storyteller to pick none, and it leaned
occult: a working glyph, a ghost paying a debt, a printed werewolf-territory
modifier offered for the district. Recording what was cut, because the reasoning
is reusable:

- **Cults of the Blood Gods pp.204 and 209** — *fetters* bind the dead to
  objects and locations, and a Ceremony to call a wraith takes "a photo or other
  visual depiction of the wraith or **their signed name**". The loan shark's
  ledger is made of signatures, which made a genuinely elegant anchor. Cut
  anyway: elegant is not the brief.
- **Chicago by Night p.69** — the South Side carries +1 die on Occult and Blood
  Sorcery and **−2 dice on all Resolve**, *"difficult to remain calm in the thick
  of werewolf territory"*, with the Lupines holding Midway. It was offered as an
  explicit decision rather than applied, and is now out of the file entirely. It
  stays worth knowing: the Kettle is southeast industrial and has never been
  declared South Side, so it was always his call, and −2 Resolve is the
  difference between resisting a frenzy and not.

The second version replaced the three open readings with one deliverable mundane
answer plus a one-line loose end. **It was then thrown away too** — "refaça as 4
quests do zero" — and the third version is what is in the file.

### What was actually wrong, and it was not the tone

Both earlier versions had **the same shape four times**: the table investigates
an oddity and learns an explanation. Dialling the occult down does not fix that,
because the defect was structural — four investigations in a row read as one
quest run four times, however good each is on its own. That diagnosis is the
reusable part of this whole episode, and it took two rewrites to see.

**The third version gives each building a different shape**, matched to what the
place already produces:

| Building | Shape | Quest |
|---|---|---|
| Tattoo parlour | **a job** — accept or not, do it well or badly | stand in a doorway for one night in Hoffer's place |
| Church | **a decision** — no dice, no hidden information | Beto has one slot on the list and two names, and asks the table to pick |
| Loan shark | **a pressure** — it happens to them, it is not a puzzle | Frank has decided the players are what is wrong with his buildings |
| Squat | **an offer** — something good is available and costs more than it says | an empty second-floor room whose door bolts |

**Nothing supernatural in any of the four**, and the cost is always social or
economic — nobody dies. **Three of the four end with the table owing somebody**,
which is the district's thesis happening to them rather than being explained at
them; the church is the one where they are the creditor, and is deliberately the
most uncomfortable for that reason.

The Squat quest still never descends. Its payload is now dramatic irony rather
than a mystery: **Anton helps them move in.** He carries a box up the stairs he
did not need to carry, and from that night the gaoler knows exactly where they
sleep. Nothing is planted, nothing hints; the value is entirely retrospective.

### Then: "tem q ser algo q até 4 pessoas possam se envolver sem parecer estranho"

The fourth pass, same day, and it broke two of the four as written — one player
standing in a doorway while three wait, and one player making a decision while
three watch. **A group of four is a design constraint, not a detail**, and it is
sharper in this chronicle than in most: four strangers moving as a block through
six blocks is the most visible thing in the Kettle, with Rick permanently on the
street and Duchesne driving the same three hours.

Two mechanisms, applied per quest and now stated at the top of the file:

- **Parallel posts.** The task decomposes into simultaneous positions in rooms
  that cannot see each other. The tattoo parlour quest is the clean case, and the
  fix came from geography that already existed rather than from invention:
  `places/floor-plans.md` gives the building **three entrances and one windowless
  back room**, which is exactly four posts. Each one gets a different small event
  and nobody is watching anybody.
- **Genuine disagreement.** When the task really is one decision, the scene
  becomes the table failing to agree, and each player is approached separately
  beforehand so they arrive holding different pieces. The church quest is now
  four simultaneous approaches — Lee, a church lady, Rick and Beto each corner
  one character — and splitting in public has its own printed-in cost, because
  that church has no corner to argue in.

The loan shark quest needed no restructuring for party size but gained the reason
it works: **Frank operates from eight to noon**, so nothing can be solved by one
vampire walking up to him, and the whole thing has to run through intermediaries
in short windows. The Squat quest turns the party size into the subject — whether
four people who did not choose each other will sleep in one bolted room, helpless,
through the day.

**The standing rule this leaves behind:** if one player can finish a quest while
the others wait, the quest is wrong.

## The restructure, and four things that were carried twice (2026-08-18)

**No printed or invented fact moved. Five files stopped existing and nothing
they said was lost** — each one was checked against the folder before it went,
and the check is the part worth keeping.

| What went | Why | Where its content lives now |
|---|---|---|
| `MESA.md` | Two derived files carried the same cast, places, clocks and chain | `dossier.md` §1 and §4 |
| `dossier.md`'s ten narrative chapters | Every one was re-rendering a file that owns it — checked chapter by chapter | `districts/`, `places/`, `relations/`, `people/` |
| `hooks/three-threads.md` | Threads 1 and 2 were superseded by `the-hunter.md` and `the-operation.md`; the file said so about itself | Thread 3 became the **fifth quest**, at the club |
| `narration/en/` (12 files) | The table plays in pt-br and nothing consumed the English | git history; the pt-br root is the only copy |
| `relations/map.md`'s spine, link table and dead layer | `the-machine.md` owns the first two; the third was the pre-operation drawing | `the-machine.md`, `the-operation.md` |

**The fifth quest invents nobody.** Ybarra bought-and-sincere, the car Jie Lin
will not mention, and Braden who will recognise what the players are were all
already in `people/` and in *Sideways* on the map. What is new is the shape —
**uma troca**, four posts that all see each other, which is the inverse of the
parlour quest — and the note that buying Ybarra works and changes nothing, which
is the one thing a table will get wrong on its own.

**And the language rule turned out to be symmetric.** Rule 4 has always said
never to assume a pt-br file is a translation of its English neighbour, because
`b4822eb` deleted a chapter that way. Diffing the twelve narration pairs before
deleting the mirror found the same failure pointing the other way: the **English**
`chicago-period.md` had 130 lines and seven headings against the Portuguese
file's 66 and four, with three sections — *What to say instead*, *The one Chicago
problem, and the fix*, *One dial with a real date on it* — that existed in no
other file. Matheus read them and judged them not worth carrying over, so they
went with the folder; the finding stands regardless of that call. **Diff the
headings before assuming a pair is a pair, in either direction.**

The other check that ran before the deletion: every printed page citation and
every verbatim English quote in the mirror was searched for in its pt-br twin.
Four quotes appeared only in English, and all four were re-quotations of
`districts/district.the-kettle.md`, which is still their source.

**`narration/provenance.md` was kept rather than folded into this file.** It is
pt-br and scoped to what the narration text states, infers and invents, which is
a different question from the printed/invented line this document owns. This
document remains the single copy of *that*.

## Session 1, and what it changed in this document's terms (2026-08-23)

Session 1 was played and recorded from Matheus's raw log
([`sessions/001-dossie.md`](sessions/001-dossie.md), kept on disk as the source)
into [`sessions/001-the-fourth-presence.md`](sessions/001-the-fourth-presence.md).
Three things belong here rather than in the record.

**Nothing was invented to write it up.** Every mechanic the night touched was
already printed and was looked up rather than reasoned about: **Prowess**
*(Potence 2, core p.264)* for the elbow, **Vampiric Mending** *(core pp.218-219,
with the Blood Potency table on p.216)* for repairing it, **Feeding from Other
Vampires** *(core p.213)* for what the coterie's mutual drinking did and did not
achieve, and **Blood-Stained Love pp.11-12** for the fact that biting each other
is *"a very quick way to a mutual Blood Bond"*. The last one is worth flagging:
the table did something the chronicle had not planned for, and the corpus had a
book about it. That is the third or fourth time a printed rule has turned out to
be better than the invention that would have replaced it.

**A stale line was found and fixed while propagating.**
`people/person.anton-reyes.md` still said the cell was *"the sealed room past the
water under the Foundry"* — a survivor of the wrong-building invention recorded
two sections above, which was corrected everywhere else on 2026-08-13 and in
that one sentence was not. It now says the Squat and says why it used to say
otherwise. *The correction had been made in the files anybody would check and
missed in a paragraph nobody re-read, which is the failure mode this document
exists to catch.*

**A written rule turned out never to have been tested, and did not survive its
first test.** The chronicle's position was that *the bowl only hears what is
inside it*, which is what made the shark unreachable. The vision found him on the
first attempt. What replaced it is Matheus's own formulation and is better: **she
does not listen to the place, she becomes it** — the *Shivers* of *Disco
Elysium*. There is no distance from a thing you are, so the limit is not range,
it is opposition; and exactly one thing in this chronicle has proved able to
oppose her.

## Session 1's record was wrong for a day, and the correction is the interesting part (2026-08-24)

The first write-up of session 1 described **two** visions — a "first" in session 0
and a "second" in session 1 — and built a comparison table between them. **There
has only ever been one vision.** Matheus said so in one line and it took the
whole structure with it.

**Where the error came from is worth recording, because nothing in the repo could
have caught it.** `sessions/000-session-zero.md` said the Malkavian *"teve a
primeira visão"* at the club, and `dossier.md` said *"a Malkaviana sentiu três
presenças"*. Both were written on 2026-08-13 from the **plan** —
`hooks/the-blood-trade.md` §1 contains a prepared read-aloud in which she
senses three and misses the shark, and that text is genuinely good, so it read as
a report of play rather than as a proposal. It was then cited by four other
files. **A planned scene and a played scene are indistinguishable once they are
written in the same voice**, and this repo has no equivalent of the fingerprint
check for prose.

The rule that comes out of it, and it is cheap: **mark prepared narration as
prepared, at the point of writing, not later.** The prepared vision now carries a
banner saying it was never used. Everything downstream — the stub, the dossier,
the shark's file, the control sheet — has been corrected, and the
`~~struck-through~~` row in the session-0 stub is deliberate: it says *this never
happened* rather than quietly vanishing, because four files had already believed
it.

**Three other things were corrected in the same pass, all from Matheus's answers
of 2026-08-24:** sessions 0 and 1 are **one night**, so Duchesne's step-1
photograph had not happened and now happens over an emptied alley; Rick's
sighting is **not** the alley but five strangers entering the Squat with Anton and
Renee; and `place.the-squat.md` said Anton *"does not live here"* while his own
frontmatter, the floor plans and a chapter heading all said the ground floor is
his. The nightclub was moved **north and out of the basin**, which is a
retcon rather than a correction; what lies south is deliberately left open.

**One thing was invented at the table and is now written down:** the **iron bar
across steel door 1**, barred from the dry side. It closes a hole nobody had
noticed — the water stops mortals and does nothing to vampires, so until session 1
there was no barrier at all against the only creatures able to cross fifteen
metres of it. **The cell is now locked from Cal's side.**

## Getting ready for session 2 — six decisions and a data-integrity fix (2026-08-24)

Matheus answered the open questions blocking session 2 in one pass. Recorded
here because five of the six are inventions or best guesses, not readings of a
book.

**Printed/decided, not invented:** Matt Hoffer was one of session 0's muggers
and is dead — links 1 and 2 in `relations/the-machine.md` are marked broken,
and `people/person.matt-hoffer.md`'s status changed. The shark is a full
vampire, Ventrue *(**clan superseded 2026-08-25 — Lasombra**; the "full vampire,
not thin-blood" half stands)*, not a thin-blood with `Catenating Blood` — a fact
about an invented character, so it is a decision rather than a printed reading,
but not a guess. Leona's clan is Toreador.

**Invented, and marked reversible:** Who Embraced Cal is unknown; the best
guess, reasoned in `people/person.the-shark.md`, is an anonymous, now-gone
sire rather than the shark himself — Cal is a thin-blood, and a vampire with
enough standing to be a government asset is an unlikely accidental sire of one.
*(Said "a Ventrue" until 2026-08-25; the argument never depended on the clan.)* This keeps the operation **exploitation**, not creation, which was already
its stated character before the question was raised. Overturn it if Matheus
disagrees; nothing downstream depends on it being right, only on it being
marked as a guess.

**A correction to the record, not a new fact.** The vision's fourth contact was
recorded as two failed attempts (`sessions/001-the-fourth-presence.md`,
`people/person.the-shark.md`, `hooks/the-blood-trade.md`, `dossier.md`,
`chronicle/CLAUDE.md`). Matheus's clarification: it was **one roll with two
dice failing**, not two separate attempts. All five files corrected; the raw
log `sessions/001-dossie.md` was left untouched because *"(two failures)"* is
genuinely ambiguous between the two readings and the rule here is never to
silently correct the log.

**The player characters got names.** All five now have entity files in
`people/` — Zwei (Luana), Leona (Clara, clan now Toreador), Jonas (Jupiter),
Andreas Maller (Abel), Leonor Sinclair (Sofia) — with predator type, Blood
Potency, Hunger and Humanity for four of five. Andreas's predator type,
**Trapdoor**, is a guess: his concept, *"he only eats men,"* has no printed
gender-based Prey Exclusion, and Trapdoor was picked because it carries no
Humanity modifier (matching his stated Humanity 7) and its Obfuscate option
matches what he already demonstrated in play. Leonor Sinclair's predator type
is the one field still open across all five. Her background, previously
sitting in `sof.md` at the repo root, is now also in her entity file; `sof.md`
itself was left in place rather than deleted, since nobody has confirmed the
migration is complete.

**A pre-existing bug, found while touching these files, fixed alongside them.**
Two unrelated things, both caught only because this pass touched the same
files:

- `people/person.cal-bremer.md` carried two full extra entries — Jon Bailey's
  and Justin Kucharski's — appended after Cal's own, a leftover from the
  original `mortals.md` split (see the entry above on the descriptions of
  2026-08-11). Both people already have their own complete, correct files;
  this was pure duplication, not a second copy of anything missing elsewhere,
  and it has been trimmed.
- Four files cited **links [15] and [16]** for the Hoffer scenario —
  `dossier.md`, `sessions/002-control-sheet.md` *(itself deleted 2026-08-25)*,
  `hooks/the-four-buildings.md`,
  and `quests/quest.loan-shark-paul-sent-me.md` §8 — when `relations/the-machine.md`
  has always numbered those two links **1 and 2** (15 and 16 are Hoffer's and
  Rick's *rungs*, a different numbering from the same file). `chronicle/CLAUDE.md`
  and the quest file's own provenance footer had it right the whole time, which
  is how the mismatch went unnoticed. All four fixed.

## Anton and Renee got a past, and it was already implied (2026-08-24)

[`relations/the-first-two.md`](relations/the-first-two.md) — a new relations
file, the district's third web after the mortal chain and the operation.

**It began as an audit rather than an invention.** Three facts had been on the
page for months and nothing had asked why they were true at once: Anton and
Renee are **both Caitiff**, **both Grim Reapers**, and arrived **about two years
ago** — at generations **12 and 13**. The generations already said sire and
childe; nobody had read them.

**Invented here:** Anton's mortal trade as a **night care aide**; the shark
recruiting him **for that skill** rather than siring him, because the §3
specification in `relations/the-operation.md` is a nursing job; Renee's mortal
trade in **benefits administration** and her fall; and **Anton siring her from an
interrupted feeding**. Nothing outside those two people — no new person, place or
link elsewhere.

**Three printed readings did the structural work**, and all three were pulled
from the corpus at their cited page rather than from memory:

- **The Bond cost nothing.** `Compel` and `Cloud Memory` are both **Dominate 1**
  and both cost `Free` *(core p.256)*. Three nights of a one-word command is a
  completed Bond *(core pp.233-234)*. Matheus's instruction was "Dominate with
  ease, three consecutive times"; the book made it cheaper than either of us
  assumed — **not one Rouse Check**.
- **The gaps are printed, and they are a route in.** Cloud Memory: *"No new
  memories are formed and if pressed the victim realizes they have a few minutes
  missing."* Anton has three, and has never been pressed. That is an
  investigation thread the rulebook supplied.
- **The thrall limit leashes the shark.** *"A regnant can have as many vampire
  thralls as they have dots of Blood Potency"* — so the count of Kindred he holds
  is a floor under his Blood Potency, which is why everyone else in the operation
  is held with money and fear.

**And no rule had to be bent for him to do it.** *"Nothing prevents a vampire
employing a Bond against a vampire of lower generation"* *(core pp.233-234)*, and
the generation penalty that would have protected a descendant belongs to
**Ancestral Dominion** *(Player's Guide p.74)*, a different power for blood
descendants only. Plain Compel against a vampire is just a contest.

### The clan was chosen on mechanics, not flavour

> **SUPERSEDED 2026-08-25 — Lasombra.** Kept in full because *why this was
> rejected* is the most useful thing in the entry, and because the third bullet
> below **predicted its own reversal in writing**. See the 2026-08-25 entry at the
> end of this file.

Matheus narrowed the shark to **Ventrue, Ventrue *antitribu*, or Lasombra** and
left the pick open. **Ventrue**, on three grounds:

- **The Bane is a diet.** *"When a Ventrue drinks blood from any mortal outside
  their preference… the blood taken surges back up as scarlet vomit"* *(core
  p.102)*. He is locked by his own Blood to one food, running an operation whose
  whole mechanism is locking another vampire to one food. *He does not experience
  a controlled diet as cruelty because he has never had anything else.*
- **The clan's own Dominate note is the scene, in order:** *"a Ventrue may command
  a mortal to bare their neck, or use Dominate to erase all memory of a feeding"*
  *(core p.102)*.
- **Lasombra was rejected on a printed collision.** Their Bane *(Player's Guide
  p.29)* puts a **Technology test at Difficulty 2 + Bane Severity on making a
  simple phone call**, because microphones distort their voice. The shark's
  defining trait in this chronicle is that he is *a voice on a telephone*. The
  unphotographable half is a genuine loss — worth remembering if the club's four
  cameras ever matter — but it fights an established fact. ***Antitribu*** was
  rejected for importing Sabbat politics, which the chronicle's brief excludes.

> **Both objections held, and both were answered rather than overruled
> (2026-08-25).** The phone collision was real — so **the established fact was
> changed**, not ignored: he is no longer *a voice on a telephone*, he is a pager
> and a bound mortal with a call box. And *"worth remembering if the club's four
> cameras ever matter"* was written **the day before session 1's record was
> revised to show Andreas counting them.** They mattered. The Sabbat objection was
> answered by Matheus's rule that **nobody in the chronicle knows what a Sabbat is
> except the shark** — biography, never a faction. *(That was argued at the time as
> keeping the no-sect-contact brief intact. The brief ended later the same day; the
> rule about the word still stands on its own.)*
>
> ***A rejection note that names its own falsifier is worth as much as the
> decision it rejected.*** This one did, and it took a day to fire.

**His palate is deliberately not chosen.** It is the one detail that would make
him a person rather than a procedure.

### Who Duchesne actually burned

**Cal's sire** — an absentee who Embraced him, walked away, and three years later
was simply the nearest vampire on the trail. This **replaces** the reversible
guess recorded in the section above (*"an anonymous, now-gone sire"*) with a
named position in the existing cast rather than a new NPC, and it was checked
against `quests/quest.main-the-athanor.md` first: that file says Cal has *"no
sire, nobody to explain what he had become"* in two places, and **that stays
literally true** — he met her once, on the night of the Embrace, and never again.

The payoff is causal, not sentimental: **Duchesne's hunt orphaned Cal**, and an
unsupervised thin-blood alchemist with nobody's protection is precisely what the
shark needed to find. *He created the conditions for the operation that now pays
him.*

**Left open on purpose:** whether Cal knows a man in this district burned his
sire, and could name him — it arms or disarms the endgame, so it belongs with
Duchesne's five endings. And **who Embraced Anton**, and why the Kettle keeps
producing abandoned Caitiff: Anton, Cal, and five player characters is **four
abandonments in three years**, and this pass deliberately does not explain it.

## The shark became Lasombra, and a clan decision was reversed inside a day (2026-08-25)

**Matheus decided Ventrue on 2026-08-24 and Lasombra on 2026-08-25.** Recorded as
a **reversal, not a correction** — the Ventrue reading was not wrong, it was
outargued, and the distinction matters because this document's job is to say which
facts are load-bearing.

**What made the change nearly free**, and it is why it could be made a day later
without unpicking anything: **the only thing the shark had ever been shown doing
was Dominate**, and Dominate is in-clan for both *(Player's Guide p.29)*. The Bond
over Anton, the thrall limit, the operation, the product and the session-1
shutdown all survive untouched. **The clan line had been doing thematic work, not
mechanical work** — which is worth noticing generally: a fact that nothing depends
on is cheap to change, and a fact that looks equally central but has fifteen
dependents is not.

**What it bought:**

- **An authorial choice became a printed one.** *"He has never set foot in the
  Kettle"* was a writing decision wearing a character's clothes. The Lasombra Bane
  — *"Anyone seeing the reflection or recording (live and otherwise) of a Lasombra
  vampire can instantly recognize them for what they are"* *(Player's Guide p.29)*
  — makes it a property of his Blood. **And session 1 had already supplied the
  counter**: Andreas spent that scene counting the club's four cameras, for his own
  reasons, the night before the decision.
- **A judgement call became a mechanic.** Matheus's constraint that the police case
  could not be bought overnight needed a reason. The same Bane: *"making a simple
  phone call requires a **Technology test at Difficulty 2 + Bane Severity**"*. At
  Blood Potency 1 that is Difficulty 3, and **it rises with his power** — so his
  reach and his strength run in opposite directions.
- **The Sabbat question answered itself on the calendar.** The accession is *"almost
  five years since Prince Kevin Jackson agreed to recognize the Lasombra"* *(Chicago
  Supplement — The Folios Follow-up p.142)*, from V5's late-2010s present, so
  roughly 2016–17. **This chronicle is 2002.** No antitribu argument was
  needed; the era supplies it.

**What it cost, and it is recorded because it was real:** the Ventrue-Bane
paragraph — a vampire locked by his own Blood to one diet, running an operation
that locks another vampire to one diet — does not survive, and neither does the
parked open question of what his palate was. The replacement is colder: *an asset
whose product is data, and who cannot himself be recorded.*

**A printed rule beat an invention for the fourth time in this document.** The
proposal was to run the operation's upward channel on **Dominate** — precise
wording, relayed by a ghoul. The printed text rules it out: `Compel` needs *"eye
contact"*, and `Mesmerize` *"must be carried out immediately"* and **"must not
contain any conditional actions ('…if you see Henry, give him the document')"**
*(core p.256)*, which is the exact use case, printed as the thing it cannot do.
**What does the job is a Blood Bond** — three nights from the vein, standing
loyalty, no roll, nobody present *(core pp.233-234)* — and the printed cap is on
*vampire* thralls, so a mortal ghoul does not compete with Anton for the expensive
slot. *The invention was more complicated and weaker than the rule.*

**Invented on top of it, 2026-08-25:** the ghoul, the numeric pager and the call
box — though the pager is **derived** rather than invented, since the Bane's stated
problem is his image and his voice and a numeric page carries neither. Also
invented: his access to the police file, and the **Sabbat misreading** of it (a kill
left where it fell, no cleanup, plus a Malkavian who reached for him first, read as
a pack taking territory). *He is wrong, and he is the fourth person in this
chronicle to reason correctly from real evidence to a false conclusion — after
Duchesne, Renee and Nikodem, and the only one of the four with resources.*

**Standing rule from the same day:** **nobody in this chronicle knows what a Sabbat
is except him.** It is his biography, never a faction, and the word appears in no
scene. *(Argued at the time as keeping the no-sect-contact premise untouched. That
premise ended later the same day — see the last entry in this file — but the rule
about the word survives it: what comes to the Kettle is the Camarilla, and nobody
there has reason to say "Sabbat" aloud.)*

**Superseded and deleted on adoption:** `people/the-shark-clan-question.md`, the
working file that argued this. It carried its own instruction to be deleted once
decided, the way `docs/restructure.md` does. The surviving reasoning is
`people/person.the-shark.md` §§1–2 and this entry.

**Files changed:** `people/person.the-shark.md` (rewritten), `people/README.md`,
`dossier.md` §1 and §4, `chronicle/CLAUDE.md` §5 and §6,
`hooks/the-blood-trade.md`, `people/person.zwei.md`,
`sessions/001-the-fourth-presence.md`, `relations/the-first-two.md` §2,
`relations/the-operation.md` §2 and its decisions log.

> **And the sweep was run twice, because the first pass missed three files.**
> `grep -rn "Ventrue" --include=*.md chronicle/` after the first pass still found
> the shark named Ventrue in `the-first-two.md` and twice in `the-operation.md` —
> the two `relations/` files, which are the **source** for `people/` under this
> folder's rule 1, and therefore the worst possible place to leave it stale.
> **The entry above had already asserted the grep came back clean before it had
> been run.** Corrected. *Stating a check's result before running it is the
> failure the root guide's last section is entirely about, and it happened here in
> the same commit that documents it.*

**Remaining `Ventrue` matches are all legitimate:** **Leonor Sinclair** is a player
character and a Ventrue; `player-guide/character-creation.md` lists every clan;
and the historical entries above deliberately record the superseded decision.

## The police file went to the wrong network, and a free zone stopped being a blindfold (2026-08-25)

**Matheus's correction, and it caught a plausibility error I had already built two
sections on.** Verbatim:

> *"He won't act now because it does not make sense for him to be simultaneously a
> government asset operating rogue on a bad neighborhood and has access to files
> from the local police department. **The files will hit another node, on another
> network: Camarilla.** The Camarilla must have rigged most of the police
> departments in Chicago in this era."*

**The error:** the day-between interlude had the **shark** reading the homicide
file and arranging its burial, on the strength of his `affiliation: government
asset`. That conflates two networks. **A federal asset does not pull a homicide
report out of a Chicago precinct** — wrong jurisdiction, wrong plumbing, and asking
is precisely how an asset gets burned. *The frontmatter field was doing work it
could not support, and nothing in the file had asked it to prove it.*

**The fix is printed.** The Camarilla's own core description *(pp.49-51)*: *"Their
pawns are placed in banking and in Congress… **masters of disinformation,
propaganda, and blackmail, never leaving a loose end untied for long**."* A file
recording an exsanguinated body with punctures at the neck is a Masquerade loose
end by their own definition.

**And it repaired a hole in the district's premise that nobody had noticed.** The
Kettle is a free zone: *"The Ivory Tower drew a line around the worst piece and
walked away"*, and the chronicle's brief is **no sect contact, ever**. The
unexamined assumption was that a free zone means the Camarilla stops *seeing* it.
**It does not. It is a jurisdiction, not a blindfold — they agreed not to come, not
to stop reading**, and the Masquerade is sect-wide.

> **CORRECTED THE SAME DAY, and the correction is the important part.** The
> paragraph here originally argued that tidying the file *protects* the
> no-sect-contact premise, because a Camarilla that quietly untangles the Kettle
> never has to set foot in it. **Matheus rejected that, and he was right:**
>
> > *"the consistency of the world can't be superceded by the initial rules of the
> > chronicle: no-sect-contact was a way to introduce the world, but the players
> > made such a mess that the Camarilla is bound to notice and act. They will surely
> > send someone in the way of the Kettle once word reaches them of an 'unusual
> > file' with the usual characteristics. Even if they on the mortal side of things
> > make it go away. **Especially, even.**"*

**Two errors in one, and they are worth naming separately.**

**First, a design error.** I treated an opening premise as a constraint to be
protected, and built an argument to preserve it. **The premise was a way to
introduce the world, not a law about how the world behaves.** When a setup rule and
world consistency disagree, consistency wins. *Defending the premise made the world
smaller and less believable, which is the opposite of what the premise was for.*

**Second, a logic error, and it was there in Matheus's original idea all along.**
Burying the file is not the end of a process. **It is the first step of one.** You
do not quietly kill a homicide file unless you already suspect what is behind it —
so somebody read it, understood it, and now has a question that mortals can no
longer be allowed to ask. *The cover-up is the alarm.*

> **Corrected 2026-08-26: there is no Prince of Chicago in 2002.** The paragraph
> below is the reasoning as it stood on 2026-08-25 and is kept as the record. The
> printed chain and the replacement argument are in *The year is 2002, and Chicago
> has no Prince* further down this file.

And the Prince is personally
answerable for it *(Camarilla p.100: "the Justicars do not look to those who broke
the Traditions, but to the Prince who was supposed to enforce them")*.

**The free zone makes it worse rather than better.** Normally the Prince asks
whoever holds the territory. **Nobody holds a free zone.** There is no one to ask
and no one to blame, so somebody has to physically come and look.

**So: the Camarilla sends someone into the Kettle.** Timing and who are Matheus's;
three options are laid out in `sessions/001-interlude-the-day-between.md` §6.5, with
a watcher rather than an enforcer recommended for first contact. **The
no-sect-contact premise is over, deliberately, and `chronicle/CLAUDE.md` §6 now says
so as a standing rule** so that no future instance tries to defend it again.

**What it bought at the table, which is more than the plausibility fix:**

- **The shark no longer acts.** He braces to arrange a burial and **finds it already
  done**, and can rule out his own side because a federal hand on a Chicago homicide
  leaves federal fingerprints. **His cover was that nobody watches the Kettle, and
  he has just watched that not be true.** *Worse for him than anything he could have
  arranged, and it costs no scene.*
- **Three men now watch the same event and all three are wrong.** Duchesne reads it
  as the neighbourhood being bought — money is the mechanism he can see, and he
  collects for the book himself. Nikodem reads it as the shark protecting him, and
  will be more loyal for a protection he never received. The shark reads it as a
  pack drawing Camarilla eyes onto his athanor. **Nobody in the Kettle did it.**
  *That is Duchesne killing the wrong vampire and Renee inventing a licensing board,
  now happening to all three tiers of the machine at once.*

**The pager number was created the same day at Matheus's instruction:**
**`(773) 604-2318`** — 773 being Chicago's non-Loop area code since the 1996 split,
so period-correct for a 2002 south-side basin. Invented with it: the three-step
protocol (page, callback number, one status digit — `1` routine, `4` money, `7` a
problem, `9` stop everything), and the fact that **nothing about the digits marks it
as a pager; the tell is behavioural.** *It is the only portable piece of the
operation — the cellar cannot be carried and the shark has no face, but seven digits
fit in a pocket.* **Reaching it is deliberately far-fetched for now**, and Nikodem
is the only plausible holder. **The ghoul who carries the voice has a job and no
name**, left open on purpose.

**Files changed:** `districts/district.the-kettle.md` (new section),
`people/person.the-shark.md` §§4-5 (§5 rewritten),
`sessions/001-interlude-the-day-between.md` §1 and §§6.4-6.7 and §7,
`chronicle/CLAUDE.md` §6 (two new standing rules).

## The year is 2002, and Chicago has no Prince (2026-08-26)

**Two changes on the same day, and the second one fell out of the first.**

### The year

**Matheus fixed the year at 2002**, replacing the 2026-08-13 decision of "early
2000s, no later than 2005". Every file that stated a year was updated, from `dossier.md` and the five quests down to the pt-br narration.

**Three passages were not substitutions and had to be rewritten**, because the
argument was built on the date rather than decorated with it:

| Where | What changed |
|---|---|
| `relations/the-operation.md`, `quests/quest.main-the-athanor.md`, its handout | Core p.360 dates the Masquerade's collapse *"after 2004"*. **That used to be "right now" and is now two years in the future.** The Second Inquisition is not being born in 2002; it is being thought of. The War on Terror is fourteen months old. Core p.364's *unapproved, badly briefed* tone fits better at this date, not worse |
| `narration/chicago-period.md` | **The copper was wrong and this is a real world fact, not a detail.** That file said *"o cobre está no auge"* and cited the mid-2000s price spike as the reason people strip metal out of buildings. **In 2002 copper is near a fifteen-year low; the spike starts at the end of 2003.** So Beto's crew do not strip metal because it pays well. They do it because there is nothing else. **The district gets poorer with this correction, which suits a place that cannot pay its debts** |
| same file | The foundry closed in 1994, so in 2002 it is empty eight years and stripped three, rather than eleven and six |

*The Squat's rent date and the bank's closing date were already relative or
early enough to survive; nothing else moved.*

### Chicago has no Prince, and three files said otherwise

**This was found by the check `wip-daytime-networks.md` demanded before naming
any Camarilla character, and it returned more than the question asked for.**

**Printed chain, all four links:**

| Printed | Source |
|---|---|
| Lodin held the throne over a century *"until Lupines destroyed him"* | Chicago by Night pp.206-209 |
| The Lupine War is **1993** | Folios Follow-up p.93, p.102 |
| *"Though the Primogen Council ruled without a Prince's presence for a decade, the chaos of the Second Inquisition and the Beckoning allowed Lodin's childe Joseph Peterson to claim the throne"* | Chicago by Night pp.206-209 |
| The Second Inquisition's decisive move is dated *"after 2004"* | core p.360 |

**2002 is inside the interregnum with room to spare.** The council rules, and
there is no Sheriff and no Scourge either, because both are the Prince's officers
*(Camarilla pp.104-106)*.

**What it broke.** Three files argued that the buried police file is a problem
*because the Prince is personally answerable for a Masquerade flicker* *(Camarilla
p.100)*. **The quotation is accurate and the application was wrong** — there is no
Prince in this city in this year. Corrected in `districts/district.the-kettle.md`
and `chronicle/CLAUDE.md` §6; the interlude's version is listed as an edit in
`sessions/001-interlude-the-networks-above.md` §7 rather than applied, because
that file is still proposed.

**The conclusion survived and got better.** With a Prince, a Masquerade problem
has an owner who can be leaned on and who can order somebody into a free zone.
With a council it has none. **So somebody still has to come and look, and nobody
can be sent** — whoever comes, comes for their own reasons.

**One consequence was newly forced and is flagged rather than assumed:** the
Kettle's free-zone designation must have been a **council** act, since there was
no Prince to make it. The mechanism is printed *(Camarilla p.114)*; only the actor
changed.

**And one printed option died.** Interlude §6.5 offered *a Sheriff or a deputy* as
one of three things the Camarilla might send. **There is no Sheriff in a city with
no Prince.** An Archon became *more* plausible instead, because *Camarilla* p.100
has the Justicars looking to a Prince who does not exist.

### Hazel Mroz, and what is invented in her

**Matheus chose the shape** — a Nosferatu with a ghoul in the morgue — from three
options on 2026-08-26. **Everything else about her is invented and reversible**,
including the name: `people/person.hazel-mroz.md`, and Dennis Kubiak, her
technician, inside it.

**Printed and load-bearing:** the Nosferatu Bane, which is why she needs a living
person to stand in the building she used to work in *(core p.84)*; the Blood
Bond's standing, conditional loyalty with nobody present *(core pp.233-234)*; the
Chicago Nosferatu's decay after the Lupine attack, which is why she does not tell
her own clan *(Folios Follow-up p.150)*; and the Ventrue spheres of the
interregnum *(Folios Follow-up p.183)*.

**That last one is why the chain can be invented at all.** The printed list of who
held what during the interregnum names business, crime, press and the fire
department. **Nobody printed holds the police.** The seat she sells to is empty in
the source, so filling it contradicts nothing.

**No printed Chicago Kindred was used.** Damien, Khalid, Capone and Kevin Jackson
were all read and all left alone; naming any of them would have asserted a
position in 2002 that the books do not state.

### Files changed

`dossier.md`, `districts/district.the-kettle.md`, `chronicle/CLAUDE.md` §§1, 5, 6,
`chronicle/README.md`, `people/person.the-shark.md`, `people/appearance.md`,
`places/floor-plans.md`, `narration/chicago-period.md`,
`relations/the-operation.md`, all five quest files, the main quest's handout,
`sessions/001-interlude-the-day-between.md`, and this file. **Added:**
`sessions/001-interlude-the-networks-above.md`, `people/person.hazel-mroz.md`.
**Deleted:** `wip-daytime-networks.md`, on its own terms — its frontmatter said to
delete it when the daytime work landed, and the work landed.

## The day between was adopted (2026-11-14)

Matheus adopted
[`sessions/001-interlude-the-day-between.md`](sessions/001-interlude-the-day-between.md)
before sketching session 2. It is now canon. **It was never played**, because the
coterie slept through it, so it stays marked as prepared material.

**Printed in it:** the Foundry's *"curious teenage wanderers"* *(Toolkit p.28)*;
the feeding table, where *"Includes licking wound closed"* is attached to a sip
and is **not** attached to *"Human drained and killed"* *(core p.212)*; feeding
from a vampire at one for one *(core p.213)*; the Squat's −1 Difficulty *(Toolkit
p.34)*; El's +1 Dexterity and the badly made El that degrades it *(Blood Sigils
p.74)*.

**Invented in it (2026-08-25):** the find, the police response, the coroner's
reading beyond the missing blood, three nights of policing, the buried case,
Nikodem's trip down the tunnel, and every reaction in its §4 and §6.

**Two claims were corrected on adoption**, because both were already known to be
wrong:

- **§4, the shark.** It said he slowed the case himself within seventy-two hours.
  The same file's §6.4 had already moved the file to the Camarilla's network on
  Matheus's fourth pass. Now he does nothing visible.
- **§6.5, the Prince.** It argued from *Camarilla* p.100 that the Prince of
  Chicago is answerable. There is no Prince in 2002 (see the 2026-08-26 entry
  above). The option table was replaced with a pointer to the corrected one in
  `001-interlude-the-networks-above.md` §6. **That file is still proposed.**

**Files changed:** the interlude itself; `001-interlude-the-networks-above.md` §7
(one row marked done); `places/place.the-foundry.md`; `hooks/the-hunter.md` (rungs
1-3 marked fired, and a new **rung 3½, the buried case**); `dossier.md` §1 and §3;
`chronicle/CLAUDE.md` §5; and a *day between* section in thirteen person files:
Matt Hoffer (`found:` in frontmatter), Duchesne, Nikodem, Rick, Beto, Ybarra, Jie
Lin, Braden, Renee, Cal, Jon Bailey, Lee Pan and Justin Kucharski. **No link in
`relations/` changed.** Donte's link [11] fraying is described in the interlude
only, because a fray is not a break.

## The audit, and history moved out of the play files (2026-11-17)

An audit of the whole folder (`../docs/audit-2026-11-17.md`) found nine places
where copies of a fact disagreed, and that the files Matheus reads before play
were carrying their own change history. Four commits followed: the nine
conflicts fixed; `hooks/the-four-buildings.md` merged into the place files and
`places/README.md`; one cast table, in `dossier.md` §4; and the decided Hoffer
branch removed from the loan-shark quest.

**What moved out of `dossier.md`,** so it is recorded here and nowhere else:

- **Settled decisions, struck through in "Decisions that are yours".** Hoffer
  was one of the muggers and is dead (2026-08-24). Cal's sire is a best guess,
  not the shark, invented and reversible (2026-08-24). The shark is a full
  vampire, Ventrue on 2026-08-24, reversed to Lasombra on 2026-08-25. Leona is
  Toreador, and four of the five have full stats (2026-08-24). Each is in its
  own entity file.
- **Dates on live facts.** Session 1 was played 2026-08-23 and its record
  revised 2026-08-24. The interlude was adopted 2026-11-14. The free-zone premise
  started ending 2026-08-25. The Camarilla clock was armed 2026-08-25. The quests
  were rewritten 2026-08-21.
- **Where some open questions came from.** Several were carried in from
  `wip-daytime-networks.md` on 2026-08-26 when that file was deleted, and the
  Camarilla menu was corrected for a city with no Prince the same day.
- **The footer's history.** `MESA.md` was merged into the dossier on
  2026-08-18. Both control sheets were deleted (2026-08-24 and 2026-08-25).
- **A stale note:** Leonor's background "sits in `sof.md`". That file is gone
  and the background is in `people/person.leonor-sinclair.md`.

Two rows in §1 were rewritten rather than flagged as stale: the bodies row (one
was found Tuesday, one is on the roof) and Rick's row (he shouted at the tape on
Tuesday). The dossier used to keep them unchanged "as the record of session 1";
the session record already is that record.

## The old quests were scratched, and four were written for session 2 (2026-11-17)

Matheus: *"scratch all the quests except the athanor. make four new ones"*, and
then *"the quests need to be useful for the upcoming session."*

**Deleted**, and in git history: *Wet Ink*, *No One Keeps a List*, *Paul Sent Me*,
*Nobody Gets Searched*, *The Car Jie Lin Won't Mention*, and their five handouts.
They were written before the day between, for a district with no police.

**What went with them, and is open again:** the nightclub quest had invented
**what Ybarra's unclosed case is** (a missing woman, eleven months ago). That is
gone. What stays is what was there before it: Jie Lin will not tell Ybarra about a
car (`people/person.jie-lin.md`, `relations/`).

**Written:** four quests, all set on the night of session 2 (Tuesday, the first
night of police):

| Quest | Printed in it | Invented in it |
|---|---|---|
| *The Tuesday Meal* (church) | True Faith (core p.222); the church's cast and hunting rule (Toolkit p.26); BRAWLER (Let the Streets Run Red p.76) | Nikodem sending two men for Lee tonight; the roof in Lee's photo; the lady's rating of 2 |
| *Under the Pour Floor* (Foundry) | the galleries and the sound rule (Toolkit p.28, via `floor-plans.md`); GANG MEMBERS (LSRR p.99) | the hatch; the Noise count; three thieves from outside the Kettle |
| *The Back Room* (parlour) | the parlour's hunting rule and hours (Toolkit p.35); Elevate (Blood Sigils p.74); BRAWLER | Ybarra's interview list and times; the thin wall; Frank's "full of squatters"; the man on El running in |
| *Make Me Like You* (club) | Ghost in the Machine, Obfuscate 3 (core p.262); ghouls arrest ageing (core p.234); the club's hunting rule (Toolkit p.31); BOUNCER (LSRR p.76) | the tape rotation, the office and lockers; Braden taking the tape tonight |

**Two rules were checked against the corpus text before use**, not taken from
memory: *"arrests the aging process"* (core p.234) and Ghost in the Machine's
effect on recordings (core p.262). **The second one is why Andreas is on the
club's tape**: Obfuscate 2 does not reach recordings.

**A first draft was set across two weeks and was wrong for the brief.** Matheus
corrected it: the quests must be useful for the next session. One draft quest,
*A Week Behind* (loan shark, days 5-10), was dropped before it was ever committed.

**Files changed:** `quests/README.md`, `quests/handouts/README.md`,
`quests/quest.main-the-athanor.md`, `sessions/002-prep-the-first-night-of-police.md`
(§6's beats now point at the quests), `dossier.md` §2, `chronicle/README.md`,
`chronicle/CLAUDE.md`, the root `CLAUDE.md`, `districts/district.the-kettle.md`,
`hooks/the-blood-trade.md`, `relations/the-machine.md`,
`people/person.bastiano-ybarra.md`, `places/floor-plans.md`,
`sessions/001-interlude-the-day-between.md` (two pointer lines removed), and
`docs/audit-2026-11-17.md` (two items now moot). **No link in `relations/`
changed.** Two quests offer one (Jie Lin's queue, giving Braden Blood), and both say
that needs Matheus's decision first.

## A quest for the flooded basement (2026-11-20)

Matheus: *"make a quest if they decide to further probe into the flooded basement.
It is my hunch that Andreas is going to try to get down there and open the door or
find another way through it."*

**Written:** [`quests/quest.squat-the-other-side-of-the-door.md`](quests/quest.squat-the-other-side-of-the-door.md).
It is the main quest's Act IV route C, written as one night for a table that
reaches Cal before Acts I to III. The main quest's route C row now links to it.

**Printed in it:** Cal's want (Toolkit p.17); `Lifelike` (core pp.183-184); the
Athanor Corporis diet (Blood Sigils p.73); El, sanguine mortal blood and badly made
El (p.74); the glossary (p.8); feeding off the alchemist (p.80); the Squat's heroin
line (Toolkit p.34); BRICKS (LSRR p.150, with the main quest's Disciplines).

**Invented in it:** Anton going down at about 04:30 (from session 1, where he came
out of door 1 at about 05:30); Nikodem's d6 at 03:00; a finger-wide gap at door 1's
latch, which is why Andreas felt the play; the vials, syringe and tally on the
bench; Cal's four questions through the door.

**Two gaps it found, both decided the next day (see the entry below):**

- **Why Cal stays.** The bar is on his side, so he could leave through the water
  any night. No file said why he does not. The quest proposes an answer (he stays
  because the water leads into a building full of people, and the last time he was
  hungry near people a child died) and marks it as a proposal.
- **How long he has been down there.** The main quest says *"over two years"*;
  Cal's file and the dossier say *"weeks"*, and Beto has owed him eleven weeks.

**Left alone on purpose:** the bricked-up tunnel branches, which stay Matheus's
open question. Who brings Cal his Sanguine, and how, is also unwritten; the quest
has Cal say only *"Anton brings it."*

## Cal in the chair, and the bar that was never his (2026-11-21)

**Matheus, 2026-11-21:** *"He is actually strapped to something like a crude
medical setup - a dentist chair, iv bags, the whole thing. but if freed, he will
want to stay there for the reasons you described. otherwise you can use your
proposal or reasons answers for yourself."*

**Decided by Matheus:** the chair, the straps, the IV; and that Cal stays if
freed, because the water leads up into a building of sleeping people and the
last time he was hungry near people a child died.

**Decided by me, on his leave, and each one checked against something:**

| Decision | Why |
|---|---|
| **The bar on door 1 is Anton's**: down while he is inside, up when he leaves | **forced by the chair.** Three files said Cal put the bar there; a man strapped down cannot. Session 1 still fits: Anton was inside when Andreas felt the bar, and walked out of that door a minute later |
| **The IV bags are Sanguine blood Anton draws nightly from sleeping Squat residents** | printed basis: bagged blood still works for thin-blood alchemy (core p.212, *"distillation awakens its latent Resonance"*); resonant blood *"can be stored in a blood bag"* (core p.283); a bag slakes 1 Hunger at BP 2 or less (core p.211). The Squat's heroin line (Toolkit p.34) is what keeps him dulled. Anton was a night care aide (`relations/the-operation.md` §5) |
| **About eleven weeks**, not two years | Cal's file, the dossier and `people/appearance.md` all said weeks; Beto has owed him eleven weeks; Nikodem has not slept in two months. Only the main quest's opening said "over two years", and it was the outlier |

**Checked, not assumed:** the three core-book rules above were read from the
corpus text, not from memory. The `v5-rules` search tool is disabled in the
connector settings, so the check was a direct search of the extracted text.

**Files changed:** the cellar quest (rewritten around the chair), `people/person.cal-bremer.md`
(new section, one corrected line), `relations/the-operation.md` §§3-4,
`places/floor-plans.md` (the bar section), `dossier.md` (§1 row and the cellar
lines), `chronicle/CLAUDE.md` §5, `quests/quest.main-the-athanor.md` (opening, Act
IV description, fates), the arc handout, `people/appearance.md`, and one corrected
line in the adopted interlude.

## Session 2's opening, rewritten (2026-11-21)

**Matheus's brief:** no scene of Nikodem going down (the table should find the
cellar themselves); open on atmosphere instead; make the players the passive agent.

**Decided by Matheus:** the cold open is cut; Andreas is hungrier than the others;
the Nosferatu change is visible tonight (part of his upper lip gone) and complete
by the end of the week; Renee pretends to be fine and breaks; Anton is a friendly
red herring who reports upward tonight and will defend Cal to the point of
violence.

**Printed underneath:** the waking Rouse Check and torpor on Hunger above 5 (core
p.219); the Blood "quiescent, even gelid" by day (p.219); mending costs Rouse
Checks (pp.218-219); the gradual Nosferatu change, "weeks of pain" (p.81); the
Repulsive Flaw (p.84); Hunger 0 only by killing (p.212); the shark cannot use a
telephone (Player's Guide p.29).

**Invented 2026-11-21:** every read-aloud; Andreas at Hunger 2; the Hunger-feel
table; Renee's three beats and her lines; Anton at the call box at 23:00, with the
ghoul recommended over Nikodem to keep the compartmentation; the arrivals table
(Justin 17:30, Rick, Beto 21:45, the optional canvass).

**A word fixed on the way:** the brief said "waking from torpor". In V5 this is
**day sleep**; torpor is what the waking Rouse Check sends you into if Hunger would
pass 5 (core p.219). The read-alouds keep the feeling and use the right word.

## The dead come into the Kettle (2026-11-21)

**Matheus:** the chronicle is a World of Darkness table, and its other cornerstones
belong here: Jonas, Renee and Anton use Oblivion, Duchesne is a kind of hunter.
**Jonas has Oblivion's Sight** (his decision). He asked for ghost interactions in the
session 2 quests, or a ghost quest.

**Written:** [`quests/quest.foundry-the-second-man.md`](quests/quest.foundry-the-second-man.md),
and a short *Ghosts* section in each of the five session 2 quests.

**Printed, all checked in the corpus text:** Oblivion's Sight (Player's Guide p.85;
Chicago by Night p.292, which adds that ghosts appear as they wish and often react
with fear or anger); fetters as objects, buildings or people (PG p.85); the Density
of the Veil table (PG pp.86-88); ghosts spying on *"those who they wish to harm"*
(Cults of the Blood Gods p.215); the POLTERGEIST block (Cults p.216); harming a
fetter turning a wraith toward a spectre (PG p.94); Spectre (core p.377); Summon
Spirit and Compel Spirit (PG pp.92-94), for later.

**Invented 2026-11-21:** the second man following them home; his body as his
fetter; his not remembering his name (which keeps the open question open); his
three wants; our limit that he can act only where the veil is thin; the frost
writing; **Hoffer's fetter being Rick**; the church as possibly sacred ground.

**Kept out on purpose:** Duchesne's brother's ghost. A child's ghost who could
lead to his killer leads straight to the cellar, and Matheus wants the table to
find the cellar on their own. **It is the obvious next ghost, and it is his to
place.**

## The tunnel was shortened to fit the street (2026-11-22)

The sub-basement is now also drawn to scale from data, in
[`maps/squat-sub-basement.yaml`](maps/squat-sub-basement.yaml). The script that
draws it measures the drawing against the numbers in the prose. It found a
contradiction that had been in the text since 2026-08-13: the coal tunnel was
**~40 m**, and the gate at its end was **"three doors along"**. A Chicago lot is
25 ft (7.62 m), so three doors is about 23 m. Forty metres reaches five or six
lots.

**Matheus's call: keep "three doors along", shorten the tunnel to ~23 m.** The
tunnel's length was invented, and the three doors appear in more scenes.

**Files changed:** `places/floor-plans.md`, `places/place.the-squat.md`,
`relations/the-operation.md`, `dossier.md`, `quests/quest.main-the-athanor.md`,
`quests/handouts/handout.main-the-athanor.md`,
`quests/quest.squat-the-other-side-of-the-door.md`,
`sessions/001-interlude-the-day-between.md`, and two Portuguese files where only
the number changed: `hooks/the-blood-trade.md` and `narration/the-basement.md`.

**Not changed:** `sessions/001-dossie.md`, the session-1 raw log, which still
says ~40 m. Logs are not corrected. The entry above from 2026-08-13 also still
says "forty-metre", because it records what was invented that day.

## The Squat's floors drawn to scale, and Renee moved into the kitchen (2026-11-22)

The three floors above the cellar are now drawn from
[`maps/squat-floors.yaml`](maps/squat-floors.yaml), on the same grid as the
sub-basement. The checks confirmed that the band's room covers the whole
boiler house, so it is directly above Cal. They also confirmed that the stair
down lands where the sub-basement plan has it, and that Anton sleeps about
3 m from it.

**Added by the drawing:** a hall beside the back room on every floor. The text
said Bailey's room was ~4 × 4 m and that people coming in the back *pass his
door*, while the ASCII drew the back room full width. The hall makes both
true. It is marked `placed`, as the drawing's choice.

**Decided by Matheus:** Renee's room is the third-floor kitchen. Her window was
meant to face the alley, but the old plan put the kitchen between her back
room and the back wall. Two consequences follow from the walls: the attic
hatch is in her room, and the third floor's back door opens into it. The old
back room is empty, and who sleeps there stays undecided.

## The Foundry drawn as a site, on the police nights (2026-11-22)

The Foundry is now drawn from [`maps/foundry-site.yaml`](maps/foundry-site.yaml),
showing Tuesday to Thursday of the police week. The police layer comes from the
day between (§§2-3, §6), session 2 prep (§§1b, 7) and *Under the Pour Floor*:
two officers, a generator and lights at the north-west gate, tape on the gate
and the warehouse, a marked car every ~20 minutes, and the Noise count.

**Played, and it outranks a prepared map:** both bodies went onto the roof of
one warehouse at the fence, and Hoffer went through its window panels
(Matheus's raw log). So the tent and the second man are on the same building.

**Decided by Matheus the same day:** the warehouse is the pour floor's north
half, and that half is the roofed one. It used to be the south half. For
Andreas's throw from the fence to be believable, each body lands no more than
~100 m away; the drawing measures ~76 m and ~78 m. The open half with the sand
beds is now the south one, where they woke. That also settled the walk to the
gate: ~150 m, not ~300 m, which could not fit in a ~210 m site.

**Files changed:** `places/floor-plans.md` (the Foundry table, the district
map's one-line roof note, the distances table, the cover row),
`quests/quest.foundry-under-the-pour-floor.md` (its site map, the hatch, now
at the open south end, and the crossing, now ~70 m), and one line of
`sessions/001-interlude-the-day-between.md` (where the kids were). Played
records still say "the warehouse", and that is still right.

**Placed by the drawing:** the positions of every building except the pour
floor, the four holes and breaches, the lights, and the cars.

## The parlour, the shop, the church and the club drawn to scale (2026-11-22)

All four now have a YAML spec in [`maps/`](maps/README.md), with GM and handout
drawings, each on the first police night. The parlour, the shop and the church
share one set of coordinates around the alley cross, so they are checked
against each other.

**Decided by Matheus:** Rick sleeps in the parlour's **back** doorway, at the
corner where the alley arms cross. On Monday at 05:30 he saw the coterie climb
the Squat's **wooden back stair**. Every file said "the front door" before, but
the Squat's front faces the north street and the parlour faces the south one,
so no parlour doorway can see it. The raw log never names the door. Changed in
the session 1 record (with a dated note), Rick's file, the Squat's file, both
hooks, the chronicle `CLAUDE.md`, and *The Back Room*'s map.

**Corrected to the drawing, because the figure was ours:** the two men in the
church alley are ~25 m from the police car, not thirty. Changed in *The Tuesday
Meal*, the session 2 handout and the quests index.

**Placed by the drawing**, and marked so on each map: every building's size;
the parlour's and the shop's back doors facing each other across the vertical
arm (this is what makes Rick "in the parlour doorway" and Paul moving him "out
of the shop doorway" both true); the parlour's back room opening onto the work
stations (El's runner "runs past the back room"); the church's stair to the
flats at the back; every room in the club except the order of the service
corridor, the bar, the kitchen and the office; and the club's four cameras'
positions.

## The district drawn to scale (2026-11-22)

[`maps/district.yaml`](maps/district.yaml) draws the block around the alley
cross, the bus stop, the Foundry, the rail embankment and the cut, the ways
out, and the club as a pointer off the map. It uses the parlour's coordinates
and checks that the four buildings, the Squat's back stair, the Foundry and
its gate sit where their own plans put them.

**Decided by Matheus, the same day:**

- **The block faces the Foundry across the bus-stop street.** The distances
  table said the parlour was 2 blocks from the gate, the church 4 and the Squat
  5 (~600–750 m). That cannot hold with the alley cross, which puts all four on
  one block. Now: ~95–120 m from the gate in a straight line. The table in
  `places/floor-plans.md` is corrected.
- **Nothing is drawn beside the Foundry's east and west fences.** Not decided.
- **The basin's slope runs down both sides of the blocks**, as the old sketch
  has it.

**Corrected to the drawing:** the sub-basement section said Nikodem *"sells
drugs two blocks away"*. He deals at the church meal and stands in the parlour,
both on the Squat's block, so it now says *"across the alley"*.

**Open, and Matheus's:** with the block across the street, the walk from where
they woke is ~10–13 minutes, not twenty. *"A twenty-minute walk in three
directions"* still fits the club. Whether it stays, and what the other two
directions are, is not decided.

**Placed by the drawing:** the streets' width (20 m), the block's east end, the
bus stop in front of the shop, the viaduct ramp's position, the walk to the
club by the gate and the ramp, and how far out the basin slope starts. The
corner of the block is **derived**: the Squat's tunnel gate is three lots west
of it, so the west cross street starts there.

## Every building at three storeys, and PNGs per storey (2026-11-22)

Matheus asked for a map of each storey of the Squat, three maps for each of
the other buildings, one for the Foundry and one of the district, saved as
images. They are in [`render/`](render/README.md), made by
`maps/export_png.py`.

**Decided by Matheus:**

- The parlour, the cellphone shop and the church have **three storeys**: the
  ground floor and two flats above.
- **The cellphone shop's flats have their own stair with its own street
  door**, in a ~1.2 m strip on the shop's east side. Not a way in from the back
  room. The shop room is a little narrower, and the shop and the back room
  still have only their front and back doors.
- **The club's three maps are the ground floor, the mezzanine and the roof.**

**Placed by the drawing, every room on every upper floor:** one flat per floor
over the same walls, with a kitchen, a bath, a bedroom, a hall and a front
room; the windows; the club's mezzanine stair, its booths, the roof hatch and
its ladder from the service corridor, the skylight and the AC units. The text
says only *"flats above"* for the parlour and the church, nothing for the shop,
and *"a mezzanine, five metres above the main floor"* for the club. Nobody
lives in any of the flats yet: no tenant was invented.

**Derived from the walls:** a flat's kitchen sits directly over the parlour's
back room and over the shark's back room, and the church's second-floor front
room is directly over the hall.

## The Kettle placed on the East Side, and the six blocks laid out (2026-11-22)

**Decided by Matheus:**

- **The Kettle is on Chicago's East Side** *(Chicago by Night pp.67-68)*.
  Chosen over the South Side (Lupines and −2 Resolve; Wendy Wade, a Sabbat
  Fiend, near Blue Island, *Folios Follow-up* p.103), the West Side (the wrong
  industry, and its story is set after 2002) and Gary or East Chicago (outside
  Chicago's police). Recorded in `districts/district.the-kettle.md`.
- **The basin stays as it is.** Chicago is flat; nothing was changed to explain
  it.
- **The six blocks are two rows of three**, with the alley-cross block in the
  middle of the south row.
- **The empty blocks get printed Toolkit sites, which he picks** from a short
  list in `districts/the-six-blocks.md`. That file is a working draft. No site
  is spent until he picks it.

**Placed by the drawing:** the blocks' size (76 × 43 m, ten 25 ft lots on a
side), the 20 m streets, the outer streets, and the slopes' new positions. The
viaduct ramp moved north to the new far-north street.

**Open, and Matheus's:** with Anarchs printed nearby, whether *"there is no one
local to ask"* still holds.

## Five printed sites, one per new block (2026-11-22)

**Decided by Matheus:** adopt one Storyteller's Toolkit site for each of the
five new blocks: `067 Old Folks' Home, Underfunded` (block 1), `069 Park` (2),
`020 Chemical Plant` (3), `041 Gas Station` (4) and `009 Bar, Dive` (6). Each
has a file in `places/`, frontmatter `source:` pointing at the printed site,
and is drawn on the district map. **Spent: 11 of 100 sites** (was 6).

**Printed, quoted verbatim in each file:** the supporting cast and the hunting
rule (the site's *other systems*), from the Phase 1 records, which
`parse_toolkit.py` checks against the PDF.

**Invented, in italics in each file:** the building's look, who decides there,
the d6 of tonight, and where a scene pushes. **Placed by the drawing:** each
building's size and position in its block.

**Not done, and Matheus's:** no person was moved into any of them. Vic Evans at
the dive bar and Justin Kucharski at the park were suggested, not written. The
chemical plant's printed *"mobsters disposing of corpses"* is left unused.

**Caught while writing:** a draft of the chemical plant's file said Anton and
Renee are thin-bloods. They are Caitiff, 12th and 13th generation; Cal is the
only thin-blood. Corrected the same day, before anything else copied it.

## Vic at the dive bar, Justin in the park (2026-11-22)

**Decided by Matheus:** Vic Evans drinks at the dive bar, and Justin Kucharski
walks the dogs in the park. Written into both person files, both place files'
*Who is standing in it* tables, the dossier's cast and places tables, and the
places index.

**Kept as it was:** each one's `place:` frontmatter. Vic's link [5] begins in
the shark's back room, and Justin hears what he hears at the Squat, so those
stay their main places. The bar and the park are where they are at night.
**No link in the chain changed.**

**Invented, in italics:** one line each in the two places' d6 tables.

## The five new places drawn to scale (2026-11-22)

Each of the five places adopted the same day now has a plan in `maps/`, in the
district map's coordinates and checked against it: `gas-station`, `dive-bar`,
`old-folks-home` (three storeys), `park` and `chemical-plant`. They are in the
PNG export too, GM and handout.

**From the place files** (invented there, in italics), and checked on the
drawings: the gas station's two pumps under a lit canopy and the kiosk's slot;
the dive bar's long room, its back room with the pool table, and Vic at the
bar; the old folks' home's three storeys, **forty beds** and one night nurse,
and its fire-stair door; the park's diamond, field house, four benches and two
lights, and Justin; the chemical plant's shed, loading dock, tanks, guard hut
and back gate.

**Printed:** only each place's cast and hunting rule, quoted in the side panel.

**Placed by the drawing:** every room, size and position. The forty beds are
drawn as five wards of four on the two upper floors, because a convent
school's classrooms make wards. The park's diamond is drawn at a real softball
size, 60 ft between bases.

**Renderer:** `distance` takes `at_least`; light `areas` can be measured; and a
`reference:` now brings in the other plan's zones and areas too.

## The district map's notes name the new places (2026-11-22)

The district map's side panel, which the handout prints, now has a short
player-facing line for each of the five new blocks. The GM-only lines (that
they are not yet played, who stands in them, the hunting rules) are tagged
`layer: gm`.

**Corrected on the map:** the panel said that from the Foundry gate the
parlour is *"the only light"*. The gas station, adopted the same day, is lit
all night directly across from the gate, so the panel now names its canopy
first. **The same claim in `places/floor-plans.md`'s distances table was
fixed too** (Matheus), and the table gained a row for the gas station. So was
the line in *Why everything takes twenty minutes* that called the club *"the
only one visible from the gate"*: it now says the club's glow is visible from
the gate, with a dated note.

## Stale geography cleared (2026-11-22)

Matheus asked for the rail-cut line fixed and for any other inconsistencies
fixed with it. Each edit in a recovered or adopted file carries a dated
*(was …)* note where it stands.

**The club is north, up the ramp, not across the cut (moved 2026-08-24).**
Fixed in `places/floor-plans.md` (the twenty-minutes paragraph and the
nightclub section's first line), `districts/district.the-kettle.md`,
`places/place.nightclub.md` (three lines), `player-guide/first-night.md`,
`reference/rules-quickref.md`, and `maps/nightclub.yaml`, whose notes put the
400 m *"from the Foundry gate"*: it is from where they woke.
`districts/the-edges.md` is a working draft, so it gets a staleness note
instead of a rewrite; which exit edge 2 now hangs on is Matheus's.

**Distances measured on the district map:** Duchesne's file and the
day-between interlude said the body was carried *"four hundred metres"*; it is
about a hundred (bin to fence, then the throw). The interlude put the coterie
*"three blocks north"* of the Foundry; it is one block, across the street.

**Already wrong before today:** the Squat's file called it *"the only Sanguine
site in the Kettle"* outside the club. The church is Sanguine too, and now so
is the park. It now says the Squat is where Sanguine is easy to take (printed
−1 Difficulty, Toolkit p.34).

**Fixed in the new places, so they fit the prepared material:** the dive bar
now closes at half past midnight on weeknights, before the last bus. The
parlour's quest says that after 00:40 the parlour is *"the only lit door in
the Kettle"*, and that stands. The gas station already fits: at night its door
is locked and you pay through a slot. The park is *"the only open ground"* and
*"the only grass"* in the six blocks, not in the Kettle: the Foundry's open
south half is in the Kettle.

**Left alone:** `floor-plans.md`'s *"from the source"* list still says *"one
bridge"*, because it records what the original dossier said. The interlude's
*"girls working the rail cut end"* stands: the cut is still there, south of the
Foundry.

## Reproduce the raw draw

```bash
cd phase-3-generators
python3 neighbourhood.py --mortals 16 --kindred 2 --places 6 --seed 21
```
