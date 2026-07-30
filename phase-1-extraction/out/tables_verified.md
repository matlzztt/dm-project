# CORE rulebook — verified tables

Source of truth for the 28 table candidates found in
`CORE - Vampire The Masquerade 5th Edition.pdf`. Hand-transcribed by combining
each cropped region image (for column and row assignment) with the complete raw
region text (for exact strings, so no digit is ever misread).

Edit this file to correct anything; `build_tables.py` regenerates the JSON and
the HTML review page from it.

Header format: `### <id> | p<printed page> | <confidence> | <status> | <title>`

- `confidence: verified` — checked against the printed book by a human
- `confidence: high` — layout confirmed against the crop image
- `confidence: medium` — structure unambiguous from raw text; not visually checked
- `confidence: low` — a real ambiguity remains, needs a human decision
- `status: table` / `not_a_table`

All 24 tables here are `verified`: Matheus reviewed the set against the book on
2026-07-30 and corrected four things — the Blood Potency feeding penalties
(p216), a shared Notes cell on p212, the structure of p228, and a row split on
p324. Details are in each table's note.

**Lesson recorded for the pipeline:** `medium` (raw text only, no crop) is safe
for simple two-column label→value tables and unsafe for anything else. Every
error found was a *row or cell grouping* error — content shared across rows, or
two columns that are paired rather than independent. Grouping is exactly the
information the text layer does not carry.

---

### p119-t1 | p119 | verified | table | Difficulty of Action

| Difficulty of Action | Difficulty Number |
|---|---|
| Routine (striking a stationary target, convincing a loyal friend to help you) | 1 success |
| Straightforward (seducing someone who's already in the mood, intimidating a weakling) | 2 successes |
| Moderate (replacing a car's sound system, walking a tightrope) | 3 successes |
| Challenging (locating the source of a whisper, creating a memorable piece of art) | 4 successes |
| Hard (convincing a cop that this isn't your cocaine, rebuilding a wrecked engine block) | 5 successes |
| Very Hard (running across a tightrope while under fire, calming a hostile and violent mob) | 6 successes |
| Nearly Impossible (finding one specific homeless person in Los Angeles in one night, flawlessly reciting a long text in a language you don't speak) | 7 or more successes |

### p151-t2 | p151 | verified | table | Trait Costs: Experience

> note: Printed caption is "TRAIT COSTS: EXPERIENCE". The left column has no
> printed header of its own; "Points" heads the right column only.

| Trait | Points |
|---|---|
| Increase Attribute | New level x 5 |
| Increase Skill | New level x 3 |
| New Specialty | 3 |
| Clan Discipline | New level x 5 |
| Other Discipline | New level x 7 |
| Caitiff Discipline | New level x 6 |
| Blood Sorcery Ritual | Ritual level x 3 |
| Thin-Blood Formula | Formula level x 3 |
| Advantage | 3 per dot |
| Blood Potency | New level x 10 |

### p196-t3 | p196 | verified | table | Chasse — Geographical Equivalent

| Chasse | Geographical Equivalent |
|---|---|
| • | One city block, one suburban gated community |
| •• | Two to four blocks, one park and its entrances, one small site (tourist landmark, hospital, mall) |
| ••• | Eight blocks on both sides of a major street, one medium site (airport, major employer, casino, college) |
| •••• | One neighborhood or defined district, a square kilometer, everything along one highway or major street, one major site (large university, amusement park) |
| ••••• | Three neighborhoods, a large group of features ("all parks on the South Side," "all hospitals in Queens," "all highways south of the river") |

### p212-t4 | p212 | verified | table | Feeding — Hunger Slaked by Source

> note: Several rows share one Notes cell in the printed table — the three animal
> rows share one, and "Sip from human" / "Maximum non-harmful drink from human"
> share "Includes licking wound closed". Shared notes are repeated per row here
> so each row stands alone as a record.

| Source | Hunger Slaked | Time | Notes |
|---|---|---|---|
| Multiple small animals (three to four cats, a dozen or more rats) | 1 | One scene | Slakes no Hunger for vampires above Blood Potency 2; Animal Resonance; No Dyscrasia |
| Medium-sized animal (raccoon, dog, coyote) | 1 | One turn | Slakes no Hunger for vampires above Blood Potency 2; Animal Resonance; No Dyscrasia |
| Large animal (horse) | 2 | One scene | Slakes no Hunger for vampires above Blood Potency 2; Animal Resonance; No Dyscrasia |
| Blood bag | 1 | One turn | Slakes no Hunger for vampires above Blood Potency 2; No Resonance or Dyscrasia |
| Sip from human | 1 | Three turns | Includes licking wound closed |
| Maximum non-harmful drink from human | 2 | One scene | Includes licking wound closed |
| Harmful drink from human that risks death unless treated | 1-4 | One turn per Hunger slaked | Aggravated damage equals Hunger slaked; Human rolls Strength + Stamina against a Difficulty equal to Hunger slaked to survive blood loss |
| Human drained and killed | 5 | 5 turns | Only way to reach Hunger 0 (zero) |

### p216-t5 | p216 | verified | table | Blood Potency

> note: Feeding Penalty resolved against the book. The apparent misalignment was
> the cell for Blood Potency 6 overflowing into row 7 — meaning 6 and 7 share
> one penalty block, as do 8 and 9. The shared text is repeated per row here so
> each row stands alone as a record.

| Blood Potency | Blood Surge | Damage Mended (per Rouse Check) | Discipline Power Bonus | Discipline Rouse Check Re-roll | Bane Severity | Feeding Penalty |
|---|---|---|---|---|---|---|
| 0 | None | 1 point of Superficial damage | None | None | 0 | No effect |
| 1 | Add 1 die | 1 point of Superficial damage | None | Level 1 | 1 | No effect |
| 2 | Add 1 die | 2 point of Superficial damage | Add 1 die | Level 1 | 1 | Animal and bagged blood slakes half Hunger |
| 3 | Add 2 dice | 2 point of Superficial damage | Add 1 die | Level 2 and below | 2 | Animal and bagged blood slakes no Hunger |
| 4 | Add 2 dice | 3 point of Superficial damage | Add 2 dice | Level 2 and below | 2 | Animal and bagged blood slakes no Hunger; Slake 1 less Hunger per human |
| 5 | Add 3 dice | 3 point of Superficial damage | Add 2 dice | Level 3 and below | 3 | Animal and bagged blood slakes no Hunger; Slake 1 less Hunger per human; Must drain and kill a human to reduce Hunger below 2 |
| 6 | Add 3 dice | 3 point of Superficial damage | Add 3 dice | Level 3 and below | 3 | Animal and bagged blood slakes no Hunger; Slake 2 less Hunger per human; Must drain and kill a human to reduce Hunger below 2 |
| 7 | Add 4 dice | 3 point of Superficial damage | Add 3 dice | Level 4 and below | 4 | Animal and bagged blood slakes no Hunger; Slake 2 less Hunger per human; Must drain and kill a human to reduce Hunger below 2 |
| 8 | Add 4 dice | 4 point of Superficial damage | Add 4 dice | Level 4 and below | 4 | Animal and bagged blood slakes no Hunger; Slake 2 less Hunger per human; Must drain and kill a human to reduce Hunger below 3 |
| 9 | Add 5 dice | 4 point of Superficial damage | Add 4 dice | Level 5 and below | 5 | Animal and bagged blood slakes no Hunger; Slake 2 less Hunger per human; Must drain and kill a human to reduce Hunger below 3 |
| 10 | Add 5 dice | 5 point of Superficial damage | Add 5 dice | Level 5 and below | 5 | Animal and bagged blood slakes no Hunger; Slake 3 less Hunger per human; Must drain and kill a human to reduce Hunger below 3 |

### p220-t6 | p220 | verified | table | Sample Hunger Frenzy Triggers

| Provocation | Difficulty |
|---|---|
| Sight of open wound or overpowering smell of blood while at Hunger 4 or higher | 2 |
| Taste of blood while at Hunger 4 or higher | 3 |
| Fail Rouse Check while at Hunger 5 | 4 |

### p220-t7 | p220 | verified | table | Sample Fury Frenzy Triggers

| Provocation | Difficulty |
|---|---|
| Friend killed | 2 |
| Lover or Touchstone hurt | 3 |
| Lover or Touchstone killed | 4 |
| Physical provocation or harassment | 2 |
| Insulted by inferior | 2 |
| Public humiliation | 2 |

### p220-t8 | p220 | verified | table | Sample Terror Frenzy Triggers

| Provocation | Difficulty |
|---|---|
| Bonfire | 2 |
| Inside a burning building | 3 |
| Being burned | 2 |
| Obscured sunlight (through window, etc.) | 3 |
| Fully exposed to direct sunlight | 4 |

### p226-t9 | p226 | verified | table | The Four Humors

| Humor | Element | Jungian Function | Hormone | Emotions and Conditions |
|---|---|---|---|---|
| Choleric | Fire | Feeling | Adrenaline | Angry, violent, bullying, passionate, envious |
| Melancholy | Earth | Thinking | Thyroid | Sad, scared, intellectual, depressed, grounded |
| Phlegmatic | Water | Intuition | Pituitary | Lazy, apathetic, calm, controlling, sentimental |
| Sanguine | Air | Sensation | Testosterone/estrogen | Horny, happy, addicted, active, flighty, enthusiastic |

### p227-t10 | p227 | verified | table | Resonance and Disciplines

| Resonance | Disciplines |
|---|---|
| Choleric | Celerity, Potence |
| Melancholy | Fortitude, Obfuscate |
| Phlegmatic | Auspex, Dominate |
| Sanguine | Blood Sorcery, Presence |
| Animal Blood | Animalism, Protean |

### p228-t11 | p228 | verified | table | Random Temperament and Random Resonance

> note: One table with two paired columns. An earlier pass wrongly split it into
> two independent roll tables — the raw text lists the two columns as
> consecutive runs, and without the crop there is no way to tell a paired
> two-column table from two separate ones. Corrected against the book.

| Random Temperament | Random Resonance |
|---|---|
| 1-5: Well-balanced, negligible Resonance | 1-3: Phlegmatic |
| 6-8: Fleeting | 4-6: Melancholy |
| 9-0: Intense, potentially acute: roll again below | 7-8: Choleric |
| 1-8: Intense, 9-0: Acute | 9-0: Sanguine |

### p240-t12 | p240 | verified | table | Stains from Touchstone Actions

| Action | Stains |
|---|---|
| Blood Bonding a mortal | +1 |
| Embracing a mortal | +2 |
| Touchstone damaged | +1 |
| Touchstone damaged by your actions | +2 |
| Touchstone destroyed | +2 |
| Touchstone destroyed by your actions | +3 |

### p241-t13 | p241 | verified | table | Humanity

> note: **Errata applied.** The printed table lists "Humanity 7" twice; the
> V5 Rules Errata 1.0 states the second instance should read "Humanity 5". That
> is corrected below. This is independent confirmation that the extraction is
> faithful — it reproduced the exact defect the errata names.

| Humanity | Dice Added to Resist Frenzy | Torpor Length |
|---|---|---|
| Humanity 9 | 3 | Three days |
| Humanity 8 | 2 | One week |
| Humanity 7 | 2 | Two weeks |
| Humanity 6 | 2 | One month |
| Humanity 5 | 1 | One year |
| Humanity 4 | 1 | One decade |
| Humanity 3 | 1 | Five decades |
| Humanity 2 | 0 | One century |
| Humanity 1 | 0 | Five centuries |

### p283-t14 | p283 | verified | table | Thin-Blood Alchemy — Effect of the Mixture

| Successes | Effect of the Mixture |
|---|---|
| 2 | Power weak, fluky, or late in happening |
| 4 | Power works as intended |
| 6 | Power increased in effect |

### p302-t15 | p302 | verified | table | Cover

> note: The errata says this table should end with "Murder Hole" and that two
> further rows ("Very Hard", "Nearly Impossible") should be ignored. The
> extracted region already ends at Murder Hole, so nothing needed removing.

| Cover | Dice Modifier |
|---|---|
| No cover | -2 |
| Concealment only (bushes, a small tree vs rifle calibre bullets) | -1 |
| Hard Cover (a car engine block, the corner of a concrete building) | +/- 0 |
| Entrenchment (sandbags, military bunker) | +1 |
| Murder Hole (IFV firing slit) | +2 |

### p303-t16 | p303 | verified | table | Crippling Injury

| Aggravated Damage + Roll | Crippling Injury |
|---|---|
| 1-6 | Stunned: Spend 1 point of Willpower or lose a turn. |
| 7-8 | Severe head trauma: Make Physical rolls at -1; Mental rolls at -2 |
| 9-10 | Broken limb or joint: Make rolls at -3 when using the affected limb, or Blinded: Make vision-related rolls (including combat) at -3. Storyteller decides which makes most sense for this combat |
| 11 | Massive wound: Make all rolls at -2, add +1 to all additional damage suffered |
| 12 | Crippled: Same effects as Broken, but limb is lost or mangled beyond use |
| 13+ | Death (mortal) or immediate torpor (vampire) |

### p304-t17 | p304 | verified | table | Weapon Damage Values

> note: Row grouping confirmed from the crop — several weapons share one damage
> value. Footnote on the stake continues past the crop edge.

| Weapon | Damage Value |
|---|---|
| Improvised weapon, stake* | +0 |
| Light impact (brass knuckles) | +1 |
| Heavy impact (baton, club, tire iron, baseball bat) | +2 |
| Light piercing (crossbow bolt, switchblade) | +2 |
| Light gunshot (.22 pistol) | +2 |
| Heavy melee (broadsword, fire axe) | +3 |
| Medium gunshot (.308 rifle (single-shot), 9 mm pistol, shotgun at effective range) | +3 |
| Heavy gunshot (12-gauge shotgun (close range only), .357 Magnum) | +4 |
| Huge melee (claymore, steel beam) | +4 |

\* If an attacker with a wooden stake succeeds at a called shot to a vampire's heart and inflicts 5+ damage, [footnote continues beyond the cropped region].

### p304-t18 | p304 | verified | table | Armor

| Armor Type | Armor Value |
|---|---|
| Reinforced clothing/heavy leathers | 2 (zero vs. bullets) |
| Ballistic cloth | 2 |
| Kevlar vest/flak jacket | 4 |
| Tactical SWAT/military armor (one-die penalty to Dexterity rolls) | 6 |

### p305-t19 | p305 | verified | table | Audience or Witnesses — Extra Willpower Damage

| Audience or Witnesses | Extra Willpower Damage |
|---|---|
| Opponents only | +0 |
| Your coterie | +1 |
| Kindred whose opinions you value for themselves: your mentor, lover, etc. | +2 |
| Primogen, Harpies, or other socially important figures; another serious rival besides your current opponent | +3 |
| The Prince, Baron, or another powerful figure | +4 |

### p308-t20 | p308 | verified | table | Hunting Ground Difficulty

| Hunting Ground | Difficulty |
|---|---|
| Slum neighborhood, Skid Row, public housing projects or banlieues, the Rack | 2 |
| Bohemian or hipster neighborhood, gentrifying or blighted working-class neighborhood | 3 |
| Healthy working-class neighborhood, downtown business district, tourist district, airport or casino | 4 |
| Manufacturing, warehouse, or port district; urban parkland; middle class suburban sprawl | 5 |
| Wealthy neighborhood | 6 |

### p324-t21 | p324 | verified | table | Chasse — Possible Geographical Equivalents

> note: Dot ratings do not appear in the text layer at all (they are drawn
> glyphs) and were read from the crop. The 5-dot row is a single row whose cell
> holds two lines; the vertical gap between them is leading, not a row break.

| Chasse | Possible Geographical Equivalents |
|---|---|
| • | Single very large apartment building, one residential or industrial city block |
| •• | Two to four blocks, one park, one small site (hospital, tourist landmark, mall) |
| ••• | Eight blocks on a major street, one medium site (airport, major employer, casino, college), small domain of authority |
| •••• | One square kilometer, one district, one large site (amusement park, university), medium domain of authority |
| ••••• | One of these is the Prince or Baron's personal estate. Large domain of authority, prime hunting turf (e.g., the Rack) |

### p372-t22 | p372 | high | not_a_table | Ghoul (prose, not a table)

> Two-column prose layout: a "Ghoul" description beside an unrelated in-fiction
> quote. The detector saw aligned short lines. Discard.

### p411-t23 | p411 | verified | table | Feats of Strength

| Strength | Feats | Deadlift Weight (kg) |
|---|---|---|
| 1 | Crush a beer can | 20 (Christmas tree, stop sign) |
| 2 | Break a wooden chair | 45 (toilet) |
| 3 | Break down a wooden door | 115 (manhole cover, empty coffin, refrigerator) |
| 4 | Break a wooden plank; break down a standard interior door | 180 (full coffin, empty dumpster) |
| 5 | Break open a metal fire door; tear open a chain link fence or chained gate | 250 (motorcycle) |
| 6 | Throw a motorcycle; snap handcuffs | 360 (tall steel street lamp) |
| 7 | Flip over a small car; snap a padlock | 410 (horse) |
| 8 | Break a lead pipe; punch through a brick wall | 455 (telephone pole, grand piano) |
| 9 | Punch through concrete; break chains; rip open a car door | 545 (tree trunk, small plane) |
| 10 | Rip open a steel pipe; bend an I-beam | 680 (speedboat) |
| 11 | Overturn a car; punch through 2.5 cm thick sheet metal | 910 (Predator drone) |
| 12 | Break a metal lamp post; throw a wrecking ball | 1.3 metric tons (police helicopter, sports car) |
| 13 | Overturn an SUV; toss a sports car | 1.8 metric tons (police car) |
| 14 | Overturn a bus; rip open a vault door | 2.25 metric tons (empty shipping container; SUV, pickup truck) |
| 15 | Overturn a truck; toss an SUV | 2.75 metric tons (Humvee) |

### p413-t24 | p413 | verified | table | Standard Social Feat Modifiers

| Attitude | Difficulty Modifier |
|---|---|
| Loyal/Devoted | -1 |
| Friendly/Weak | +/- 0 |
| Indifferent | +1 |
| Suspicious | +2 |
| Aggressive/Unfriendly | +3 |
| Hostile/Violent | +5 |

### p414-t25 | p414 | verified | table | Social Feat Circumstance Modifiers

> note: The final row ran past the cropped region; completed from the full page
> text layer rather than the crop.

| Circumstance | Difficulty Modifier |
|---|---|
| Target is of higher rank or power | +1 or higher |
| Target is of lower rank or power | -1 or lower |
| Character offers valuable trade or favor payable in advance | -2 |
| Character offers boon | -1 per level of boon |
| Target's Conviction, or personal or political agenda, agrees with request | -1 or -2 |
| Request is easy, safe, or profitable | -1 |
| Request is complex or risky | +2 |
| Request is unknown, dangerous, or costly | +3 or more |
| Skill or specialty well chosen for the target (e.g. Subterfuge (Seduction) for someone on the make) | -1 or -2 |
| Skill or specialty poorly chosen for the target (e.g., Intimidation for a werewolf) | +1 or +2 |

### p426-t26 | p426 | high | not_a_table | Character sheet fields (not a table)

> Blank character-sheet form labels (Name, Concept, Predator, Chronicle,
> Ambition, Clan, Sire, Desire, Generation). No data. Discard.

### p426-t27 | p426 | high | not_a_table | Character sheet dot rows (not a table)

> Blank character-sheet Skills/Disciplines rows with empty dot glyphs. No data.
> Discard.

### p427-t28 | p427 | high | not_a_table | Character sheet dot rows (not a table)

> Blank character-sheet Blood Potency track and derived-stat labels. No data.
> Discard.
