# Storyteller's Toolkit — victims and sites

`100` victims (printed pp.9–21) and `100` sites (pp.23–37), parsed from the Toolkit's two random-generator chapters.

Resonance vocabulary is the hand-verified table at Vampire: The Masquerade 5th Edition (Core), p.227.

| Resonance | Victims | Sites |
|---|---|---|
| Choleric | 25 | 30 |
| Melancholy | 25 | 26 |
| Phlegmatic | 25 | 43 |
| Sanguine | 25 | 32 |
| Animal Blood | 0 | 4 |

The victims' 25/25/25/25 is checked, not observed: p.8 promises 'an even breakdown of the four Resonance types', which is a claim the book makes about its own table and so a test the parse can fail. The sites are uneven by design and are not checked that way.

Two sites have no Resonance at all — the Coal Tunnels and the Crematorium print `resonance(s): None`, having no living supporting cast. That is a value, not a miss.

## Checks (0 problems, 0 chunk disagreements)

`733` text fragments were checked against `page.get_text()` for the pages they claim — a code path that shares no profiling, role classification or column sorting with the parse. `31` of the 700 values were assembled from more than one fragment, and for those the raw layer can witness the pieces but not the join; the prose-chunk cross-check below is the witness for that.

- none

A zero here is only worth reading because the checks were shown to fire. Six mutations of the parsed data — a value edited by one word, a record moved to the wrong page, an entry deleted, a field run on into the next entry, an invented Resonance, and a Resonance taken from the neighbouring entry — were each caught.

### Prose-chunk cross-check

`chunk_book.py` reads the same item stream with a different state machine. A disagreement localises a bug in one of the two; it does not by itself say which.

- none

This sat at one disagreement for months — `85 Stadium`, whose supporting cast contains an italicised cross-reference (*Night Game*, Core p.326). An italic item was `flavour` rather than prose, so it flushed the chunker's buffer, and the fragments either side fell under `MIN_CHUNK_CHARS` and were dropped: the chunk shipped beginning `Core p. 326)` with its field label gone. Fixed 2026-08-01, and the one visible case turned out to be one of **1,756** across 19 books — inline emphasis is italic in every book. Only this entry had a second parser watching it, which is the argument for keeping a redundant witness at all. Because this check reads the PDF rather than the chunks, the zero is independent confirmation rather than the chunker agreeing with itself.
