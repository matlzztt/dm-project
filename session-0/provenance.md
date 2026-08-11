# Provenance

What's printed, what's invented, and how the invented parts were built — for
every file under `session-0/` except `player-guide/` and `reference/`, which
carry their own provenance notes because they reason about rules text rather
than about this district.

---

## The chain

The generator produced the fifteen links in
[`relationships/the-machine.md`](relationships/the-machine.md) and their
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
one of those. [`people/mortals.md`](people/mortals.md) redistributes using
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
[`people/kindred.md`](people/kindred.md) moves them to the Foundry and the
Squat instead. The generator cannot see this: it matches Resonance to
Discipline, which is a real printed rule, but it does not know a predator
type has a preferred *kind of place*.

## Everything else invented

The district's name and history
([`setting/the-kettle.md`](setting/the-kettle.md)), the italic description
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
  [`relationships/the-machine.md`](relationships/the-machine.md) or
  [`relationships/map.md`](relationships/map.md); where it says how they
  *come across*, that is invented on top and is in italics like everything
  else invented here.
- **Pointers, not retellings.** Each entry carries a one-line **In the
  machine** note with the bracketed link numbers rather than restating the
  link. The relationship files stay the single copy — if a link changes there,
  nothing in `people/` or `places/` contradicts it.
- **The rung numbers are derived**, from the spine in
  [`relationships/map.md`](relationships/map.md): rung 1 is Paul Carson at the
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

`relationships/map.md` adds nothing new on top of that: it is a play aid
re-rendering `relationships/the-machine.md` as a diagram and a table, and it
says so again at its own foot for anything it had to *derive* (count, sort,
invert) rather than just re-render.

`narration/` is a separate pass with its own provenance note
([`narration/provenance.md`](narration/provenance.md)) because it works from
`places/` and `setting/the-kettle.md` as its only sources and adds a layer of
its own (period and city texture) that is clearly marked there.

## Reproduce the raw draw

```bash
cd phase-3-generators
python3 neighbourhood.py --mortals 16 --kindred 2 --places 6 --seed 21
```
