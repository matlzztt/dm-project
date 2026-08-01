# Thin-blood Merits and Flaws — hand-verified source

**This file is source, not output. Nothing regenerates it.**
`parse_chargen.py` derives `thin_blood_merits_flaws.json` from it.

Transcribed from *Vampire: The Masquerade* pp.182–184 by Matheus (2026-08-01).
Restructured here from the raw transcription; the wording is his, and the
column-break artifacts the PDF text layer introduced (`af flicted`, `sim ply`,
`crea eate`) are repaired with the repair recorded beside each one.

## The rule that makes them different

> These Merits and Flaws only apply to thin-blood characters. They have no dot
> value; each Flaw balances a Merit, and vice versa. They thus do not count
> against the maximum dots in Advantages and Flaws allowed to be selected
> during character creation or purchased through experience.

So a thin-blood takes **between one and three Merits and an equal number of
Flaws**, and none of it touches the 7 Advantage / 2 Flaw budget in
`character_creation.md`.

## Format

`##` heading per entry, then `key: value`. `excludes` names another entry on
this list that cannot be taken with it; `requires` names one that must be.
Both are enforced by the parser — a name that does not resolve is a
transcription error.

---

## Baby Teeth
- type: flaw
- text: You never developed fangs, or the ones you've got are useless for feeding. You either need to cut your victims open, or you extract their blood with a syringe.

## Bestial Temper
- type: flaw
- text: You are afflicted with the Beast equal to a full vampire. You need to test for frenzy as per the normal vampire rules.

## Branded by the Camarilla
- type: flaw
- text: In some cities, the rulers simply hunt down and destroy thin-bloods. In other cities, the merciful Sheriff merely brands them, forcibly and painfully, to remind them of their place. (Many are then hunted down and destroyed, often on perceived slights or simple whims.) You have such an unhealing brand, and the Camarilla makes sure to keep its eyes peeled for the moment you step out of line. You can take Camarilla Contact with this Flaw; the Camarilla thrives on double-dealing of this sort.

## Clan Curse
- type: flaw
- text: Remnants of your sire's Blood still flows through your veins, carrying traces of their ancient curse. You must pick a Clan Bane to suffer from, counting your Bane Severity as 1 for this purpose. You can only pick the Brujah or Gangrel Bane if you possess the Bestial Temper Flaw, and the Tremere Bane only if you have the Catenating Blood Merit.

## Dead Flesh
- type: flaw
- excludes: Lifelike
- text: Your Blood is not strong enough to completely sustain you, and as an effect, your flesh is in a constant state of putrefaction, with a greenish tint and faint stench of rot. Any medical inspection will immediately identify you as deceased, and you receive a one-die penalty to any face-to-face Social test with a mortal. You cannot take Lifelike if you take this Flaw.

## Mortal Frailty
- type: flaw
- excludes: Vampiric Resilience
- text: You cannot Rouse the Blood to mend, instead healing as a mortal (p. 126). You cannot take Vampiric Resilience if you take this Flaw.

## Shunned by the Anarchs
- type: flaw
- excludes: Anarch Comrades
- text: You broke an unwritten rule or thought yourself equal among equals, where some turned out more equal than others. In whichever case, the Anarchs of the regnum know of you and shun you. They'd rather throw you to the Camarilla than listen to your pleas. You cannot take Anarch Comrades if you take this Flaw.

## Vitae Dependency
- type: flaw
- text: Your Blood is unable to sustain vampiric powers by itself. Unless you drink enough vampire Blood to slake one Hunger each week you lose your ability to gain and use any Disciplines (including Thin-Blood Alchemy). You regain your powers as soon as you slake at least one Hunger with vampire Blood.

## Anarch Comrades
- type: merit
- text: You have befriended the members of an Anarch coterie who tolerate your presence or even affectionately treat you as their pet. They cumulatively act as a one-dot Anarch Mawla, as long as you don't deviate from the party line. Write them on the Relationship Map.

## Camarilla Contact
- type: merit
- text: You have caught the eye of a Camarilla recruiter who has promised you admittance and a chance at becoming a real vampire. All you need to do is keep your eyes and ears open, report on your and your coterie's activities, and be prepared to perform any task asked of you. You have the equivalent of a one-dot Camarilla Mawla who treats you badly. Write them on the Relationship Map.

## Catenating Blood
- type: merit
- text: You can create Blood Bonds and perform the Embrace as a regular vampire. Any vampire you create this way will be a thin-blood.

## Day Drinker
- type: merit
- text: Sunlight halves your Health tracker (rounded up), but otherwise simply removes your vampiric abilities, including all Disciplines and Health benefits, and does no other damage. You still suffer from Hunger, however, and sooner or later you'll need to sleep. If your health drops below your currently sustained damage levels as a result of this, you suffer the effects of Impairment or torpor (depending on type of damage) until you are clear of sunlight.

## Discipline Affinity
- type: merit
- grants_discipline: 1
- text: You have an affinity for a certain Discipline, picked at character creation. You gain a dot in this Discipline and can learn and retain additional dots in it through experience expenditures, as if you were a normal vampire. (The experience point cost is the same as an out-of-clan Discipline.) Drinking blood with matching Resonance does not reward you with any extra dots in this Discipline, temporary or not.

## Lifelike
- type: merit
- text: You have a heartbeat, can eat food, and enjoy sexual activities like a mortal. All but the most advanced medical inspections reveal nothing out of the ordinary, assuming they happen at night.

## Thin-blood Alchemist
- type: merit
- grants_discipline: 1
- text: The Duskborn change as they feed. Thin-Blood Alchemy is the mastery of this process. Whether it is spontaneous or a skill learned by comparing notes with other blood-cookers, you have gained one dot and one formula (p. 282) in Thin-blood Alchemy. You can purchase additional dots and formulae through experience as usual.

## Vampiric Resilience
- type: merit
- text: You suffer damage as a regular vampire, treating regular puncture and slashing wounds as Superficial damage.

---

## Repairs made to the raw transcription

The PDF's narrow columns split words across line breaks and the transcription
lost the hyphens. Each repair below joins two fragments into a word that the
same page uses elsewhere; none changes meaning.

| Raw | Repaired |
|---|---|
| `devel oped` | developed |
| `af flicted` | afflicted |
| `sim ply` | simply |
| `count ing` | counting |
| `inspec tion` | inspection |
| `affec tionately` | affectionately |
| `crea eate` | create *(a doubled fragment, not a split one)* |
| `abili ties` | abilities |
| `charac ter` | character |
| `experi ence` | experience |
| `compar ing` / `blood cookers` | comparing / blood-cookers |
| `(in cluding` | (including |

Two entries lost their bullet in the raw text and were glued to the preceding
one: **Mortal Frailty** ran on from Dead Flesh, and **Vitae Dependency** from
Shunned by the Anarchs. Both are restored as separate entries, which is what
makes the count come to 8 and 8.

**Vampiric Resilience** ends without a full stop in the transcription; the
period here is added.
