# Character legality — the published NPCs as a test set

`338` extracted NPC stat blocks carry something checkable (a clan, Disciplines, a generation, a Blood Potency or a Humanity). `130` name both a clan and Disciplines, which is what it takes to check in-clan legality at all.

**The validator reports; it never enforces.** An `error` claims a printed rule is contradicted, so an error against a published character is a bug in this file until shown otherwise. A `note` is legal and worth knowing.

| | |
|---|---|
| Records checked | 338 |
| Records with an error | **0** |
| Discipline mentions in-clan, clanned NPCs only | 267/350 (76%) |
| ...counting Caitiff and thin-bloods too | 267/383 (70%) |

The second row is the 69% this project has quoted since the clan work. It counts a Caitiff's Disciplines as out-of-clan, which is a category error rather than a statistic — a Caitiff has no clan Disciplines to be out of. The first row is the rate among vampires the question applies to. Both are correct about different populations; neither is an argument for enforcing anything.

## Findings by code

| Code | Severity | Count |
|---|---|---|
| `no-clan` | note | 134 |
| `out-of-clan-discipline` | note | 87 |
| `thin-blood-discipline` | note | 9 |
| `caitiff-discipline` | note | 7 |
| `unknown-clan` | note | 3 |
| `unknown-discipline` | note | 3 |
| `thin-blood-blood-potency` | note | 3 |

## Names the books print that the records do not have

Not errors — these are the printed strings, and each one is a place where a book's stat block and the clan chapter disagree about vocabulary, or where the book itself is unsure.

| Printed | |
|---|---|
| `Blood Alchemy` | first seen on BEN GALURA |
| `Caitiff?` | first seen on DEVIN BOYCE |
| `Unknown` | first seen on NERISSA BLACKWATER |

## Could this have come out badly?

`11` deliberately illegal characters — one per error check — are run through `validate()` on every report, and `0` of the checks failed to fire. Without that, an error path that quietly stopped working would look exactly like a clean corpus. Run it alone with `--self-test`.


## Every error, in full

- none
