# Roadmap and current state

**Last updated 2026-07-31.** This is the "where are we and what is next"
document. `CLAUDE.md` is the standing guide to working on the repo; this file
is the part that changes. A fresh instance should read `CLAUDE.md` first, then
this.

Four parts: the state right now, what the tool can and cannot do, the setting
dossier for the chronicle being run, and the sequenced plan with the work split
between us.

---

## 0. State right now

**Nothing is running and nothing is half-written.** Corpus, index and vectors
are consistent — the fingerprint stored in the vector file matches the one the
index computes, which is the check that catches a stale build.

| | |
|---|---|
| Indexed documents | 9,460 |
| Vectors | 12,031 (`vectors.baai-bge-small-en-v1-5.npz`) |
| Fingerprint | `259d879707ce4063`, matching |
| Working tree | clean |

`vectors.npz` sits beside the live file and is **dead** — it predates the
model-name-in-filename change and was built from an old corpus. `semantic.py`
tries the model-named file first and only falls back to the legacy name, so
nothing loads it. Safe to delete; kept because deleting someone's 17 MB build
is their call.

### The parked experiment

An embedding upgrade (bge-small → **bge-base**) was attempted twice and produced
**no result** — it reached 16% and was killed. Nothing was learned, and no
conclusion about bge-base should be drawn from that attempt.

The bet: paraphrase is the one real weakness, and a larger encoder is the
standard fix. It is unproven and may buy nothing. The cost is ~2h15m of wall
clock — roughly 9× bge-small, more than the 3× parameter ratio suggests, and
that is genuine CPU cost rather than contention.

```bash
cd phase-2-queries
V5_EMBED_MODEL=BAAI/bge-base-en-v1.5 PYTHONUNBUFFERED=1 python3 semantic.py > embed_base.log 2>&1
python3 compare_models.py     # once vectors.baai-bge-base-en-v1-5.npz exists
```

**Judge it on `recall@20`, not `hit@3`.** The reason a bigger encoder was chosen
over a cross-encoder rerank is a specific measurement: held-out paraphrase
recall is 56% at *both* @20 and @50. Four of nine answers are never retrieved at
all, though all four are in the corpus, so reranking the top 20 cannot reach
them. **A model that lifts hit@3 while leaving recall@20 at 56% has reordered
rather than retrieved.** Say that plainly rather than quoting the flattering
number.

Keep it only if recall@20 improves. If it does, set `MODEL_NAME` in
`semantic.py`, re-run `evaluate.py --ablate`, confirm nothing regressed. If it
does not, delete the vector file and record the negative in
`phase-2-queries/README.md`. This repo keeps measured negatives.

**It is also blocked on step 3 below**, because there is no untainted question
set left to judge it against.

---

## 0.1 The chronicle this is aimed at

Street level, industrial projects, characters who are confused and possibly
unsired, thin-bloods and neonates with no known connection to Camarilla or
Anarchs — ideally not knowing either exists. *The Wire*: the system is an
impersonal meat-grinder, everyone is replaceable, every piece is connected, and
you are the pawn.

That brief is genuinely useful for planning, because it says what we **don't**
need. No elders, no sect politics, no high-Blood-Potency antagonists, no
Discipline levels above 3. It moves the whole Phase 3 priority order.

---

## 1. What the tool can and cannot do, honestly

### It can

| Task | Measured |
|---|---|
| Look up a V5 term **by name** | 100% hit@1, 100% hit@3 |
| Define a term from a supplement (Lasombra, the Beckoning, the Rack) | 100% hit@1 |
| Define a core-rulebook term | 70% hit@1, 100% hit@3 |
| Give an exact citation — book and printed page | verified against the pages |
| `get_clan` for all 16 clans — in-clan Disciplines and Bane | exact lookup, no ranking |
| Look up any of the 16 predator types | typed records, `kind="predator_type"` |
| Filter by content kind (`npc`, `power`, `table`, `prose`, `sidebar`) or book | — |
| State what it does **not** cover | `coverage()` |

The citations are the point. Extraction is verified against the printed pages —
685 stat block names checked, 171/171 clan fragments traced, 92/92
cross-references resolved. When it says *Chicago by Night, p.347*, that is
where the thing is.

### It cannot

**Answer a question phrased in your own words.** This is the one real weakness
and it is severe: **0% hit@1, 11% hit@3** on paraphrase. "How do I stop someone
remembering me" will usually fail; `Cloud Memory` will not. The diagnosis is
specific — held-out paraphrase *recall* is 56% at both @20 and @50, so four of
nine answers are never retrieved at all, and no amount of reordering reaches
them.

**Generate anything.** Phase 3 has not started. No NPC generator, no validator,
no coterie builder.

**Cover three books.** Boston by Night, The Fall of London and In Memoriam have
damaged source PDFs that open to zero pages.

**Tell "mentions" from "defines" perfectly.** A page that uses a term genuinely
resembles a question about it. That is what the definitions pass is for, and it
gets core terms right 70% of the time at rank 1.

**Know your chronicle.** It has no memory of your setting, your table, or last
week.

### How to phrase a query so it works

- **Use V5 nouns.** `predator type`, `Blood Potency`, `Thin-Blood Alchemy`,
  `Rouse Check`. Two-word V5 terms are indexed as pairs and are precise.
- **Check the `book` on every result.** A term with equally-titled sections in
  several books can return the wrong book's. This is a known failure: "who is
  the prince of chicago" returns Milwaukee's prince from *Let the Streets Run
  Red* at **high** confidence.
- **`found_by: ["keyword"]` alone is a warning.** It means only the lexical
  pass found it, which is often vocabulary coincidence.
- **Treat `confidence` as weak.** Measured, the bands overlap: absent questions
  reached 0.704 and answerable ones dropped to 0.620. It separates
  clearly-missing from clearly-present and is close to useless in between.

---

## 2. Session 0 — what is already in the corpus for this setting

All of this is extracted, indexed and page-verified. Check the page in the book
before you use it; the citation is exact, the relevance is your call.

### The single best resource: the Storyteller's Toolkit

**226 indexed entries, printed pp.3–40.** It is a random-mortal generator in
book form. Each entry is:

```
names        : Damian del Arroz, Rhonda Wallace
who they are : Some people call stripping sex work, but it's just show biz
               except better paid in general
what they want: Something long-term, maybe romantic but maybe professional
resonance    : Sanguine (still got their looks and get good tips from regulars)
```

That is a feeding scene with a mechanical hook attached, ready to use. It also
carries locations — `35 Drug Lab` (p.27), `46 Homeless Shelter` (p.28),
`33 Escort` (p.13), `69 Sanitation Worker` (pp.17–18), `22 Construction Worker`
(p.11). For a chronicle about who you eat and where, this is the spine.

Query it with `search_rules(..., book="Toolkit")`.

### A street crew, already statted

**"Son's Coterie", Chicago by Night pp.347–348.** Four low-Blood-Potency
Kindred with street names: `ZION "SNOWMAN" MIDDLETON` (Gangrel),
`SYDNEY "ONE-ROUND" MIDDLETON` (Brujah), `ELIJAH "BAGGIE" FRANKLIN` (Gangrel),
`MAKAYLA "MALORT" ELLERY` (Nosferatu). Blood Potency 1 across the board. Rename
them and they are your rival crew.

### A whole black-market economy

**Blood Sigils pp.18–30** is the closest thing V5 has to a *Wire* supply chain,
and it is all reusable templates rather than named characters:

| Template | Page |
|---|---|
| Jobber, Patsy | p.18 |
| Fritae, Crafty Blood Forger | p.22 |
| Cellar Rat | p.25 |
| Tout, Thin-Blood Alchemist Tattooist | p.29 |
| Vitae-Dealing Ghoul, Vitae-Dealing Vampire | p.30 |

Vitae as a product, with dealers, forgers, runners and addicts. Drop it into the
projects and the meat-grinder builds itself.

### Mortal antagonists

**Chicago by Night pp.344–348, "Antagonist Stats"**: `MOHAWK PUNKS`,
`SECURITY GUARDS`, `JOE Q. AVERAGE`, `CROOK'S MEAL`, `FELICITY MILLER`. Generic,
low-power, exactly what a street chronicle needs.

Also `Blood Addict` (Gehenna War p.124) and `Blood Chemist` (Player's Guide
p.133).

### 99 street-level Kindred

Of the 434 clean NPC records, **99 are plausibly street-level** — thin-bloods,
Caitiff, or Blood Potency ≤1 / 12th generation and higher. The thin-bloods
specifically:

`BEN GALURA` (Chicago by Night p.177, 14th gen), `"FLYBOY" NOAH GREWAL` (p.180,
16th), `JESSICA FLORES` (Let the Streets Run Red p.200, 14th), `VITAS VARNAS`
(Chicago Folios p.24), `THE MEYERS` (p.33), `BABS` (p.51), `CLAUDI AYMERICH`
(p.63), `MARLENE DRAKE` (Cults p.266).

Caitiff: `"MALDAVIS" CAROL DAVIS` (Chicago by Night p.102), `BENNETT STEADMAN`
(p.105), `NICKOLAS "SWEETIE PEPPER" WHITE` (p.110), `DEVIN BOYCE` (Chicago
Folios p.104), `ZAL` (p.109), `TIM ROCHE` (p.48), `LEAH` (Cults p.165).

### Rules you will actually reach for

| Thing | Where |
|---|---|
| Thin-Blood characteristics | core p.111 |
| Thin-Blood Alchemy | core pp.282–283; Blood Sigils p.95 |
| Caitiff | core p.107; Player's Guide p.125 |
| Predator Types | core p.175; Player's Guide pp.106–107; Cults p.150 |
| Coterie types | core p.197; Chicago by Night p.259; Blood Sigils p.160 |
| Feeding, Herd | Let the Streets Run Red pp.57–58, 75–76 |
| Second Inquisition | Camarilla p.74; core p.360 |

### What is *not* there

No projects-specific setting material. V5's street level is Chicago and
Milwaukee, and the corpus has no housing-project sourcebook because none exists.
You are building that yourself — the corpus gives you mechanics, mortals and
templates, not your neighbourhood.

---

## 3. The road ahead

### Principle

The brief changes the order. A generic NPC generator was the planned first
target; it is now the wrong one. What this chronicle needs, in order, is
**mortals to feed on**, **a legal way to build thin-bloods and neonates**, and
**a web of connections between small people**. Elders and sect politics can wait
indefinitely.

### Step 1 — mine, and it needs nothing from you

**A feeding-scene generator over the Storyteller's Toolkit.** The data is
already extracted: 226 entries with names, description, motive and Resonance. A
small parser turns those into typed records and a generator draws one, filtered
by Resonance if you want a specific Discipline bonus.

This is the cheapest genuinely useful thing left, it needs no new source data,
and it serves your setting directly. **I would do this first.**

### Step 2 — DONE (2026-07-31)

**Both are in.** All 16 predator types and the full character-creation limits
are typed records, indexed and searchable.

This step was specified wrongly and is worth correcting in place. It asked for
a *table* transcription, on the reasoning that "the risk is grouping, not
characters." There are no tables on those pages — every predator type is a
paragraph followed by a bullet list, and the summary sheet is dense prose. The
evidence was already in hand: the retrieval result for `predator type` came
back with `kind = prose`, and that was read past.

Matheus transcribed the pages instead, which turned out to be better than what
was asked for. The result lives in `out/predator_types.md` and
`out/character_creation.md` as **source** — nothing regenerates them —
with `parse_chargen.py` deriving the JSON.

Verification: all 16 names cross-check against the extracted text layer of the
same pages, and every one of the 16 Discipline pairs agrees with the Player's
Guide summary sheet (p.62), which is an independent printing. That agreement is
enforced by the parser and was shown to fire on four deliberate mutations.

### Step 3 — yours: ten paraphrase questions

Still the blocker for measuring any retrieval improvement. All four evaluation
sets have now been used to tune something, so the next experiment — the larger
embedding model, ~2 hours of compute — is currently **unfalsifiable**.

Format, one per question:

```
question   : how long does a vampire stay in torpor
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 223
why        : p.223 defines torpor duration by Humanity; p.241 has the table
             but not the rule
```

Phrase them the way a player at your table would — no V5 jargon. That is the
measured weak spot and the only place a real improvement is still available.

**Do not source the answer from what the tool returns.** Find the passage in the
book and read it. Otherwise the test agrees with the tool by construction and
measures nothing.

### Step 4 — mine: the legality validator

Once step 2 lands, a validator over the 434 extracted NPC records. It **reports,
never enforces**: only ~69% of published NPCs' Discipline mentions are in-clan,
because out-of-clan Disciplines are legal and common. A validator that flags a
published Chicago by Night character as illegal is wrong about the rules, which
is what makes those 434 records a test that can fail rather than a rubber stamp.

### Step 5 — mine: the street coterie generator

Draws a crew of thin-bloods, Caitiff and low-generation neonates with legal
Disciplines, a predator type each, and — the part that serves the brief — a
**connection web**: who owes whom, who feeds where, whose Touchstone is whose
mark. The 434 NPC records already carry Touchstones, Ambitions and Convictions,
which are relationship hooks in a usable shape.

### Step 6 — mine, blocked on step 3: paraphrase retrieval

Recall is the constraint, not ranking. The measured plan is a larger embedding
model (`bge-base`), ~2h15m of encode. It is unproven and may buy nothing — and
without step 3 there is no honest way to tell.

### Ongoing — yours: capture failures

When the tool gets something wrong at the table, capture it exactly:

```
query    : who is the prince of chicago
returned : Milwaukee's prince, Let the Streets Run Red, HIGH confidence
expected : Prince Jackson, Chicago by Night
```

One concrete failure is worth more than any amount of my speculation. That exact
report is what produced `CORE_BOOK_BONUS` and the multi-word heading guard.

---

## 4. Sequencing at a glance

```
done        you  step 2, predator types + creation limits  <- 2026-07-31
next        me   step 1, feeding-scene generator (no dependencies)
            me   step 4, validator (unblocked by step 2)
            me   step 5, street coterie generator (unblocked by step 2)
            you  step 3, ten paraphrase questions (one evening)
later       me   step 6, embedding upgrade (needs step 3 to be judgeable)
```

Step 3 is now the **only** thing left on the critical path that I cannot do
faster than you. Everything else is mine, and steps 4 and 5 — the validator and
the street coterie generator — are unblocked as of today.

## 5. Operational reminders

- **Restart the MCP server after any Phase 1 change.** It caches the index at
  startup and never reloads; a running server keeps answering from the old one.
- **A corpus change invalidates the vectors**, and `v5index.load()` then
  *raises*, so the server does not start and vanishes from the client's tool
  list. Re-run `semantic.py` (~15 min) before restarting.
- **Close the game before a build.** `torch` needs ~1 GB of commit to load; on
  7.8 GB with CK3 running it does not get it, and both `semantic.py` and
  `ask.py` die before doing any work.
- **Batch Phase 1 changes** so the corpus is rebuilt once rather than three
  times.
