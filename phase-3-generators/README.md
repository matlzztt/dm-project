# Phase 3 — generators

Why these four, in this shape. As with the other phase READMEs this is
written as reasoning rather than changelog, and it keeps the approaches that
did not work, because those are the load-bearing part.

```bash
python3 v5data.py                    # load everything, check it against the corpus
python3 feeding_scene.py             # a victim, a site, and what the blood is worth
python3 validate_character.py --npcs # legality over the 563 published NPCs
python3 coterie.py                   # a street crew, with a web between them
python3 neighbourhood.py             # a district: places, a mostly-mortal cast, the web
```

---

## The constraint the whole phase is built on

Phase 2's rule is that a plausible wrong answer is worse than a missing one.
Generation makes that sharper, because generated output has no citation by
nature — a stat block this program prints looks exactly as authoritative as one
printed in *Chicago by Night*, and it will be used at the table without being
checked.

So the rule here is: **anything mechanical must be traceable to a printed
rule, and anything invented must be visibly invented.**

That has three consequences you can see all over the code.

**No mechanic is a constant I chose.** The Resonance-to-Discipline map, the
random temperament table, the feeding table, the Blood Potency table and the
character-creation limits are all *read* — from `out/tables_verified.json`,
which Matheus transcribed from the printed pages and checked by hand, and from
the Phase 1 record files. `v5data.py` is the seam, and it raises `MissingData`
rather than falling back on a default, because a generator quietly running on
half the clans still produces confident-looking characters.

**A rule that is prose, not a table, carries the phrase it paraphrases.** The
effects of temperament (core p.228) have no table to read, so
`TEMPERAMENT_EFFECTS` states them in a sentence each — with the phrase from the
page next to it, and `check_sources()` fails if that phrase is no longer there.
A hardcoded rule with a citation beside it is still an assertion; one that stops
the program when the corpus stops containing it is a check.

**Invention is labelled.** The coterie's connection web is made up. It says so,
on the line above it.

---

## `feeding_scene.py` — roadmap step 1

The cheapest genuinely useful thing left, because the data was already in the
corpus and nobody had noticed what shape it was in. The Storyteller's Toolkit's
`100 Victims` and `100 Sites` are a random-mortal generator printed in book
form; `parse_toolkit.py` turned them into 200 typed records, and this draws one
of each and attaches the mechanics.

Two decisions worth recording.

**It rolls temperament on the Toolkit's table, not the core book's, and says
which.** Both are printed and they disagree: core p.228 gives half the die to
'well-balanced, negligible Resonance', and the Toolkit's p.8 has no such band
because it says outright that none of its hundred victims are well-balanced.
Defaulting to the Toolkit's is not a preference — the victim being drawn *is*
one of that hundred. `--temperament core` switches, and the output always names
the table it rolled on.

**It does not assign a hunting Difficulty to a site.** The obvious feature:
core p.308 has a Hunting Ground Difficulty table, and every site could carry a
number. But that table is indexed by *neighbourhood* — slum, bohemian,
downtown, wealthy — and the Toolkit's sites are *venues*. Mapping a hundred
venues onto its five rows would be my judgement wearing a citation, and it
would be indistinguishable in the output from the parts that are real. The
site's own printed modifier is shown instead, which is what the book actually
specifies for that site.

## `validate_character.py` — roadmap step 4

Reports, never enforces, and the 563 published NPC stat blocks are the test
set. A validator with no test set states only what its author believed; one
that flags a published *Chicago by Night* character as illegal is wrong about
the rules.

Findings are `error` (a printed rule is contradicted) or `note` (legal, and
worth knowing). Out-of-clan Disciplines are a note and always will be: they are
legal and common.

**One check was demoted after the test set disagreed with it.** Core p.215 says
thin-bloods cannot raise Blood Potency without diablerising to 13th generation
or above, and the creation limits put thin-bloods at generation 14–16 with
Blood Potency 0 — so 'thin-blood at Blood Potency 1' looked like a
contradiction, and it was an error. Three published characters print exactly
that: ELENA MATHERS (*Chicago by Night* p.306, 14th generation), MAGGIE
RICHARDS (*Let the Streets Run Red* p.245) and MARLENE DRAKE (*Cults* p.266).
All three were checked against the text layer of their own pages, so this is
what the books say rather than what extraction made of them. Demoted to a note;
the creation limit is still an error where it applies, at creation.

**A number that disagreed with the docs found a parser bug.** The report first
said 108 records name both a clan and Disciplines, where `CLAUDE.md` says 125.
The cause was `parse_ratings` splitting `Celerity 2 (Cat's Grace, Fleetness),
Presence 1 (Awe)` on the commas *inside* the parentheses, which cost 17 records
their Disciplines entirely. It is now 130. The disagreement was the only signal
— every one of those records still looked fine.

**And the 69% turns out to be two numbers.** Counting a Caitiff's Disciplines
as 'out of clan' is a category error rather than a statistic: a Caitiff has no
clan Disciplines to be out of. Excluding Caitiff and thin-bloods, 76% of
published Discipline mentions are in-clan; including them, 70%. Both are in the
report, because the difference between them is the interesting part.

**A bound check caught a citation of mine.** Humanity 0–10 is written into this
file as a constant, and the obvious source for it is the hand-verified Humanity
table at core p.241 — which prints rows for 9 down to 1 only. The bound is
right (Humanity 10 is described at p.236, and losing the last point from 1 to 0
at p.241) and the citation was wrong. It took thirty seconds to find because
`check_bounds()` re-reads the pages rather than trusting the comment.

**Zero errors over 435 checkable records is exactly the kind of number this project has
been burned by.** So `--self-test` runs eleven characters that are each illegal
in one specific way, and asserts the matching check fires. It runs on every
report, and the count is printed there. Without it, an error path that quietly
stopped working would look identical to a clean corpus.

## `coterie.py` — roadmap step 5

A crew of thin-bloods, Caitiff and neonates for the chronicle actually being
run. Nothing above Blood Potency 1 or two starting dots — not a restriction it
imposes, but what the creation limits already say, which is why the brief and
the rules point the same way here.

**Every generated character is validated at creation, and that caught two real
bugs.** A 300-character run reported 61 errors, all of them thin-bloods failing
the 'two dots in one Discipline, one in another' rule. Two things were wrong:
the validator was applying a rule the summary sheet explicitly exempts
thin-bloods from, and the generator was handing thin-bloods their predator
type's free Discipline dot, which thin-bloods cannot have at all. Both fixed;
`--check 500` now generates five hundred characters and validates every one.

**The predator type's dot is passed separately from the bought dots.** A
predator type grants a free Discipline dot which is routinely out of clan — an
Alleycat Nosferatu takes Celerity or Potence, neither in-clan — so checking the
*total* against the creation limits would call a legal character illegal about
half the time. `starting_disciplines` is what the creation checks see.

**Printed restrictions are read, and unreadable ones stop the type being
used.** `restrictions` is a sentence, not a field ('Ventrue may not pick this
Predator type; cannot be picked at Blood Potency 3 or higher'). Two patterns
cover both restrictions in the data today; anything else excludes that predator
type and reports why, rather than being assumed harmless.

**It generates Skills now, and the blocker was data rather than code.** The
corpus had the three dot distributions and not the 27 Skills they distribute
over, so filling a sheet would have meant inventing the list. Both halves are
transcribed and cross-checked, so `skills()` reads the distribution from
`character_creation.json` and the names from `skills.json` and invents neither.

**Thin-blood Merits and Flaws replaced a coin flip.** Whether a Duskborn had
Thin-Blood Alchemy used to be `rng.random() < 0.5`. It is now the printed
rule: they have it exactly when they drew the Merit that grants it. The
exclusions are obeyed at draw time rather than checked afterwards — Dead Flesh
and Lifelike cannot be held together, and a generator that emits the pair and
lets the validator complain has produced a character nobody can play.

**Transcribing those Merits proved the validator wrong twice, in one rule.**
Discipline Affinity grants a thin-blood "a dot in this Discipline… as if you
were a normal vampire" (core p.184), and the check predated the Merit list, so
it called every such character illegal. Fixing that exposed the next line down:
a thin-blood holding both granting Merits legally has two Disciplines at one
dot each, which the dot-count check also rejected. Both are now written against
what the Merits actually say. That is the third and fourth time a printed rule
has corrected this file.

**Ambitions and Convictions are borrowed from published NPCs, with the page.**
Better than anything this file could write and checkable in the book. Lines
naming sects, princes or elders are filtered out by default (`--allow-sect`
keeps them), because the chronicle's characters ideally do not know the sects
exist.

---

## `neighbourhood.py` — a district

Asked for directly: *NPCs, places and connections, with most of the NPCs not
vampires and most of the vampires holding no obvious institutional tie.* The
existing two generators bracket that without hitting it — `feeding_scene.py`
draws one victim and discards them, `coterie.py` builds the Kindred. Neither
produces a standing cast tied to somewhere.

Default is twelve mortals, three Kindred, six places. The mortals come first in
the output and carry the detail, because in this chronicle the Kindred are a
minority who need them.

**Resonance turned out to make three of the links readable rather than
invented.** Every Toolkit victim prints one and so does every Toolkit site, and
the Resonance-to-Discipline map is a verified table. So a Kindred hunts where
the Resonance feeds a Discipline they actually have, what the blood is worth is
the printed feeding rule, and where no match exists the record says so rather
than pretending — a thin-blood with only Thin-Blood Alchemy has no Resonance it
can use, and the render prints that.

**Matching alone clustered everyone in one place.** Railway Station prints four
Resonances and Diner prints one, so the station matched almost every mortal and
took five of twelve while two sites stood empty — a magnet created purely by
breadth. Among matching sites the least crowded now wins.

**And a Resonance match was too cheap to mean anything.** The mortal placement
reported `16/16 grounded` on a district with eleven of its sixteen people in
one tattoo parlour. Every individual claim was true; the aggregate was
worthless. There are four humours and a hundred victims, so a match is nearly
free — and that district drew exactly one site carrying Choleric, which every
Choleric mortal therefore had to enter.

Placement now prefers a stronger printed link: the site's **supporting cast**
naming the victim's trade. `85 Bar, Dive` prints `bartender` among who is
standing there, and victim 12 *is* a bartender, so putting them together is
reading two records rather than inventing a third. Match on the **head noun** —
`Car Thief` against Gas Station hit on *car*, which says nothing about who is
there; the modifier qualifies the trade and only the head noun is it.

**It did not fix the clustering, and saying so is the point.** Mean occupancy of
the fullest site went 4.90 → 4.87 across 400 districts, because a district
draws six sites from a hundred and only ~9% of placements find a cast match at
all. What changed is that the generator stopped overstating: it now reports the
four bases separately and prints how full the busiest place is, so the weak
signal cannot borrow the strong one's credit.

```
Mortals placed: 1 by printed supporting cast with Resonance agreeing,
1 by supporting cast alone, 14 by Resonance alone, 0 arbitrarily (of 16).
Spread across 5/6 places; fullest holds 10.
```

Capping occupancy would fix the clustering by trading a printed link for an
arbitrary one, which is a judgement about what the generator should value
rather than a bug to quietly patch.

**The borrowed Ambitions needed a second filter, and writing it found a hole in
the first.** `SECT_WORDS` catches a sect by name; it did not catch scale, so a
thin-blood living behind a bus station drew 'See a permanent temple of Set
established in Kharkiv'. Adding a scale test meant printing what the filters
removed, which exposed that `\banarch\b` never matched *Anarchs* — so 'Forge a
permanent place for the Anarchs in Chicago' had been passing a filter written
to stop exactly that. Plurals fixed.

The scale test is two expressions rather than one, because a single pattern
could not read both 'establish a temple' and 'a permanent temple … established'
without becoming unreadable, and the first attempt at it was wrong: a bare
`establish\w*` threw away 'To establish a place for herself in society', which
is precisely the right size of goal. It also deliberately keeps 'Be my own man
outside the Nosferatu's grasp' — that names a clan and is still street level,
because its subject is getting out from under one rather than running one.

**The web is invented and says so**, under a heading that says so. It is laid
out as a chain rather than a scatter, because the genre's premise is that
pressure arrives from above and the person above is replaceable too. Templates
are dealt without replacement; picking one at random per link produced five
identical lines out of eleven, which reads as a generator rather than a
district.

## What is not here, and why

- **A full NPC sheet.** Blocked on the Skill list, above.
- **Coterie types** (core p.197). They are a printed set with mechanics, and a
  natural addition once someone decides which ones fit a crew with no sect
  contact.
- **Nothing is indexed into Phase 2.** The victims and sites are already
  searchable as prose chunks from the Toolkit, so adding typed duplicates would
  change the corpus, invalidate `vectors.npz` and cost a ~16-minute re-encode
  to duplicate what retrieval already returns.
