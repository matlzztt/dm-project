---
id: wip.daytime-networks
kind: working-file
opened: 2026-08-25
status: open
about: the day between sessions 1 and 2, seen from the two networks above the district
delete_when: the daytime work lands in the interlude and the entity files
---

# WIP — the daytime, from both networks

**This is a working file with an end.** It exists to carry one piece of unfinished
work across conversations. **Delete it when the work lands.** The repo deleted
`HANDOFF.md` on purpose, because a permanent "read me first" file goes stale and
gets believed. This one names its own end condition in the frontmatter, the same
way `docs/restructure.md` does.

**Read `chronicle/CLAUDE.md` first.** This file adds to it; it does not replace it.

---

## 1 · What to do next

**Matheus's brief, 2026-08-25:**

> *"I'm interested in developing a more granular perspective on the day-time, now
> including what the shark (and his network) and the person inside the camarilla
> who will notice the autopsy report and understand its implications (and his
> network) will do."*

So: build the same hour-by-hour view that
[`sessions/001-interlude-the-day-between.md`](sessions/001-interlude-the-day-between.md)
§4 gives for the nineteen people in the district, but for the two layers **above**
it. Three jobs.

### Job 1 — the shark's network, hour by hour

What already exists, and none of it has a timeline yet:

| Piece | State |
|---|---|
| **The shark** | Lasombra, Sabbat, government asset. Off the map, no face, no scene. Never been in the Kettle |
| **The ghoul who carries his voice** | Exists. **No name, no face, no gender.** Deliberately open — naming them decides how reachable the top is |
| **The pager** | `(773) 604-2318`. Page it, leave a callback number, then one status digit: `1` routine, `4` money, `7` a problem, `9` stop everything. Callback comes 40 minutes to 6 hours later, from a different number, from a mortal |
| **Paul Carson** | Rung 1. Phones up on the afternoon of the body. Has never met the shark |
| **Nikodem** | Distributor. Knows the product is vitae, knows where Cal is, holds the dry door key |
| **His employers** | A government agency that has recently learned vampires exist. **No face, no name, nothing decided** |

**The questions to answer:**

1. **What does Paul's call actually look like?** He pages a number. Who calls back,
   how long later, and what does Paul say to a stranger about a body he did not
   see?
2. **What does the ghoul do all day?** They are the only moving part the shark has
   in daylight. **Being awake in the day is the whole reason they exist.**
3. **Do his employers hear about the body?** If yes, he has to explain why a
   drained corpse turned up in a district he told them was quiet. If no, he is
   hiding something from the people who own him. **Both are bad and they are bad in
   different ways.**
4. **Does he do anything at all?** Current answer is no — he braces to arrange the
   burial, finds it already done, and holds still. **Confirm or change that.**

### Job 2 — the Camarilla side, and this is the new one

**Nothing here exists yet. It is all to be built.**

**The document is an autopsy report, not a police file.** Matheus was specific and
it is the sharper choice: a medical examiner's finding of exsanguination with
puncture wounds is a stronger signal than a detective's narrative, and it moves
through a different office.

**Who reads it?** Not the Prince. Somebody whose job is the police department, or
somebody's ghoul inside the coroner's office. **This person is the new character
and they need designing.**

**The questions to answer:**

1. **Who are they?** Clan, position, and how far from the Prince. A Nosferatu with
   the coroner's office is one answer; a Ventrue with the department is another.
2. **How does the report reach them?** A standing arrangement, a flagged keyword, a
   mortal who knows to call? **The mechanism decides how fast it moves.**
3. **What do they do first?** Bury it, or read it and then bury it? *The order
   matters — burying first and asking later is a different person from asking
   first.*
4. **Who do they tell, and when?** Telling the Prince makes it the Prince's
   problem, which is dangerous for them *(Camarilla p.100)*. Not telling him is
   worse if it comes out later.
5. **What is their network?** Mortals in the department, Kindred above and below.
   **Same treatment as the district's fifteen links: who answers to whom.**
6. **Do they connect it to the free zone straight away?** The Kettle is a known
   address. It may take them one step or several.

**Design constraints:**

- **Check the 2004 Chicago Camarilla structure before naming anybody.** Chicago by
  Night is set around 2018, with Prince Kevin Jackson. **Do not assume he is Prince
  in 2004.** Run `search_rules` on Chicago's Camarilla history first, and if the
  corpus does not settle it, say so and ask.
- **Keep the printed/invented line clean**, per `chronicle/CLAUDE.md` rule 2.
- **Do not put this person in the Kettle yet.** They read a report. Whoever
  eventually comes is a separate decision — see §3.

### Job 3 — merge it into the interlude

The interlude's §4 is the district. The new material is two more layers. **Decide
whether they go in as §4b and §4c, or as their own file.** *My instinct is one
file, because the value is seeing the same hours from three heights at once, but
the interlude is already long.*

---

## 2 · What was decided on 2026-08-25, and applied

**All of this is done and in the files. Do not re-litigate it.**

| Decision | Where it lives now |
|---|---|
| **The shark is Lasombra**, reversing the Ventrue decision of 2026-08-24 | `people/person.the-shark.md`, applied across nine files |
| **He is Sabbat**, because in 2004 the Camarilla accession has not happened | same file §2 |
| **Nobody in the chronicle knows what a Sabbat is except him.** Biography, never a faction | `chronicle/CLAUDE.md` §6 |
| **He cannot use a phone reliably.** Technology test at Difficulty 2 + Bane Severity *(Player's Guide p.29)* | `person.the-shark.md` §1 |
| **The upward channel is a ghoul, a pager and a call box**, not Dominate — Dominate cannot carry a conditional standing order *(core p.256)* | `person.the-shark.md` §4 |
| **The pager number is `(773) 604-2318`** with its three-step protocol | same |
| **He cannot see a police file.** Federal asset, city department, wrong network | `person.the-shark.md` §5 |
| **The Camarilla catches the file**, because Chicago's police are rigged by them *(core pp.49-51)* | `districts/district.the-kettle.md` |
| **Burying the file is what starts the problem, not what ends it** | same |
| **The no-sect-contact premise is over, deliberately.** World consistency beats an opening rule | `chronicle/CLAUDE.md` §6 |
| **The Camarilla will send someone.** Who and when is open | `dossier.md` §3, new clock |
| **There is no control sheet and there will not be one** | `chronicle/CLAUDE.md` §4 |
| **The day is a Tuesday.** Crew digs, church meal, Lee Pan present, Nikodem dealing | interlude §2 |
| **Police stay three nights.** That is where the district stops paying its debts | interlude §6.3 |
| **The case is taken, not closed** | interlude §6.6 |
| **Write in plain English.** Short sentences, common words | root `CLAUDE.md` §Style |

---

## 3 · Still open, and they are Matheus's

**Do not decide these.**

| Question | What it blocks |
|---|---|
| **Who does the Camarilla send, and when?** Three options in interlude §6.5. I recommend a watcher rather than an enforcer, and two weeks to two months | the shape of the next arc |
| **Who is the ghoul who carries the shark's voice?** | how reachable the top is |
| **The shark's Blood Potency.** It sets Bane Severity, which sets how cut off he is | how hard anything is for him to arrange |
| **The second mugger's name**, and whether anyone is looking for him | how fast Jie Lin works it out |
| **Did Vic Evans see the coterie cross the district?** | whether they are already in the district's gossip |
| **Does Justin mention the third floor to a detective?** I recommend holding it | the coterie's address |
| **Does Frank walk through the Squat as a landlord?** | a daylight visit past a staircase that goes down |
| **Is the Oblivion overlap a thread?** Anton has Oblivion 1, Renee 3, both Caitiff, Anton's sire unknown — and Oblivion is in-clan for Lasombra | Anton's sire |
| **Leonor Sinclair's predator type** | session 2 feeding maths |
| **What lies south of the Foundry** | the map |

---

## 4 · State of the files

**The interlude is `status: proposed`.** Nothing in it has been written into any
entity file, and its §9 lists what adopting it would change. **Everything about the
shark and the Camarilla is adopted and live.** That split matters: the day's events
are a proposal, the world facts behind them are not.

**Fifteen files changed on 2026-08-25 and are uncommitted.** `git status` shows
them. Nothing has been committed this session.

**Two things I got wrong today and corrected, both recorded in `provenance.md`:**

1. **I claimed a `grep` came back clean before running it.** Three files still had
   the shark as Ventrue, two of them in `relations/`, which is the source folder.
2. **I argued to protect the no-sect-contact premise** instead of asking what the
   world would do. Matheus rejected it. **The lesson is in `chronicle/CLAUDE.md` §6
   as a standing rule** so it does not get rebuilt.

---

## 5 · Where to start next session

1. Read `chronicle/CLAUDE.md`, then this file's §1.
2. Read the interlude §4 to see the shape the new material has to match.
3. **Run `search_rules` on 2004 Chicago Camarilla structure before naming anybody.**
4. Start with Job 2, the Camarilla reader. **It is the only one of the three that
   invents a person**, so it needs Matheus's eyes soonest.
