---
kind: index
---

# The tool, documented

**The pipeline is frozen.** Phases 1–3 are built and verified, Phase 4 was
cancelled on 2026-08-13, and the chronicle is the product. These four files are
kept because the reasoning in them is reusable and because the numbers in
`CLAUDE.md`'s regression table mean nothing without them — not because work is
planned here.

| File | Owns |
|---|---|
| [`architecture.md`](architecture.md) | how the machinery works: the record schemas, BM25, embeddings, rank fusion |
| [`evaluation-sets.md`](evaluation-sets.md) | the five question sets, and how inclusion and exclusion decided every number |
| [`writing-a-question-set.md`](writing-a-question-set.md) | the brief for writing a new held-out set — hand it to a fresh instance |
| [`phase-1-pdf-structure-analysis.md`](phase-1-pdf-structure-analysis.md) | the PDF forensics Phase 1 is shaped around |

Moved here from `docs/` on 2026-08-18, so that the two documents about the thing
being played — [`../chronicle-model.md`](../chronicle-model.md) and
[`../roadmap.md`](../roadmap.md) — are not read past on the way to a frozen
pipeline. How to *run* the pipeline stays in the root [`../../CLAUDE.md`](../../CLAUDE.md).
