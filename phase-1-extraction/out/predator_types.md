# Predator types — hand-verified source

**This file is source, not output. Nothing regenerates it.**
`parse_chargen.py` derives `predator_types.json` from it.

Transcribed from the printed books by Matheus (2026-07-31) and cross-checked
against the extracted text layer of the same pages. All 16 names, and every
one of the 16 Discipline pairs, agree with the Player's Guide summary sheet
(p.62), which is an independent printing — that agreement is the check worth
having, and it is enforced by the parser.

**Six page citations were corrected on 2026-08-12** — Sandman (178→177),
Extortionist (106→107), and Graverobber, Grim Reaper, Montero and Pursuer
(→108). Each was verified three ways: the PDF outline, the folio printed on the
page itself, and the paragraph's own text. The Player's Guide numbers had been
taken from where the *Predator Types* section starts rather than from where
each type is printed, which is why five of six were low by one or two. Nothing
else in this file changed, and the Discipline pairs still agree with the p.62
summary sheet.

The error was found by a check aimed at something else: `v5data` now records
where six predator types hunt, each with the printed sentence it paraphrases,
and `check_sources()` re-reads that sentence off the cited page. Two entries
failed immediately. **A citation nothing re-reads is an assertion**, and these
had been asserted since 2026-07-31.

**These pages are prose, not tables.** The roadmap originally asked for a table
transcription; there is no table to transcribe. Each predator type is a
paragraph followed by a bullet list, which is why this file exists in this
shape rather than as a row in `tables_verified.md`.

## Format

One `##` heading per predator type, then `key: value` lines. `|` separates
alternatives the player chooses between. Dots are written `•`. A missing key
means the book does not specify one.

- `source` — book and printed page
- `specialty` — the Skill specialty options
- `discipline` — the Discipline dot options
- `humanity` — modifier, if any
- `advantages` — Merits, Backgrounds and dot pools gained
- `flaws` — Flaws gained
- `restrictions` — clans or states that may not take this type
- `pool` — the Predator Pool, where the book gives one

Only the six Player's Guide types have a Predator Pool. This is not a gap in
the transcription: the phrase "Predator Pool" appears **0 times** in the
extracted text of CORE pp.175–179 and **6 times** in Player's Guide
pp.106–110, once per type. The Player's Guide introduced the concept.

---

## Alleycat
- source: Vampire: The Masquerade 5th Edition, p.175
- specialty: Intimidation (Stickups) | Brawl (Grappling)
- discipline: Celerity | Potence
- humanity: -1
- advantages: Contacts ••• (criminal)

## Bagger
- source: Vampire: The Masquerade 5th Edition, p.176
- specialty: Larceny (Lockpicking) | Streetwise (Black Market)
- discipline: Blood Sorcery (Tremere only) | Obfuscate
- advantages: Iron Gullet ••• (Feeding Merit)
- flaws: Enemy •• (someone believes you owe them, or another reason you keep off the streets)
- restrictions: Ventrue may not pick this Predator type
- note: Hecata baggers may take Oblivion in place of Blood Sorcery (Cults of the Blood Gods, p.150). Banu Haqim may take Blood Sorcery with this type (Player's Guide, p.106).

## Blood Leech
- source: Vampire: The Masquerade 5th Edition, p.176
- specialty: Brawl (Kindred) | Stealth (against Kindred)
- discipline: Celerity | Protean
- humanity: -1
- advantages: Blood Potency +1
- flaws: Dark Secret •• (Diablerist) | Shunned ••; Feeding •• (Prey Exclusion: mortals)

## Cleaver
- source: Vampire: The Masquerade 5th Edition, p.176
- specialty: Persuasion (Gaslighting) | Subterfuge (Coverups)
- discipline: Dominate | Animalism
- advantages: Herd ••
- flaws: Dark Secret • (Cleaver)

## Consensualist
- source: Vampire: The Masquerade 5th Edition, p.177
- specialty: Medicine (Phlebotomy) | Persuasion (Victims)
- discipline: Auspex | Fortitude
- humanity: +1
- flaws: Dark Secret • (Masquerade Breacher); Feeding • (Prey Exclusion: non-consenting)

## Farmer
- source: Vampire: The Masquerade 5th Edition, p.177
- specialty: Animal Ken (Specific Animal) | Survival (Hunting)
- discipline: Animalism | Protean
- humanity: +1
- flaws: Feeding •• (Vegan)
- restrictions: Ventrue may not pick this Predator type; cannot be picked at Blood Potency 3 or higher

## Osiris
- source: Vampire: The Masquerade 5th Edition, p.177
- specialty: Occult (specific tradition) | Performance (specific entertainment field)
- discipline: Blood Sorcery (Tremere only) | Presence
- advantages: three dots between Fame and Herd
- flaws: two dots between Enemies and Mythic Flaws
- note: Banu Haqim may take Blood Sorcery with this type (Player's Guide, p.106).

## Sandman
- source: Vampire: The Masquerade 5th Edition, p.177
- specialty: Medicine (Anesthetics) | Stealth (Break-in)
- discipline: Auspex | Obfuscate
- advantages: Resources •

## Scene Queen
- source: Vampire: The Masquerade 5th Edition, p.178
- specialty: Etiquette (specific scene) | Leadership (specific scene) | Streetwise (specific scene)
- discipline: Dominate | Potence
- advantages: Fame •
- flaws: Influence • (Disliked, outside your subculture) | Feeding • (Prey Exclusion: a different subculture from yours)

## Siren
- source: Vampire: The Masquerade 5th Edition, p.178
- specialty: Persuasion (Seduction) | Subterfuge (Seduction)
- discipline: Fortitude | Presence
- advantages: Looks •• (Beautiful)
- flaws: Enemy • (a spurned lover or jealous partner)

## Extortionist
- source: Player's Guide, p.107
- specialty: Intimidation (Coercion) | Larceny (Security)
- discipline: Dominate | Potence
- advantages: three dots between Contacts and Resources
- flaws: Enemy •• (the police, or a victim who escaped your extortion and wants revenge)
- pool: Strength or Manipulation + Intimidation
- note: also printed in Cults of the Blood Gods, p.150, as a Hecata feeding style; the mechanics are identical.

## Graverobber
- source: Player's Guide, p.108
- specialty: Occult (Grave Rituals) | Medicine (Cadavers)
- discipline: Fortitude | Oblivion
- advantages: Iron Gullet ••• (Feeding Merit); Haven •
- flaws: Herd •• (Obvious Predator)
- pool: Resolve + Medicine to sift the quiet dead for rancid blood; Manipulation + Insight to move among mourners
- note: the Cults of the Blood Gods p.150 printing omits the Haven dot and is otherwise identical. A cold corpse slakes up to 3 Hunger with the same penalties as bagged blood; a body already fed on, drained afterwards, or missing parts slakes less.

## Grim Reaper
- source: Player's Guide, p.108
- specialty: Awareness (Death) | Larceny (Forgery)
- discipline: Auspex | Oblivion
- humanity: +1
- advantages: Allies • | Influence • (in the medical community)
- flaws: Feeding • (Prey Exclusion: healthy mortals)
- pool: Intelligence + Awareness | Intelligence + Medicine

## Montero
- source: Player's Guide, p.108
- specialty: Leadership (Hunting Pack) | Stealth (Stakeout)
- discipline: Dominate | Obfuscate
- humanity: -1
- advantages: Retainers ••
- pool: Intelligence + Stealth with an experienced team; Resolve + Stealth waiting for the game to arrive

## Pursuer
- source: Player's Guide, p.108
- specialty: Investigation (Profiling) | Stealth (Shadowing)
- discipline: Animalism | Auspex
- humanity: -1
- advantages: Bloodhound • (Merit); Contacts • (morally flexible habitués of your hunting ground)
- pool: Intelligence + Investigation to find a victim nobody misses; Stamina + Stealth for long stalks

## Trapdoor
- source: Player's Guide, p.109
- specialty: Persuasion (Marketing) | Stealth (Ambushes or Traps)
- discipline: Protean | Obfuscate
- advantages: Haven •; then Retainers • | Herd • | a second Haven dot
- flaws: Haven Flaw: Creepy • | Haunted •
- pool: Charisma + Stealth if victims come anticipating a fun night; Dexterity + Stealth for trespassers and passersby; Wits + Awareness to navigate your den, adding your Haven dots

---

## Summary-sheet cross-check

The Player's Guide summary sheet (p.62, reprinted p.230) gives each type's
Discipline pair independently of the detailed entries above. The parser
requires the two to agree, which is a check that can fail: a transcription slip
in either place breaks it.

| Predator type | Disciplines |
|---|---|
| Alleycat | Celerity or Potence |
| Bagger | Blood Sorcery or Obfuscate |
| Blood Leech | Celerity or Protean |
| Cleaver | Dominate or Animalism |
| Consensualist | Auspex or Fortitude |
| Extortionist | Dominate or Potence |
| Farmer | Animalism or Protean |
| Graverobber | Fortitude or Oblivion |
| Grim Reaper | Auspex or Oblivion |
| Montero | Dominate or Obfuscate |
| Osiris | Blood Sorcery or Presence |
| Pursuer | Animalism or Auspex |
| Sandman | Auspex or Obfuscate |
| Scene Queen | Dominate or Potence |
| Siren | Fortitude or Presence |
| Trapdoor | Protean or Obfuscate |

## Thin-bloods

Thin-Bloods and other newly fledged vampires have not yet figured out a
Predator type, and **never gain Discipline dots from one** (Player's Guide,
p.62). This matters for the current chronicle, where most characters will be
Childer or Thin-Blooded.
