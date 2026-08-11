# Session 0 — The Kettle

A starting district for a street-level V5 chronicle, generated with
`phase-3-generators/neighbourhood.py --mortals 16 --kindred 2 --places 6 --seed 21`
and then arranged for play.

This used to be four files at the repo root plus a fifth, unrelated-looking
directory (`session-0-the-kettle.md`, its narration, a pt-br translation, and
`unverified-session-0/`). It is now one subject per folder, one file per
subject, so you can open the one page you need at the table instead of
scrolling a 600-line document to find it.

## How to read anything in here

Two kinds of content, kept apart everywhere in this tree:

- **Printed** — every person, place, Resonance and page citation is drawn from
  the *Storyteller's Toolkit* or from published NPC stat blocks. Where you see
  `(Toolkit, p.13)` you can open the book and find it.
- **Invented** — the district's name, the relationships, the threads, and
  every sentence about what any of it *means*. None of it is from a book. It
  is marked wherever it appears, and [`provenance.md`](provenance.md) is the
  single place that says which is which, in full, so individual files don't
  each repeat the same disclaimer.

Nothing here needs to be true. Change any of it. The citations exist so you
can tell which half you would be arguing with.

**Verified vs. unverified.** Everything under `setting/`, `places/`,
`people/`, `relationships/`, `hooks/` and `narration/` is checked the way this
repo checks everything — printed facts traced to a page, invented content
labelled as such. `player-guide/character-creation.md`,
`player-guide/first-night.md` and `reference/rules-quickref.md` carry rules
cross-references that have **not** been through that process yet (they
inherited the flag from the old `unverified-session-0/` directory they came
from). Read them, use them, just don't treat a page citation in those three
files as checked until someone has.

## Where things are

| Folder | What's in it |
|---|---|
| [`setting/`](setting/the-kettle.md) | The district itself — history, economy, the thesis |
| [`places/`](places/) | The six printed sites, one file each: who decides what happens in the room, who is standing in it, which links are transacted there, and what it does for a player working it |
| [`people/`](people/) | The sixteen mortals and the two Kindred, one written entry each — printed line and want, what their blood empowers, how they behave in a scene, and where they sit in the machine |
| [`relationships/`](relationships/) | The fifteen-link dependency chain, and the play-aid map derived from it |
| [`hooks/`](hooks/three-threads.md) | Three threads to open the chronicle on |
| [`narration/`](narration/README.md) | Read-aloud sensory text for every place, plot-agnostic on purpose. Portuguese translation alongside, in `narration/pt-br/` |
| [`player-guide/`](player-guide/where-players-fit.md) | Where the players fit, how to build a legal character, and what the first night teaches them |
| [`reference/`](reference/rules-quickref.md) | A rules quick-reference scoped to a first-night, Blood Potency 0–1 character |
| [`provenance.md`](provenance.md) | What's printed, what's invented, and how the invented parts were built — the one copy of this explanation |

## Reproduce the raw draw

```bash
cd phase-3-generators
python3 neighbourhood.py --mortals 16 --kindred 2 --places 6 --seed 21
```

Everything below the raw draw — the district's name and history, the
narration, the machine, the threads, the player-guide and rules material — is
arranged and written on top of it. See [`provenance.md`](provenance.md) for
exactly where the line is.
