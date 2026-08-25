---
id: guide.character-creation
kind: guide
district: district.the-kettle
---

# Building a character at this power level

> **Unverified.** This file's rules citations have not been through this
> repo's page-by-page verification process — see
> [`../README.md`](../README.md#how-to-read-anything-in-here).

A walkthrough to a **legal** first-night character, for a table that knows the
setting cold and would rather not do arithmetic.

Every limit is from the **Player's Guide p.62 summary sheet**, hand-transcribed
and checked against the printed page by Matheus and living in this repo at
[`character_creation.md`](../../phase-1-extraction/out/character_creation.md).
That is a higher-trust source than anything I could retrieve, so it is what I
have used. Core-rulebook pages are cited where they add something the summary
sheet does not.

**You can machine-check the result.** See *Checking it* at the end — it works,
I ran it.

---

## Before step one: everybody here is a *childe*

The printed Sea of Time table has four rows. Only two of them are available to
this premise, and it is worth being exact about why, because the word
"neonate" means something narrower in the rules than in conversation.

| Row | Embraced | Generation | Blood Potency | Extra |
|---|---|---|---|---|
| **Childe** | within the last 15 years | 12th or 13th | **1** | — |
| **Childe (thin-blood)** | within the last 15 years | 14th, 15th or 16th | **0** | — |
| ~~Neonate~~ | between 1940 and a decade ago | 12th or 13th | 1 | **15 experience** |
| ~~Ancilla~~ | between 1780 and 1940 | 10th or 11th | 2 | +2/+2 dots, −1 Humanity, 35 experience |

They were Embraced **two nights ago**. Every one of them is a **Childe**, and
**nobody gets the 15 experience points.** Say that before a player finds the
row and asks, because "we're playing neonates" is how it has been described and
the table row called *Neonate* would hand out free XP that the premise does not
support. [The Kettle document](../districts/district.the-kettle.md) already has this
right — *Childer or Thin-Blooded* — and this is just the reason.

So the only real choice at the top of the sheet is:

| | Thin-blood | Childe (full vampire) |
|---|---|---|
| Generation | 14th–16th | 12th–13th |
| Blood Potency | **0** | **1** |
| Clan | none | one of 13, or Caitiff |
| Starting Disciplines | **none**, except by Merit | 2 dots + 1 dot |
| Frenzy | **never**, unless supernaturally provoked | normally |
| Damage from blades and bullets | **Aggravated** | Superficial |
| Sunlight | 1 **Superficial**/turn | 1 **Aggravated**/turn |
| Blush of Life | always on, free | 1 Rouse Check per night |
| Extra build budget | **1–3 Merits + equal Flaws, off-budget** | none |

These are not two difficulty settings. They are two different games sitting at
one table, and a player should choose with that in front of them.

---

## Step 1 — Who were you last week?

Core concept. For this premise it carries more weight than usual, because
**it is the whole character.** There is no vampire life to draw on, no sire to
have opinions about, no sect to have a position in. Everything on the sheet
came from a person who was alive on Tuesday.

Three questions, and the answers should be small:

- **What did you do at night?** Core pp.148–149 has a list of night-shift
  jobs and it is unusually useful here — security guard, sanitation worker,
  bartender, taxi driver, bike messenger, night-shift nurse or EMT, donut shop.
  A character who already worked nights has a life that still fits. One who
  did not has lost it, and lost it this week.
- **Who has noticed you are gone?** They died two nights ago. Somebody is
  currently calling their phone. This is where a Touchstone comes from.
- **Does your name still work?** Core p.148: if you died recently and secretly
  enough that the ATM card still works, keep the name. This is the Kettle —
  most of them died secretly enough.

*(No banned vocabulary applies here. This step is entirely mortal.)*

## Step 2 — Which kind of dead

**Thin-blood:** pick generation 14th, 15th or 16th. Blood Potency 0. No clan
and therefore **no Bane** (core p.216 [verified]: Bane Severity 0). Go to
Step 5b.

**Childe:** pick generation 12th or 13th. Blood Potency 1. Bane Severity 1.
Pick a clan — you take its **Bane**, which is not optional and is the clan's
actual cost.

| Clan | In-clan Disciplines | | Clan | In-clan Disciplines |
|---|---|---|---|---|
| Brujah | Celerity, Potence, Presence | | Banu Haqim | Blood Sorcery, Celerity, Obfuscate |
| Gangrel | Animalism, Fortitude, Protean | | Hecata | Auspex, Fortitude, Oblivion |
| Malkavian | Auspex, Dominate, Obfuscate | | Lasombra | Dominate, Oblivion, Potence |
| Nosferatu | Animalism, Obfuscate, Potence | | Ministry | Obfuscate, Presence, Protean |
| Toreador | Auspex, Celerity, Presence | | Ravnos | Animalism, Obfuscate, Presence |
| Tremere | Auspex, Blood Sorcery, Dominate | | Salubri | Auspex, Dominate, Fortitude |
| Ventrue | Dominate, Fortitude, Presence | | Tzimisce | Animalism, Dominate, Protean |
| **Caitiff** | **any two you like** | | **Thin-blood** | **none** |

*(Source: `phase-1-extraction/out/clans.json`, 171/171 fragments traced to the
printed page. Use `get_clan` on the MCP server for the full Bane text — it is
an exact lookup, not a search.)*

**Caitiff is the obvious fit and has a real cost.** No sire means no clan is
the honest reading of the premise, and both existing Kettle Kindred are
Caitiff. The price is the Caitiff Bane, *Outcast*: Disciplines improve more
slowly — **6 experience per new level instead of 5** (core p.151 [verified
table]). At the pace of a street chronicle that is a genuine tax, and it is
also the only mechanical acknowledgement in the game that nobody taught them
anything.

> **A note on the banned vocabulary.** The player picks a clan; the character
> has no idea there are clans. Nobody says "Brujah" at the table. What the
> character has is a temper that arrives faster than it should.

## Step 3 — Attributes

Nine Attributes, one exact spread, no substitutions:

```
   one at 4      three at 3      four at 2      one at 1
```

- **mental:** Intelligence, Wits, Resolve
- **physical:** Strength, Dexterity, Stamina
- **social:** Charisma, Manipulation, Composure

**Two of these are secretly your survival stats**, and a lore-first player will
dump both without noticing:

| | Formula | What it does at this power level |
|---|---|---|
| **Health** | Stamina + 3 | Stamina 1 gives you **four boxes**. In direct sunlight at 1 Aggravated/turn, that is four turns to torpor |
| **Willpower** | Composure + Resolve | This is your **frenzy resistance pool**. Composure 2 + Resolve 1 = 3 dice, plus 2 from Humanity, against Difficulty 4 for direct sunlight |

Say that out loud before anyone writes. Resolve looks like the least
interesting Attribute on the sheet and it is half of whether the Beast gets to
drive.

## Step 4 — Skills

Pick **one** distribution. All 27 Skills are listed in
[`character_creation.md`](../../phase-1-extraction/out/character_creation.md)
with their dot descriptions.

| | Shape | Skills with dots | Total dots |
|---|---|---|---|
| **Jack of all trades** | one at 3, eight at 2, ten at 1 | 19 | **29** |
| **Balanced** | three at 3, five at 2, seven at 1 | 15 | 26 |
| **Specialist** | one at 4, three at 3, three at 2, three at 1 | 10 | 22 |

**Jack of all trades is stronger at this power level than it looks, and the
reason is the automatic-win rule.** A pool of twice the Difficulty wins with no
roll (core p.120). Most street tasks sit at Difficulty 2. Attribute 3 + Skill 1
is four dice, which is **twice two** — so a single dot in a Skill converts a
whole category of routine actions into things you simply do.

Ten Skills at 1 is therefore ten fewer conversations about whether to roll.
That serves the pacing you want more than a fourth dot in Brawl does.

**Free specialties** (+1 die each, one per roll ever):

- One free, in any Skill with dots.
- One more automatically in each of **Craft, Academics, Science and
  Performance**, if the character has dots in them.
- One more from the predator type — **which they do not have yet.** See below.

A purely street-facing spread (no Academics, no Craft, no Science, no
Performance) gets **one specialty total.** That is not wrong, but it is a cost
nobody notices until session four.

## Step 5a — Disciplines, for a childe

**Two dots in one, one dot in another.** From your clan's three; a Caitiff
picks any two Disciplines at all.

Then pick **one power per dot**, from the levels you have:

> Two dots buys **one level 1 and one level 2 power, or two level 1 powers.**
> Never two level 2. A higher-level power may be traded downward, never upward.

At Blood Potency 1 you also get one small mercy: **roll two dice and take the
highest on Rouse Checks for level 1 Discipline powers only** (core p.217). Not
level 2. Not rising, not Blush of Life, not mending.

**No Discipline above 3 in this chronicle**, per the brief — which at creation
is not a constraint at all, since 2 is your ceiling anyway. It becomes one at
about session twenty.

## Step 5b — Disciplines, for a thin-blood

**A thin-blood gets no Disciplines.** Not a reduced list — none.

There are exactly two doors, and both are Thin-Blood Merits from Step 6:

| Merit | Gives |
|---|---|
| **Discipline Affinity** | one dot in **any one Discipline**, picked now, and you can buy more with experience at the out-of-clan rate (7 × new level) |
| **Thin-blood Alchemist** | one dot **and one formula** in Thin-Blood Alchemy (core pp.282–283) |

Both, if you want, at the cost of two of your three Merit slots.

> **The trap this repo already fell into once.** `coterie.py` used to hand
> thin-bloods a predator type's free Discipline dot. It is not legal — a
> thin-blood cannot hold a Discipline dot from any source but those two Merits.
> The validator caught it, along with the matching bug where the validator
> itself applied the 2+1 rule to thin-bloods, whom the summary sheet exempts.
> If a thin-blood at your table later picks a predator type, **they get the
> specialty and the Advantages, and not the Discipline dot.**

## Step 6 — Advantages and Flaws

**7 points of Advantages. 2 points of Flaws.** Advantages are Merits (core
pp.179–182) and Backgrounds (pp.184–194).

Thin-bloods **additionally** take **1–3 Thin-Blood Merits and the same number
of Thin-Blood Flaws** (core pp.182–184). These have no dot value and **do not
touch the 7/2 budget at all.**

### Ruled out by the premise

Not house rules — consequences of the characters not knowing that vampire
society exists. Cut these before anyone shops.

| Ruled out | Page | Why |
|---|---|---|
| **Status** | p.196 (coterie list) | Standing in a sect they have never heard of |
| **Mawla** | p.192 | A Kindred mentor. They know no Kindred |
| Thin-blood: **Anarch Comrades** | pp.182–184 | names a sect |
| Thin-blood: **Camarilla Contact** | pp.182–184 | names a sect |
| Thin-blood: **Branded by the Camarilla** | pp.182–184 | names a sect |
| Thin-blood: **Shunned by the Anarchs** | pp.182–184 | names a sect |

That leaves a thin-blood with **six usable Merits and six usable Flaws** out of
eight and eight, which is still plenty of room and does not need padding.

**Influence (p.187) stays in.** It is *mortal* influence — city government,
unions, media — and it is one of the most useful things anyone at this table
can buy in a district built out of who owes whom.

### What is actually worth buying in the Kettle

Curated, not exhaustive. Individual page numbers below are verified; the wider
Merits and Backgrounds chapters are pp.179–194.

| Advantage | Page | Why here |
|---|---|---|
| **Haven** | pp.188–189 | Read this one first. **A character with zero dots still has somewhere to sleep** — a blacked-out room, a crypt, a suicide's grave — so this is not compulsory. But each dot adds a die to *awakening* rolls, and the **No Haven** Flaw means finding a new resting place every single morning, on a roll. In a district with eleven acres of roofless factory, that Flaw is a whole subplot |
| **Contacts** | pp.185–186 | One person who can get you one thing. Cheap, and it puts a name on the Relationship Map immediately |
| **Allies** | pp.184–185 | Mortals who help willingly, roughly once per story, and who **do not know vampires exist.** Built from Effectiveness × Reliability, max six points in one Ally |
| **Herd** | pp.189–190 | Slake your Herd rating in Hunger per week with no roll. **The single most powerful thing on this list at Hunger 3** — and its paired Flaw, *Obvious Predator*, is −2 dice to hunt and no Herd at all, which is a character concept in itself |
| **Retainers** | p.194 | One loyal person. Note the paired *Stalkers* Flaw |
| **Resources**, **Mask**, **Influence** | pp.184–194, Influence p.187 | Money, a working identity, and pull in the mortal city. Mask is worth a serious look given nobody's phone works |
| **Linguistics** | p.179 | Foreign languages live here, not in Academics |

**Coterie Backgrounds exist and you should probably not use them yet** (core
pp.196–197). They are bought from a shared pool and belong to the group — and
these characters are not a group. If they become one, this is a concrete
mechanical reward for it, which is a better use than spending it now.

### Thin-Blood Merits and Flaws, ranked for this district

Full text in
[`thin_blood_merits_flaws.md`](../../phase-1-extraction/out/thin_blood_merits_flaws.md).
Take between one and three, and an equal number of Flaws.

| Merit | What it changes |
|---|---|
| **Vampiric Resilience** | Blades and bullets become Superficial again. **In the Kettle this is the difference between a knife being a nuisance and a knife being the end** |
| **Discipline Affinity** | Your only route to a Discipline you can improve |
| **Day Drinker** | Sunlight halves your Health tracker and **does no damage**. It removes your powers instead. This rewrites the first-night scene for whoever takes it |
| **Lifelike** | Heartbeat, food, sex. Passes all but advanced medical inspection at night |
| **Thin-blood Alchemist** | One dot and one formula of Alchemy |
| **Catenating Blood** | You can Blood Bond and Embrace. Anything you make is a thin-blood |

| Flaw | What it costs | Excludes |
|---|---|---|
| **Bestial Temper** | **You frenzy as a full vampire.** The biggest single trade on this page — it hands back the one clean advantage of being a thin-blood | — |
| **Vitae Dependency** | Slake 1 Hunger from *vampire blood* every week or lose all Disciplines. **There are two vampires in this district and neither is friendly.** This is a plot engine, not a Flaw | — |
| **Baby Teeth** | No usable fangs. You cut them open or use a syringe. Every feeding is now visibly a crime scene | — |
| **Clan Curse** | Pick a clan Bane and suffer it at Severity 1 | Brujah/Gangrel Banes need *Bestial Temper*; Tremere needs *Catenating Blood* |
| **Dead Flesh** | Visibly rotting. −1 die on face-to-face Social with mortals; any medical inspection reads *deceased* | *Lifelike* |
| **Mortal Frailty** | You cannot Rouse to mend. You heal as a mortal | *Vampiric Resilience* |

## Step 7 — Convictions and Touchstones

**One to three Convictions** (core p.172), and **one Touchstone per Conviction**
(p.173). Zero is legal and Humanity burns much faster.

A Touchstone **must be a living human being.** Per the brief, these come from
each character's pre-Kindred life — a partner, a parent, a sibling, the
neighbour who fed the cat, the person they were on their way to see.

Two things worth saying at the table:

- **Touchstones go on the Relationship Map** (core p.142, PG p.210), and this
  is where the players start filling in the blank right-hand margin — see
  [`../relationships/map.md`](../relations/map.md). It is the only
  PC-side content the premise permits at Session 0, which makes it more
  important than usual, not less.
- **Convictions interlock with Chronicle Tenets** — a Tenet violation
  committed in service of a Conviction earns fewer Stains (p.239). Matheus is
  setting the Tenets in person. **Write the Convictions after the Tenets, or
  they will not interlock with anything.**

## Step 8 — The last few numbers

| | |
|---|---|
| **Humanity** | **7.** Core p.149 lets the ST allow **8** in an all-fledgling chronicle. This is one, and both Kettle Kindred are written at 8. Taking it costs nothing and gains an extra empty box before degeneration, plus the ability to rise an hour before sunset (p.237) |
| **Health** | Stamina + 3 |
| **Willpower** | Composure + Resolve |
| **Hunger** | **Not printed anywhere.** See the gap report in [`../reference/rules-quickref.md`](../reference/rules-quickref.md). Recommendation: start at **3** |
| **Ambition** | Long-term. **Recovers 1 Aggravated Willpower at the end of any session you worked toward it** (p.159) |
| **Desire** | Short-term, changes often. **Recovers 1 Superficial Willpower, once per session, the moment you act on it** (p.159) |

Those last two rows are the reason to bother filling in Ambition and Desire.
They are the only reliable Willpower income in the game other than the start of
a session, and a table that treats them as flavour text will play the whole
chronicle two dice short. Say it once.

---

## The predator type hole, and what to do about it

Predator types are out of scope by design — they get worked out in play. But
the printed creation procedure grants each character, **from their predator
type**: one Skill specialty, **one Discipline dot**, sometimes a Humanity
modifier, and a package of Advantages and Flaws that do not count against 7/2.

At this power level a Discipline dot is **a third of their entire allocation**.
Skipping it silently is not neutral.

Three ways to handle it. I recommend the first.

| | |
|---|---|
| **Defer and backfill** *(recommended)* | Build without it. The night a character settles into how they hunt, they receive the whole package — specialty, Discipline dot, Advantages, Flaws, Humanity modifier — retroactively. **The character is mechanically incomplete because they are narratively incomplete**, and the moment they stop being one they stop being the other. It also gives you a concrete, satisfying reward for a scene that would otherwise be pure roleplay |
| Grant unassigned now | They hold one floating specialty and one floating Discipline dot to name later. Keeps everyone on the printed power curve. Costs the reward beat |
| Skip it permanently | Everyone is one Discipline dot and one specialty down forever. Consistent, and it makes the whole chronicle slightly grimmer. Defensible, but decide it deliberately rather than by omission |

Whichever you pick: **a thin-blood never receives the Discipline dot**, only
the specialty and the Advantages. See Step 5b.

---

## Checking it

`validate_character.py` takes a character as JSON and applies both the standing
legality rules and, with `--at-creation`, the Player's Guide p.62 creation
limits. It reports **errors** (a printed rule is contradicted) and **notes**
(legal but worth knowing). I ran everything below; the commands work.

```bash
cd phase-3-generators && python validate_character.py --json - --at-creation < character.json
```

Fields it reads: `name`, `source`, `clan`, `generation`, `blood_potency`,
`humanity`, `attributes`, `skills`, `disciplines`, `thin_blood_merits`,
`predator_type`. Exit code is 1 if any error fired, 0 otherwise.

**Redirect its output to a file rather than piping it through another program**
— it emits UTF-8 deliberately (the em dashes are real), and an intermediate
process with the wrong encoding will mangle them. Straight to a file is clean;
I checked the bytes.

**One limitation, observed:** it does **not** check that a thin-blood's Merits
and Flaws are equal in number. A character with three Merits and no Flaws
passes. That balance is on you.

### Worked example — a childe

Brujah, 13th generation, Blood Potency 1, Humanity 7. Balanced Skills.
**Validates clean:** `[]`, exit 0.

```json
{"name":"example","source":"session 0","clan":"Brujah","generation":13,
 "blood_potency":1,"humanity":7,
 "attributes":{"Wits":4,"Strength":3,"Dexterity":3,"Composure":3,
   "Stamina":2,"Charisma":2,"Manipulation":2,"Intelligence":2,"Resolve":1},
 "skills":{"Athletics":3,"Brawl":3,"Streetwise":3,
   "Awareness":2,"Larceny":2,"Stealth":2,"Subterfuge":2,"Insight":2,
   "Drive":1,"Etiquette":1,"Intimidation":1,"Melee":1,"Persuasion":1,
   "Survival":1,"Technology":1},
 "disciplines":{"Celerity":2,"Potence":1}}
```

Derived: **Health 5** (Stamina 2 + 3). **Willpower 4** (Composure 3 +
Resolve 1). Frenzy resistance = **6 dice** (Willpower 4 + Humanity 7 ÷ 3 = 2)
against Difficulty 4 for direct sunlight — which is roughly even odds, and
he has no choice about rolling it. **One free specialty**, because nothing in
that Skill list grants an automatic one.

That Resolve 1 is the lesson. It looked free.

### Worked example — a thin-blood

15th generation, Blood Potency 0, Humanity 7. Balanced Skills.
Merits: **Discipline Affinity (Obfuscate), Lifelike, Vampiric Resilience.**
Flaws to balance: **Bestial Temper, Vitae Dependency, Baby Teeth.**
**Validates clean:** one note, exit 0.

```json
{"name":"example","source":"session 0","clan":"Thin-blood","generation":15,
 "blood_potency":0,"humanity":7,
 "attributes":{"Composure":4,"Wits":3,"Dexterity":3,"Manipulation":3,
   "Stamina":2,"Charisma":2,"Intelligence":2,"Resolve":2,"Strength":1},
 "skills":{"Streetwise":3,"Insight":3,"Subterfuge":3,
   "Awareness":2,"Stealth":2,"Persuasion":2,"Medicine":2,"Technology":2,
   "Athletics":1,"Drive":1,"Larceny":1,"Etiquette":1,"Investigation":1,
   "Occult":1,"Academics":1},
 "disciplines":{"Obfuscate":1},
 "thin_blood_merits":["Discipline Affinity","Lifelike","Vampiric Resilience"]}
```

The note it returns — *"a thin-blood with Obfuscate: thin-bloods have no
in-clan Disciplines, though the Thin-Blood Alchemy Merit and rare cases
exist"* — is **expected and correct.** Discipline Affinity is exactly the rare
case it is describing. The validator reports rather than enforces, which is
the whole design: an error would be a claim that a printed rule is broken, and
this one is not.

Derived: **Health 5. Willpower 6** (Composure 4 + Resolve 2). **Two
specialties** — one free, one automatic from Academics.

And look at what those two characters do side by side. She took *Bestial
Temper*, so she frenzies — with **8 dice** to resist, against his 6. **The
thin-blood who chose to have a Beast is better at controlling it than the
childe who had no say.** That is the sheet doing the theme's work for you, and
it came out of two Attribute picks.

---

## Legality checklist

If you would rather not run anything:

- [ ] Generation matches Blood Potency: **14–16 → BP 0**, **12–13 → BP 1**
- [ ] Attributes are exactly **one 4, three 3s, four 2s, one 1**
- [ ] Skills match **one** of the three printed distributions, exactly
- [ ] Childe: **two dots in one Discipline, one in another**, both in clan
      (Caitiff: any two)
- [ ] One power per Discipline dot, **and no two powers at the same level as
      the dot count** — 2 dots is never two level-2 powers
- [ ] Thin-blood: **zero Disciplines**, unless from *Discipline Affinity* or
      *Thin-blood Alchemist*
- [ ] Thin-blood: **1–3 Merits and the same number of Flaws**, and no Flaw
      excludes a Merit taken (*Dead Flesh*/*Lifelike*,
      *Mortal Frailty*/*Vampiric Resilience*)
- [ ] Advantages ≤ 7 points, Flaws ≥ 2 points (thin-blood traits excluded)
- [ ] No **Status**, no **Mawla**, no sect-named thin-blood trait
- [ ] Humanity **7** (or 8 if you took the all-fledgling permission)
- [ ] Health = Stamina + 3; Willpower = Composure + Resolve
- [ ] Convictions written **after** the Chronicle Tenets, one Touchstone each,
      every Touchstone a living human from the character's mortal life
- [ ] Ambition and Desire both filled in, and both explained out loud
- [ ] Nobody has written the word *Camarilla*, *Anarch*, *Prince* or
      *Masquerade* anywhere on the sheet

---

## Provenance

**Printed:** every limit, from the Player's Guide p.62 summary sheet via
`character_creation.md` (hand-verified) and `thin_blood_merits_flaws.md`
(hand-verified, core pp.182–184). Clan Disciplines from `clans.json`. Core page
citations verified against the corpus individually.

**Verified by running it:** both worked examples pass
`validate_character.py --at-creation`; the observed limitation about
Merit/Flaw balance is from an actual test, not an assumption.

**Invented:** the recommendation of *jack of all trades* and the reasoning about
automatic wins; the curated Advantage list; the ranking of thin-blood traits
for this district; the three ways to handle the predator-type hole; the two
worked examples and the comparison between them.

**Ruled out by the premise, not by the book:** Status, Mawla and the four
sect-named thin-blood traits. Those are legal characters in any other V5 game.
