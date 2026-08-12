# Brief: write ten held-out questions

**This document is the task.** Hand it to a fresh instance with no other
context and it should be able to produce a usable evaluation set. Read
[`evaluation-sets.md`](evaluation-sets.md) first — it explains why each rule
below exists and what it cost to learn.

---

## The job

Write **ten new evaluation questions** with verified answers, add them to
`phase-2-queries/evaluate.py` as a new `HELDOUT<n>` list, and record their
provenance in a markdown file beside `heldout4_paraphrase.md`.

The point is not more questions. It is an **unspent measuring instrument**: a
set that no parameter has been chosen against, so it can still answer "does this
change generalise". Every existing set except HELD OUT 3, HELD OUT 4 and
HELD OUT 5 has been spent, and all three of those have known limits.

### Which gap to fill

Pick one and say which you picked. In current priority order:

1. ~~**Supplement paraphrase.**~~ **Filled 2026-08-12 by HELD OUT 5** — twelve
   questions across eight supplements, `heldout5_supplement_paraphrase.md`. It
   reads 0% hit@1 and 25% recall@20, so the gap is *measured* rather than
   closed: the set exists, and what it measures is that nine of twelve
   supplement answers are never retrieved. A second, larger supplement set is
   worth writing eventually, but it is no longer the biggest gap.
2. **Keyword questions that can fail (now the biggest gap).** The nine held-out
   keyword questions are
   near-exact heading matches and score 100% by construction. Replacements must
   be answerable by lexical search in principle but not be the heading itself.
3. **More core paraphrase**, extending HELD OUT 4 — useful, but the least new
   information per question.

**A warning HELD OUT 5 earned.** Both paraphrase sets now sit near zero, so a
new paraphrase set will probably land there too, and a set on the floor cannot
show harm. If you write one, deliberately include two or three questions the
tool can already answer — otherwise the instrument only points one way.

**Boston by Night is not in the corpus.** Its extraction recovers 60% of the
text layer. Never source an answer from it.

---

## Non-negotiable rules

**1. Never source an answer from the tool.** Do not run `ask.py`, `evaluate.py`,
`mcp_server.py`, `v5index`, `semantic`, or the `v5-rules` MCP tools while
writing questions. Find the answer by deciding what the rule is, going to the
book, and reading the page. A set built from what the ranker returned agrees
with the tool by construction and measures nothing. State in the provenance file
that you did not consult it.

Reading the PDF text layer directly is fine and is how you should work:

```python
import fitz
doc = fitz.open(PDF)
print(doc[idx].get_text())      # printed page = idx - 1 in the core rulebook
```

Verify the offset per book; it is not always 1.

**2. Decide the target passage before you search for it.** You may use the
index, the table of contents, or Ctrl-F to *locate* a passage you have already
decided is the answer. You may not let a search *choose* which passage counts.

**3. The passage must define, not mention.** p.241 has the torpor table; p.223
has the rule. Read enough to be sure which you have.

**4. Freeze before you measure.** Write the questions, commit them, *then* run
`evaluate.py`. If the results disappoint, write another set — do not edit this
one. An edited set is a tuned set.

**5. Score paraphrase and definition questions on book + page, no name
fallback.** Name-substring matching is what made the definition group read 83%
when the true figure was 33%.

---

## Procedure

### Step 1 — draft the questions away from the books

For paraphrase: write the question a player would actually ask, in their words,
*before* opening the PDF. Working with the book open pulls its vocabulary into
the question and quietly turns a paraphrase into a keyword question.

If you are a model rather than the Storyteller, be aware that your idea of "how
a player phrases it" comes from the same distribution the embedding model was
trained on, so your paraphrases are probably easier than a real table's. Say so
in the provenance file. It does not invalidate the set; it bounds what the set
proves.

### Step 2 — find and read the passage

Locate the page, read it, and confirm it carries the rule. Copy a short verbatim
phrase — under a dozen words — into the record. That quote is what lets a later
reader confirm the attribution without redoing the search.

**Watch the reading-order trap.** A page's text layer can begin mid-sentence: the
rule may open on the previous page. HELD OUT 4 question 12 was mis-attributed
exactly this way and it was worth 8 points of that set. Before settling on a
page, check whether the sentence starts there.

**Watch hyphenation.** A quote spanning a line break (`well-\nintegrated`) will
not be found as a contiguous string. Choose a quote that does not straddle one.

### Step 3 — verify mechanically

```bash
cd phase-2-queries
python3 check_question_set.py HELDOUT<n>
```

It reports, per question:

| Column | Means | Fix if it fires |
|---|---|---|
| `reach` | how many indexed documents satisfy the expectation | `UNREACHABLE` means the page or book is wrong, or the answer is not in the corpus |
| `in-head` | question words appearing in the answer's own heading | `SHARES-HEADING` on a paraphrase question — rewrite it further from the text |
| `rare` | shared words rare in the corpus (df ≤ 2%) | two or more is `SHARES-RARE-TERMS`; the question is leaking vocabulary |
| `collide` | pages another set already expects | rewrite against a different passage; an overlapping set is partly spent |

Overlap flags apply to `paraphrase` questions only — a definition question has
to name its term, and a keyword question is defined by sharing vocabulary.

`reach` counts documents, and **more is not better**: it counts how many chunks
would satisfy you, so a large number may mean the expectation spans too much.

### Step 4 — write the provenance file

`phase-2-queries/heldout<n>_<kind>.md`, following `heldout4_paraphrase.md`.
One record per question:

```
question   : is it easier to catch someone alone in a bad part of town than in a rich one
type       : paraphrase
book       : Vampire The Masquerade 5th Edition
page(s)    : 308
quote      : "depends on the number of pos"        [ ...sible victims in the area ]
why        : p.308 sets hunting Difficulty by neighbourhood, 2 for a slum or the
             Rack up to 6 for a wealthy one, plus police and crowd modifiers
overlap    : 8 content words, 2 on the page ("alone", "bad"); neither "hunt" nor
             "feed" appears in the question
```

Plus a header stating: what you did and did not consult, which gap the set
fills, how you chose the pages, the scoring regime, and the set's known limits.
**Record the weaknesses you cannot fix rather than omitting them.**

### Step 5 — wire it in

Add the list to `evaluate.py` with a comment block explaining provenance, then
add it to the `sets` list in both `ablate()` and `main()`, and to the tuple in
`compare_models.measure()` so model comparisons cover it.

### Step 6 — commit, then measure

```bash
git add -A && git commit          # the freeze
python3 evaluate.py --ablate
```

Report the numbers, including bad ones. If the set lands near 0% or near 100%,
say that it can only detect movement in one direction and why.

---

## Composition targets

- **Difficulty spread by construction, not by measurement.** Two or three whose
  answer page carries rare, distinctive vocabulary — those should be reachable
  today and give the set room to show *harm*. The rest in the corpus's most
  crowded vocabulary (blood, hunger, damage, willpower), which is where the real
  weakness is.
- **A falsifier property if the set supports a rule.** HELD OUT 3 works because
  its answers are only in supplements, so a core-book preference breaks it
  visibly. Ask what your set would look like if the thing it is meant to test
  were badly wrong — if the answer is "the same", it is not a test.
- **n=10 means one question is ten points.** Enough for a change that retrieves
  several new answers; not enough for anything small. Fifteen is better if the
  writing is cheap; keep five sealed for the change after next.

---

## What "done" looks like

- Ten questions, each with book, page(s), a verified quote, and a reason.
- `check_question_set.py` reporting zero `UNREACHABLE` and zero `COLLIDES`, with
  any remaining overlap flags explained rather than ignored.
- A provenance markdown file that a stranger could audit without redoing the work.
- The set wired into `evaluate.py`, `ablate()`, `main()` and `compare_models.py`.
- A commit made *before* the first measurement.
- Numbers reported honestly, with a sentence on what the set cannot detect.

---

## What this brief cannot give you

A set written by a model and tuned by the same model is weaker than one written
by the Storyteller who uses the tool, even when every rule above is followed.
The circularity that gets closed is "the answers came from the ranker". The one
that does not is "the author is also the tuner".

Ten questions from Matheus, in his own words, from moments at his own table,
remain the most valuable version of this task. This brief is how to produce a
usable substitute, not an equal.
