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
dead layer (`relationships/`), the three threads (`hooks/three-threads.md`),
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

**It is in pt-br**, per the rule in
[`../docs/chronicle-model.md`](../docs/chronicle-model.md) §5. It was first
written in English on the argument that its consumer is a model rather than the
table; Matheus asked for pt-br the same day and that is the correct reading —
it is invented chronicle prose about people at his table, and the fact that it
gets pasted into a tool does not change what it is. The English draft was
replaced rather than kept beside it, deliberately: two copies of the physical
description in two languages is exactly the drift this folder's one-copy rule
exists to prevent. The English draft is in git history if it is ever wanted.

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
with one edit: the Squat's rent date, which the ≤2005 decision made relative.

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

**`dossier.md` is a derived read and declares itself one.** It re-renders the
district end to end for someone arriving cold, and it opens with a table of
everything decided on 2026-08-13. It is not a source: where it disagrees with
`setting/`, `places/`, `people/`, `relationships/` or `hooks/`, they win. That
is the rule `relationships/map.md` already applies to itself, and it is the only
thing keeping a readable summary from quietly becoming a second copy of the
district.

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

**The chronicle is early 2000s and no later than 2005** — Matheus's decision.
`narration/chicago-period.md` had proposed "somewhere between 2000 and 2010"
and it now states the cap.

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

## Reproduce the raw draw

```bash
cd phase-3-generators
python3 neighbourhood.py --mortals 16 --kindred 2 --places 6 --seed 21
```
