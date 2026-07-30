# VTM V5 DM Toolkit

## Mission

Build a VTM V5 knowledge system that enables rapid, mechanically-sound content generation for session prep and play—NPCs, encounters, lore, relationships, maps—all grounded in the books and queryable in natural language.

## Problem Statement

Running Vampire: The Masquerade V5 sessions requires juggling interconnected mechanics (Disciplines, Hunger, skills, social challenges, etc.) while maintaining lore consistency and generating thematic content. As a DM with deep lore knowledge but limited mechanical familiarity and limited time to digest all digital books, the cognitive load during prep and at the table is high.

This toolkit solves for:
- **Session prep bottleneck:** Rapid, informed content generation (NPCs, encounters, plots)
- **Mechanical consistency:** Generated content respects V5 rules and balance
- **Lore grounding:** Generated content feels authentic to the setting
- **Real-time lookup:** Quick access to rules/mechanics during play

## Architecture

### Phase 1: Knowledge Extraction & Indexing (Current)
Extract VTM V5 PDF books into queryable semantic chunks.

**Input:** VTM V5 digital books (PDFs)  
**Output:** Indexed, embeddable mechanics + lore database  
**Approach:**
1. Semi-automated PDF → markdown extraction (algorithms + manual curation)
2. Topic-based chunking (Disciplines, skills, clans, mechanics, lore)
3. Semantic embedding and indexing
4. Query validation and error-checking

**Note:** PDFs have modern, complex layouts. Manual curation validates extraction accuracy and ensures chunks are semantically coherent.

### Phase 2: Query Interface
Natural language retrieval + generator hooks.

**Input:** User questions ("What are Tremere clan mechanics?" / "How does blood sorcery work?")  
**Output:** Relevant mechanics + lore snippets, formatted for downstream use  
**Enables:** Generators to ask structured questions and receive grounded answers

### Phase 3: Content Generators
Leverage Phase 2 to generate valid content.

Examples:
- **NPC Generator:** Create stat'd-out NPCs with discipline costs, clan weaknesses, etc.
- **Encounter Builder:** Generate mechanically coherent scenes
- **Lore/Relationship Generator:** Generate factions, relationships, plot hooks
- **Map/Location Generator:** Generate setting-appropriate locations with lore ties

### Phase 4: Real-Time Dashboard
Session play support.

- Stat tracking (player characters, key NPCs)
- Critical info dashboard (clans, mechanics reference, active plots)
- Player front-end (real-time sync of relevant info)

## Phasing & Priorities

**Phase 1 is the critical path.** Phases 2–4 depend on high-quality extraction and indexing. Validate Phase 1 thoroughly before moving forward.

| Phase | Goal | Effort | Blocking Factor |
|-------|------|--------|-----------------|
| 1 | Indexable, queryable knowledge base | High | PDF extraction quality, chunking strategy |
| 2 | Natural language query interface | Medium | Phase 1 completion |
| 3 | Content generators | High | Phase 2 validation, generator logic design |
| 4 | Real-time dashboard | Medium | Phase 3 tools ready |

## Technical Considerations

- **Token efficiency:** Goal is minimal tokens per query; selective extraction (mechanics > narrative lore) reduces overhead
- **Hallucination mitigation:** Constrain generators to use retrieved mechanics; validate generated content against rules
- **Manual curation:** PDFs are complex; expect 20-30% of extraction to require human validation/reformatting
- **Chunking strategy:** TBD based on PDF structure analysis; likely mix of topic-based and rule-based splits

## Next Steps

1. Analyze VTM V5 PDF structure (formatting, sections, complexity)
2. Design extraction pipeline (what to automate, what to curate)
3. Prototype Phase 1 with a single book section (validate approach)
4. Build full extraction for all books
5. Test query interface and retrieval quality
6. Plan Phase 2 implementation

## Files & Organization

```
DMProject/
├── README.md                 (this file)
├── phase-1-extraction/       (PDF processing, markdown output, chunking)
├── phase-2-queries/          (retrieval interface, embedding models)
├── phase-3-generators/       (NPC, encounter, lore generators)
├── phase-4-dashboard/        (real-time UI, player frontend)
└── docs/                      (architecture notes, decisions, learnings)
```

---

## Current state (2026-07-30)

**Phase 1 — extraction: built and verified.** See
[`phase-1-extraction/README.md`](phase-1-extraction/README.md).

| Asset | Count | Verification |
|---|---|---|
| CORE Discipline records | 121 | 0 warnings; every heading reconciled |
| CORE clan records | 9 | 87/87 fragments trace to their page |
| Stat blocks (4 books) | 345 | all names traceable to the printed page |
| Verified tables | 24 (180 rows) | checked against the book by hand |
| Prose chunks (5 books) | 3,250 (3.2M chars) | 99.89% of words trace to their page span |
| Cross-reference links | 89/89 resolved | 88 land on the exact cited page |

No OCR was needed anywhere — every V5 PDF has a real text layer. The official
errata is applied as a patch layer, so the knowledge base is correct by
construction rather than shipping known-wrong rules.

**Phase 2 — query interface: hybrid retrieval.** See
[`phase-2-queries/README.md`](phase-2-queries/README.md). 3,751 documents
indexed and searched by three passes fused on rank: BM25 over five weighted
fields, an embedding pass (`bge-small-en-v1.5`), and a definitions pass that
scores whether a section *defines* a term or merely uses it.

Quality is reported against three question sets, ordered by how much each has
been spent — parameters were fitted on the first, the definitions pass was
developed against the second, and the third was written afterwards and never
tuned against. Judged on that last set, the definitions pass moves definition
hit@1 from 60% to 80%. On the second, embeddings moved paraphrase hit@3 from 11%
to 33%. The passes are close to independent and neither costs the other
anything.

Paraphrase hit@1 remains 0%: the tool is much better at surfacing the right rule
in the top three for a question phrased in a player's words, and no better at
putting it first. That is the next target.

**Phase 3 — generators** and **Phase 4 — dashboard** not started.

---

**Status:** Phase 1 complete, Phase 2 hybrid retrieval  
**Last updated:** 2026-07-30
