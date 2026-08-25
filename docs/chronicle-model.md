# The chronicle model — entities, sessions, and language

**Written 2026-08-12. Migrated 2026-08-13.** `session-0/` is now `chronicle/`,
entities are one file each with typed frontmatter, and sessions live in
`chronicle/sessions/`. What follows is the model and the reasoning; §7 records
what the migration actually did and what it deliberately did not do.

**Rewritten 2026-08-13, when the dashboard was cancelled.** This file used to
declare itself a specialization of a general entity schema defined in
`docs/phase-4-dashboard.md`. That brief is deleted — building a board was
judged secondary to running the table — so **the schema now lives here and
nowhere else**, in §3 and §4. Nothing about the model changed; it stopped
being a layer on top of something bigger and became the whole thing, which is
smaller and truer. Every entity is a markdown file with frontmatter carrying
`id`, `kind`, `name`, `source` and typed fields. The four entity kinds are
`person`, `place`, `district`, `session`; the chronicle has since added three
non-entity kinds for the play aids built on top of them — `index` (derived
panels such as `dossier.md`), `hook` (the two long ladders) and `quest` (one
file per playable night, `chronicle/quests/`, added 2026-08-21).

Two decisions, and everything else follows from them:

1. **Entities are permanent and live once. Sessions are events that refer to
   them.** The current layout encodes the opposite in its top-level folder name.
2. **Language follows the printed/invented line the project already draws.**
   Invented prose is written in pt-br from now on; printed quotations and
   mechanical vocabulary stay in English, because they are quotations and keys.

---

## 1. The problem with `session-0/`

`session-0/` is excellent and its name is a lie about its contents. It holds a
district, sixteen mortals, two Kindred, six places and a fifteen-link chain —
none of which belongs to a session. They belong to the **chronicle**. Session
zero is the night they were introduced, which is a fact *about* them, not a
container *for* them.

That mismatch costs nothing today and everything at session 7. The obvious move
when session 7 arrives is `session-7/`, and the moment that folder holds a
description of Nikodem Petrovsky there are two Nikodems. They will disagree
within a month, and the project's central rule — **one copy of the machine** —
is broken by its own directory layout rather than by anyone's mistake.

The failure is not hypothetical. `session-0/`'s own README already records the
same shape one level down: `relationships/` had to be declared the single
source for `people/` and `places/` precisely because the same person was
described in three files.

**So: entities in themselves, sessions as thin event records that point at
them.** Matheus's framing, and it is right.

---

## 2. The target layout

```
chronicle/
  people/            one file per person          person.nikodem-petrovsky.md
  places/            one file per place           place.tattoo-parlor.md
  districts/         a named grouping of places   district.the-kettle.md
  relations/         the links, one file per web  relations.the-kettle.md
  sessions/          what happened, per night     000-session-zero.md
  quests/            one file per playable night  quest.estudio-a-vaga-do-hoffer.md
  hooks/             the long ladders             the-hunter.md
  narration/         read-aloud text per place
  reference/         rules quick-refs
  provenance.md      printed vs invented, one copy
```

Four properties this buys, each of which is currently absent:

- **A person exists once**, however many sessions they appear in.
- **A person can move.** They change district, they die, they are Embraced —
  and that is an edit to one file plus a line in a session record, not a
  reconciliation across folders. Cal Bremer crossing from mortal to thin-blood
  on 2026-08-13 took edits in seven files; under this model it is one, plus a
  line in a session.
- **Obsidian's graph and backlinks become real.** One note per thing is what
  that editor is built for; `mortals.md` holding sixteen people is invisible to
  it. Backlinks then answer "where does this person appear" for free — and
  since the board was cancelled, backlinks are now *the* answer to that
  question rather than a preview of one.
- **A checker can read fields instead of guessing at punctuation.** See §4.

`session-0` survives as `sessions/000-session-zero.md` — the term is a term of
art for the setup night and it is accurate *there*. It is only wrong as a
container.

---

## 3. Stable identity

Every entity carries an `id` that never changes, even when the display name
does. **Follow Phase 1's existing convention rather than inventing a second
one** — it already emits `toolkit.victim.001-actor` and
`toolkit.site.001-airport`:

```
person.nikodem-petrovsky
place.tattoo-parlor
district.the-kettle
relation.the-kettle.014
```

The id is the filename and the frontmatter key, and it is what every reference
uses. A rename is then a display change; a re-file is a move. Nothing in
`relations/` or `sessions/` has to be rewritten because somebody got a street
name.

---

## 4. Frontmatter is the data layer; prose is the body

This is the change that makes everything else cheap.

Anything reading the chronicle today would have to parse
`#### 3 · Nikodem Petrovsky, dealer *(Toolkit p.13)*` — a convention nobody
declared, that emerged from how the file happened to be written, and that will
break silently the first time a heading is edited naturally. Instead:

```markdown
---
id: person.nikodem-petrovsky
kind: person
name: Nikodem Petrovsky
trade: Dealer
source: toolkit.victim.041-dealer     # the printed record this is drawn from
resonance: Phlegmatic
district: district.the-kettle
place: place.tattoo-parlor
relations: [13, 14]
status: alive
---

> "of course I can hook you up, yeah I know a guy" — ...

*Ele é a pessoa mais profissional deste documento e isso parou de funcionar
para ele. ...*
```

Why this is the right shape here specifically:

- **Obsidian renders frontmatter as Properties natively.** It is not a tax on
  the human — it is an editing surface he already has, with autocomplete.
- **It is typed and declared**, so the parser reads fields rather than
  inferring them from punctuation.
- **It makes the audit stronger, not weaker.** `source:` names a Phase 1 record
  by id. The audit resolves that id and then checks the frontmatter's `name`,
  `trade`, `resonance` and page against it. That is the
  **printed-twice-must-agree** pattern the repo already trusts — the one that
  works for predator types (detail entry vs. p.62 summary sheet) and coterie
  types (entries vs. summary table), and that caught a real transcription slip
  in both.
- **It survives translation.** The prose body becomes pt-br; the frontmatter
  does not, because it is keys. See §5.

The body stays exactly what it is now: a printed blockquote, and invented prose
in italics. Nothing about the writing changes.

---

## 5. Language

> ### Superseded 2026-08-24 — **the rule is now: write in English.**
>
> Matheus's instruction: *"you reason better in english, do it in english unless
> i say otherwise."* **Everything Claude writes is English**, chronicle content
> included, unless he asks for a specific piece in Portuguese. The two English
> carve-outs below (printed quotations, mechanical vocabulary) survive unchanged
> and are still the interesting part; the third row of the layer table has
> flipped.
>
> **Why the reversal, in one line:** the argument below is about *drift between
> two copies*, and it is correct about that. What it did not weigh is **quality
> of the single copy** — generated Portuguese is worse here, and it inverted a
> fact inside a quest (*"o Nikodem fica devendo"* read backwards, turning a paid
> job into an unpaid shift), which nothing in this repo would catch, because
> nothing here checks prose the way it checks numbers. `chronicle/quests/` was
> carved out for this on 2026-08-21; nine sessions of evidence later the carve-out
> became the rule.
>
> **Nothing is retro-translated.** `narration/` is pt-br and stays pt-br, most of
> `chronicle/` is pt-br and stays pt-br, and the voice at the table is Matheus's
> and is Portuguese. This is about the documents he works *from*.

**The old rule, from 2026-08-12: invented content is written in pt-br. Printed
content and mechanical vocabulary stay in English.** Kept below because it
explains why the existing files look the way they do, and because two-thirds of
it is still in force.

That sounds like a compromise and it is not — it is the printed/invented line
this project already draws, applied to language. The reasoning matters more
than the rule:

- **A printed quotation translated is no longer a quotation.** The Toolkit's
  line for Nikodem is evidence you can check against p.13. Rendered in
  Portuguese it is a paraphrase by us, indistinguishable from invented content,
  and `provenance.md`'s entire distinction collapses. Printed text stays
  verbatim; a translation may sit *beside* it, marked as ours.
- **Mechanical vocabulary is a set of keys into an English corpus.** Writing
  `resonance: Fleumático` makes the audit unable to match
  `toolkit_victims.json`, and makes `search_rules` unable to find the rule.
  `Phlegmatic`, `Dominate`, `Blood Potency`, `Rouse Check` are identifiers, not
  prose. They stay English **in the data** and are translated **at display**,
  which is exactly why Matheus is right that this is a display concern.
- **Everything we invent is for a table played in Portuguese**, so writing it
  in English and translating afterwards is a translation step that adds a
  second copy and a chance to drift. `narration/pt-br/` is currently eleven
  files shadowing eleven English ones; that is the drift risk, already built.

So the layering is:

| Layer | Language | Why |
|---|---|---|
| Frontmatter / ids / mechanical terms | English | keys into an English corpus |
| Printed quotations and citations | English, verbatim | translating breaks provenance |
| Invented prose — descriptions, session records, hooks, threads | ~~pt-br~~ → **English** *(2026-08-24)* | Claude writes better English, and nothing here checks prose |
| Read-aloud narration already written | **pt-br**, untouched | `narration/` is not translated back |
| UI labels and rule glosses | pt-br, from a lookup table | display concern |
| The voice at the table | **Portuguese** | it is his, and it is not a document |

**Working communication was always English** — this file, `CLAUDE.md`,
`README.md`, the roadmap, commit messages, code and comments. As of 2026-08-24
the boundary between "working communication" and "invented content" no longer
decides a language, which is a simplification: **the default is English
everywhere, and Portuguese is something Matheus asks for.** It was, as predicted,
one line to move.

**Existing content is not retro-translated.** `session-0/`'s English prose stays
until it is rewritten for another reason; the rule applies to what is generated
from now on. Retranslating verified content to satisfy a rule is how verified
content stops being verified.

---

## 6. Sessions refer; they never re-describe

A session file records what happened, in pt-br, and links entities by id. It
may say *Nikodem foi visto no encontro da igreja e mentiu mal*. It may not
contain a description of Nikodem — if the session changed him, the change goes
in his file and the session says so.

The rule is the existing one, one level up: **`relations/` is the source for
who does what to whom; `people/` and `places/` say how somebody comes across;
`sessions/` says what happened on a night.** Three kinds of statement, one home
each.

---

## 7. Migration — specified, not done

Not to be run without a decision, and worth batching with nothing else because
it touches only markdown and costs no re-encode.

1. Split `people/mortals.md` and `people/kindred.md` into 18 files; split places
   likewise (they are already one file each).
2. Add frontmatter to every entity, `source:` pointing at the Phase 1 record.
3. Write a checker — one script that loads every entity, resolves each
   `source:` id against the Phase 1 records, and reports disagreements. Writing
   it *first* means the migration is verified as it happens rather than
   afterwards. It is the **printed-twice-must-agree** pattern this repo already
   trusts, applied to the chronicle: the frontmatter says `resonance:
   Phlegmatic` and `toolkit_victims.json` says so too, or something is wrong.
4. Move the tree to `chronicle/`. **Done with `git mv`, so history follows the
   files** — no pointer stub was left, because every internal link was rewritten
   in the same commit and a checker confirmed zero broken links repo-wide.
5. Only then rewrite prose into pt-br, and only for files being touched anyway.

**Steps 1–3 are mine. Step 5 is a judgement about voice and is Matheus's** —
generated Portuguese prose about his own neighbourhood is exactly the kind of
plausible-sounding output this project exists to avoid shipping unchecked.

### What the migration of 2026-08-13 actually did

Steps 1, 2 and 4 ran. **Step 3, the checker, did not** — which inverts the
order this file recommends, and the reason is worth stating rather than hiding:
the split moved prose verbatim (no sentence was rewritten) and a link check
covering every markdown file in the repo returned zero broken links, so the
migration is verified structurally but **the frontmatter is not yet verified
against the Phase 1 records.** Every `source:` id was taken from
`toolkit_victims.json` and `toolkit_sites.json` programmatically rather than by
hand, which is why this was judged acceptable — but it is an unverified claim
until the checker exists, and by this repo's own standards that means it is an
assertion. Writing it is the next piece of work.

Step 5 did not run and should not: existing English prose stays until it is
being rewritten for another reason.

One thing the migration added that this file did not specify: a single derived
sheet for use mid-session. It exists because organising by subject is right for
writing and wrong for playing — at the table the question is never "where is the
information about people", it is "who is in this room and what do they want",
and the answer has about ten seconds.

**It was built twice and there is now one.** The migration produced
`chronicle/MESA.md`, and `chronicle/dossier.md` — a full narrative read of the
district — already existed; both were derived, and both carried the cast, the
places, the clocks and the chain. On **2026-08-18** they were merged into
`dossier.md`, restructured as *what is live now · what is playable now · what is
armed and waiting · the tables*, and `MESA.md` was deleted. The dossier's
narrative half went with it: it no longer explains the basin, the economies or
the operation, it points at the files that own them. Two derived files carrying
the same tables is the drift failure this document exists to prevent, and the
lesson generalises — **a derived file earns its place by being the only one of
its kind.** Its two hand-maintained tables (the clocks, and what the players
know) remain the only things in the chronicle that cannot be rebuilt from
another file.
