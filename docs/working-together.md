# Learned mistakes, and who should do what

**Last updated 2026-08-01.** A retrospective, written to be useful rather than
diplomatic. Part 1 is what I got wrong and what it cost. Part 2 is what you
could have done that would have been trivial for you and expensive for me.
Part 3 is prompts that would have caught specific failures. Part 4 is the split
for the work ahead.

The pattern running through all of it is one thing: **I assert where I should
look.** The xref count, the question count, the page distance, the claim that
those pages were tables — in every case the evidence was already in front of me
and I wrote a plausible sentence instead of checking. When you catch me doing
that, say so; it has been right every time.

---

## Part 1 — what I got wrong

### 1.1 I verified what changed, not what was removed

This is the single biggest one, and it caused everything downstream.

I rewrote the stat block extractor, checked every name against the printed
pages, saw the block counts hold at 691, saw all four evaluation sets sit
exactly on baseline, and called it verified. Two of those three checks were
incapable of detecting the bug I had introduced:

- The **block counts** don't move when a field gets shorter.
- The **evaluation sets** contain no NPC lookup at all, so they cannot see stat
  block content. "The eval didn't move" was not reassurance; it was noise I
  read as signal.

The check that would have caught it does not exist in the repo's normal
workflow: *take every span the change removed and look for it somewhere else.*
When I finally wrote it, it found three real defects in about ninety seconds.

**The generalisable version:** when a change deletes text, the counts that
measure *presence* are structurally blind to it. Ask what a change removed, not
only what it changed.

It happened again on 2026-08-01 in a new shape. Parsing the 27 Skills reported
**0 problems** while two of them were broken — Medicine had no dot 1 and Occult
no dot 2 — because no check asserted that a Skill has five rated descriptions.
Adding that one line found both immediately. A parser that only reports what it
*managed* to read cannot tell you what it failed to.

And the same day, the corpus fingerprint caught a change that was invisible in
every count: adding the Skill names to `character_creation.json` grew one
indexed document while `load_docs` still returned 9,460, its value that day.
The count said nothing had changed. The hash said otherwise, and the hash was
right.

### 1.2 I asserted a cause instead of measuring one

The cross-reference count moved from 89 to 92. I wrote, in a commit message,
that the three extra references came from blocks that were now split and named
rather than merged.

That was a guess that sounded mechanical enough to pass. When I actually
measured it — by running the resolver over the current corpus with the
*pre-change* stat blocks — the truth was that my change had **removed two**
references, and the 89 was simply a stale report generated back when only five
books had been extracted. The evidence was sitting in the report's own coverage
table, which listed five books where the current one lists nineteen. I had read
that table and not looked at it.

**Cost:** I later had to build a whole comparison harness to establish
something that one `git log` on the report file would have hinted at
immediately.

### 1.3 I quoted numbers I hadn't counted

I said the evaluation sets contain 46 questions. They contain 68. I had never
counted them; I had absorbed a number from somewhere and repeated it. In a
project whose entire discipline is "measure against the source," that is exactly
the wrong reflex.

Same category: I said the WAUNEKA naming bug reached 130 pages. It reached six.
I had assumed the stale heading came from an NPC sheet on p.160 without checking
that a *loresheet* with the same title sits on p.287.

### 1.4 I fixed a bug by introducing another, twice

- Removing the 60-character continuation cap fixed a truncated Skills list and
  immediately put 190 characters of clan lore back into a `Clan:` field.
- Making continuation outrank namehood fixed an italicised book title being read
  as a block name and immediately swallowed every power name in Chicago by
  Night's Oblivion appendix.

Both were caught, but only because I re-ran the removal check after each edit.
Neither would have shown up in any number in the regression table.

### 1.5 I wrote checks whose guards suppressed their only true positive

Twice, in one session:

- A stranded-word-fragment detector returned a clean **0**. It looked like a
  good result. The guard was `skip suffixes that are also real words`, and
  `wordfreq` scores the bare string `ing` at 3.95 — so the single genuine case
  (`Lovebomb ing`) was the one thing it threw away.
- A name verifier reported one failure that turned out to be a heading printed
  across three lines *and* doubled for V5's knockout effect.

The repo already says *suspect the harness before the data*. I re-learned it
twice anyway. The tell in both cases was a suspiciously clean number.

### 1.6 I sent you looking for tables that do not exist

The roadmap asked you to transcribe "two tables" and told you the risk would be
*grouping*, because that is true of tables. Those pages are prose.

What makes this the same failure as the rest: the query I ran to produce those
page numbers returned `Predator Types … prose`. The `kind` field is the field
that says what a passage is. I read it, printed it, and then wrote the opposite.

Cost: an evening of yours spent on a task described wrongly. It came out well
only because you transcribed the content rather than trying to force it into
the shape I asked for.

### 1.7 I committed a file that was not mine to commit

`git add -A` swept up `phase-3-generators/coterie.md` — a sample you had
generated by redirecting `coterie.py` to a file — and it went into a commit
about something else entirely. Worse, it was cp1252 mojibake at the time, so
the repo gained a corrupted artifact under my name.

Staging everything is convenient and it is how scratch output becomes
permanent. When a commit is about specific files, stage those files. (The file
is now converted to UTF-8 with its content preserved rather than regenerated,
because the draw was yours.)

### 1.8 I read the file I was editing and not the files that read it

I changed `extract_statblocks.py` without reading `v5index.py`, `semantic.py`,
`evaluate.py` or `mcp_server.py`. Three couplings I only discovered afterwards:

- a stat block's entire searchable text **is** its joined fields, so cutting
  prose from a field directly shrinks what it can match;
- `evaluate.matches()` scores against `breadcrumb`, which I had cleared on 251
  blocks;
- `semantic.doc_text()` embeds name and breadcrumb, so the same change moved
  the vectors.

None of these caused a visible failure. All three meant my confidence was
unearned at the moment I expressed it.

### 1.9 I rebuilt the vectors three times when once would have done

Each rebuild is ~15 minutes of wall clock. I ran three because I made corpus
changes in three batches instead of finishing the extraction work and rebuilding
once. A fourth attempt died outright because a game was running and `torch`
could not get the ~1 GB of commit it needs to load.

**~30 minutes of avoidable machine time, plus the polling around it.**

### 1.10 I wrote the harness wrong, in the way this file already warns about

The Toolkit parser checks every extracted value against the raw PDF text layer,
which is a genuinely independent code path — no profiling, no roles, no column
sorting. On its first run it reported 16 values "not found in the text layer",
every one of which is printed exactly as parsed.

The cause is written down in `CLAUDE.md`, under *Suspect the harness before the
data*: **reading order is not raw page order.** A value that wraps across a
column break is contiguous in reading order and split in raw order, so the
joined string cannot appear in `get_text()` however the comparison is
normalised. The check now verifies each
*fragment* separately and says out loud what it therefore cannot verify — the
join — and names the check that can.

That section already lists three instances of the same mistake and the clan
verifier makes four; this is the next one. The tell was the same as always: the
failures were too coherent. Sixteen values, all of them long, all of them from
entries that visibly wrap.

---

## Part 2 — what you could do that is cheap for you and expensive for me

Ordered by how much difference it makes.

### 2.1 Write the held-out evaluation questions *(highest value by a distance)*

**The project has run out of clean measuring instruments.** There are four
question sets and all four have now been used to tune something. The repo's own
rule is "judge a retrieval change by the newest set, and when you spend it,
write another" — and there is nothing left to spend.

That matters because the next planned piece of work is the embedding-model
upgrade, which is ~2 hours of compute and currently **unfalsifiable**: there is
no untainted set to judge it on.

Why this is expensive for me: I'm explicitly forbidden from sourcing an answer
by looking at what the ranker returns, because that makes the test agree with
the tool by construction. So for each question I have to search the corpus text
for the defining passage, read it, and confirm it *defines* rather than
*mentions*. That is many tool calls and a lot of reading per question.

Why it's cheap for you: **you own the books and you know the material.** You can
flip to a page and know, in seconds, that p.226 is where Resonance is actually
explained.

What I need per question is exactly this:

```
question   : how long does a vampire stay in torpor
type       : paraphrase        (or: keyword / definition)
book       : Vampire The Masquerade 5th Edition
page(s)    : 223
why        : p.223 is the section that defines torpor duration by Humanity;
             p.241 has the table but not the rule
```

Ten of those, in a text file, is worth more to this project than anything else
on the list. Aim for mostly **paraphrase** questions — phrased the way a player
at your table would actually ask, using no V5 jargon — because that is the
measured weak spot (0% hit@1, 11% hit@3) and the one place a real improvement is
still available.

### 2.2 Tell me when a number depends on history I cannot see

I cannot tell from the filesystem whether a committed report was regenerated
after the corpus grew. You often can — you were there.

A single line like *"heads up, those reports may predate the setting books"*
would have saved the entire xref investigation. The general form: **if I quote a
number back at you and you know it's from an older state of the project, say
so immediately.** I will otherwise treat a committed file as current, because
that is what a committed file normally means.

### 2.3 Batch your requests so the corpus is rebuilt once

Any change to Phase 1 invalidates the vectors, and re-encoding is ~15 minutes
during which the tool does not work.

So instead of "fix the quarantined blocks" → *(rebuild)* → "also fix the
breadcrumbs" → *(rebuild)* → "also fix the slug" → *(rebuild)*, it is much
cheaper to say: **"here is everything I want changed in Phase 1; do it all, then
rebuild once."** If you think of something mid-way, it's worth asking whether it
can wait for the same batch.

### 2.4 Check the machine before a long build

`torch` needs roughly a gigabyte of commit just to load its DLLs. With CK3
running on 7.8 GB of RAM, free commit dropped to 536 MB and both `semantic.py`
and `ask.py` died before doing any work at all.

If a build is coming, close the game first. This is thirty seconds for you and
it removes a class of failure that looks, from my side, exactly like a code bug.

### 2.5 When retrieval is wrong, capture the exact query

Not "the Chicago lookups seem off" but:

```
query    : who is the prince of chicago
returned : Milwaukee's prince, from Let the Streets Run Red, at HIGH confidence
expected : Prince Jackson, Chicago by Night
```

That single report is what produced the `CORE_BOOK_BONUS` work and the
multi-word heading guard. Speculating about retrieval quality without a failing
query is one of the least efficient things I can do; a concrete failure is one
of the most efficient things you can hand me.

### 2.6 Run the cheap commands and paste the output

These are fast and need no judgement:

```bash
cd phase-1-extraction && python3 extract_statblocks.py     # ~90s
cd phase-2-queries && python3 evaluate.py --ablate         # ~60s
```

Marginal on its own, but it also means *you* see the regression table move,
which makes you a second pair of eyes on it rather than a recipient of my
summary.

### 2.7 Say the scope and the budget out loud

I default to expanding scope when I find something adjacent and broken. Today
that was the right call and you endorsed it — but it is a choice, and you're the
one paying for it.

Useful framings:

- *"Fix only the thing I named. List anything else you find, don't fix it."*
- *"Audit widely, I want the whole picture."*
- *"Timebox this — if it looks like more than an hour, stop and report."*

---

## Part 3 — prompts that would have caught my specific failures

These aren't generic advice; each one maps to a mistake above.

| Say this | Catches |
|---|---|
| **"Before you change that file, list what reads it."** | §1.6 — editing without knowing the consumers |
| **"What does this change *remove*? Show me the removals are recoverable."** | §1.1 — the blind spot that caused everything |
| **"Is that measured or inferred?"** | §1.2, §1.3 — asserted causes, quoted numbers |
| **"Don't tell me it's verified. Tell me what check could have failed and didn't."** | §1.1, §1.5 — checks incapable of returning a negative |
| **"That number moved. Attribute it before you explain it."** | §1.2 |
| **"You just changed the corpus. What else consumes it?"** | §1.6, §1.7 |
| **"Plan first, with a time estimate, before anything over ~10 minutes."** | §1.7 — three rebuilds instead of one |

One more, which is the general antidote to my worst habit: when I present a
clean result — a 100%, a zero, "no regressions" — **ask what would have had to
happen for that number to come out badly.** If I can't answer concretely, the
number is decorative. This project has been burned by that exact pattern at
least six times now, and three of them were mine, today.

---

## Part 4 — the split for the road ahead

Phase 3 (the generators) is the actual point of the project, and it *was*
blocked on **data, not code**. Your transcriptions unblocked it, and the first
three generators are in. The pattern held: data is the half you can do faster
than I can, and it is still where the remaining blockage is.

### Yours — source data, hand-verified

This is the highest-confidence material in the project precisely because a human
checked it against the printed page. You transcribe; a parser derives everything
downstream; nothing regenerates your file. Three files work this way now:
`tables_verified.md`, `predator_types.md` and `character_creation.md`.

**Done (2026-07-31):** predator types and character-creation limits. Both are
typed records and both unblocked Phase 3.

That task was also specified wrongly, and the correction is the useful part. It
asked for a *table* transcription "because the risk is grouping, not
characters." There are no tables on those pages — each predator type is a
paragraph and a bullet list. The evidence was already in hand: the retrieval
result that produced the page numbers came back with `kind = prose`, and it was
read past. **Ask me which kind a passage is before you go looking for a table.**

Still open, and worth doing when you want to:

- **More verified tables** — anything you consult mid-session and would rather
  trust than search. Format as in `tables_verified.md`. If a table's structure
  is unusual (a note shared across rows, paired two-column layouts), flag it —
  all four errors human review found were *grouping* errors, which the text
  layer physically cannot express.
- **Ten paraphrase questions**, phrased the way a player at your table would.
  This is now the only thing on the critical path I cannot do faster than you:
  all four evaluation sets have been spent tuning something, so no retrieval
  change can currently be judged honestly. Find the passage in the book and
  read it — do not source the answer from what the tool returns, or the set
  agrees with the tool by construction.
- **Whether districts should cap occupancy.** Placing mortals by a site's
  printed supporting cast did not fix the clumping (4.90 → 4.87). Capping would,
  by trading a printed link for an arbitrary one. That is a judgement about
  what the generator should value, so it is yours.

**Delivered 2026-08-01, and both landed exactly as this section hoped:**
thin-blood Merits and Flaws (core pp.182–184, Player's Guide p.134) and the 27
Skills (core p.159 onward). The Skills were the one blocking something
concrete — `coterie.py` generated Attributes, Disciplines, a predator type, a
Touchstone, an Ambition and a Conviction and then stopped, because
`character_creation.md` recorded the three dot *distributions* but not the
Skills they spread over. I would not invent the list; a character sheet with a
plausible wrong Skill on it is exactly the failure this project is built
against. Your transcription turned the coterie generator into a full sheet
generator, and the parser cross-checks both against the Player's Guide p.62
summary sheet.

### Yours — the map

**Done (2026-07-30, `29e376e`):** the seven non-core clans. All 16 are
extracted, 171/171 fragments traced. Worth keeping for the shape of the answer: they were *all* in
the Player's Guide, the Companion is an independent witness rather than a second
source, and every one of the three structural differences from the core book
bit.

The general form of this request stands: when I need to write a parser against
a chapter I have not read, what costs me a lot of searching costs you a glance —
which book, which chapter, whether the marker wording matches, and the printed
page it starts on.

### Yours — judgement

- Spot-checking generated NPCs for whether they *feel* like V5 characters. I can
  check mechanical legality; I cannot check whether something reads right at
  your table.
- Deciding what the generators should actually produce. You run the games.

### Mine — code and verification

- Parsers, retrieval, the validator, the MCP surface.
- Every claim about extraction accuracy, checked against the source rather than
  against my own output.
- The measurement discipline: keeping tuning and held-out sets apart, and
  reporting the number that can fail rather than the flattering one.

### A note on the validator, now that it exists

The 434 extracted NPC stat blocks were the natural test set, because **one that
flags published NPCs as illegal is wrong about the rules** — a check that can
fail rather than a rubber stamp. It now reports 0 errors over the 338 records
that carry anything checkable, and that number is only worth reading because
eleven deliberately illegal characters are run through the same code on every
report and each one is caught.

Being a real test set, it disagreed with me twice, and both times it was right:

- 'A thin-blood cannot have Blood Potency 1' was an error until three published
  characters turned out to print exactly that. Verified against the text layer
  of their own pages, so it is what the books say. Demoted to a note.
- The 2+1 starting-Discipline rule does not apply to thin-bloods at all. That
  surfaced as 61 errors in a 300-character generation run, and both the
  validator and the generator were wrong.

Two numbers you will see: **76%** of published Discipline mentions are in-clan
among vampires who have clan Disciplines, and **70%** if you also count Caitiff
and thin-bloods — who have none, so calling theirs 'out of clan' is a category
error. The 69% this project has quoted since the clan work is the second one.
Either way, out-of-clan Disciplines are legal and common, so the validator
**reports, never enforces**.

### Yours — judgement, and this is the one I actually need

Now that characters come out the other end: **do they read like V5 characters at
your table?** I can tell you a generated Nosferatu's Disciplines are legal. I
cannot tell you whether the crew feels like the projects, whether the borrowed
Ambitions land, or whether the connection web is the kind of trouble you want.
Run `coterie.py` a few times and tell me what is wrong with what comes out —
that is worth more than any measurement I can take of it.
