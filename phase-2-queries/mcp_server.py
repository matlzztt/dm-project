"""
MCP server over the V5 corpus.

Exposes the Phase 2 retrieval index as tools an assistant can call. The design
problem here is not retrieval -- that is measured in README.md -- it is that the
consumer is a model rather than a person. A Storyteller who gets a wrong hit
sees the citation, opens the book, and discovers the miss in five seconds. A
model gets a well-formed record with a real book and a real page number and has
no independent way to doubt it, so a confident wrong answer propagates into
whatever it writes next. This project's standing rule is that a plausible wrong
answer is worse than a missing one, and an MCP endpoint is where that rule bites
hardest.

Three things follow, and they are the whole design:

**Every result says which book and printed page it came from.** Not a courtesy:
it is the only thing that lets a caller notice that a question about Chicago was
answered out of Cults of the Blood Gods.

**Coverage is declared, not implied.** 19 of the V5 line's books are indexed and
three more are not yet (their PDFs were truncated on disk until 2026-08-12 and
the extraction run has not happened). Silence about that would read as
absence of evidence -- if the tool never says what it does not know, a model
will assume a confident answer means the source was consulted. `coverage()`
exists to be called, and the limitation is repeated in every tool description
because tool descriptions are what a model actually reads.

Keep those descriptions in step with the corpus. After the corpus grew from 5
books to 19, this file still told callers that Anarch, Camarilla and Chicago
were *not* indexed -- a stale declaration is worse than none, because it is
believed.

**Confidence is graded, never asserted.** See `_confidence`. The signal is weak
and the docstring says so rather than dressing it up as a verdict.

Run:  python3 mcp_server.py
"""

from __future__ import annotations

import logging
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")

# MCP speaks JSON-RPC over stdout. Anything else printed there corrupts the
# framing and the client simply fails to parse the session -- and the libraries
# underneath here are chatty by default: sentence-transformers announces its
# device, huggingface_hub logs every HTTP HEAD it makes while resolving the
# model, and both land on stdout through rich's default handler. Every one of
# these settings has to be in place *before* those modules are imported.
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
# The model is cached and the vectors are prebuilt, so nothing needs the
# network at query time. Going offline removes a startup dependency the tool
# should not have -- this is meant to work at the table.
os.environ.setdefault("HF_HUB_OFFLINE", "1")

# One thread, which saves 714 MB of commit and costs nothing. Measured
# 2026-09-11: commit after the first search is 1739 MB by default and 1025 MB
# with these set, and the first search takes 5.4s either way. The difference is
# OpenBLAS per-thread scratch buffers, sized off 12 logical cores and never
# touched -- RSS was 957 MB against 1739 MB of commit. Windows charges
# reservations against the commit limit, so those 780 MB are what kills this
# process on a 7.8 GB machine while Task Manager still looks fine.
#
# This lives here rather than in the client's config because the client owns
# that file and rewrites it from memory: the same four variables were set in
# claude_desktop_config.json on 2026-09-11 and the app reverted them within
# four minutes, while still running. Here they are version-controlled, and they
# also cover `python mcp_server.py` from a shell. Like everything else in this
# block, they must be set before the imports below -- OpenBLAS reads them once,
# at load.
#
# One thread is right for this workload, not a compromise: only the query is
# encoded live, one short string at a time, on a 33M-parameter model. Batch
# re-encoding is `semantic.py`, a different process that should have the threads.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

logging.basicConfig(level=logging.WARNING, stream=sys.stderr, force=True)
for noisy in ("httpx", "httpcore", "huggingface_hub", "sentence_transformers",
              "transformers", "urllib3", "filelock"):
    logging.getLogger(noisy).setLevel(logging.ERROR)

# Startup timings go to stderr, which the client captures into its log. Without
# them a handshake that expired and a server that died are the same two lines.
log = logging.getLogger("v5-rules")

from mcp.server.fastmcp import FastMCP

import v5index

HERE = os.path.dirname(os.path.abspath(__file__))

# Measured, not chosen by feel. Max cosine over the corpus was taken for the 60
# evaluation questions (all answerable) and for 8 questions whose subjects were
# first confirmed absent from the extracted text. The distributions overlap
# badly -- present questions run 0.620-0.852, absent ones 0.543-0.704 -- so
# these are reporting bands, not a gate. A hard threshold at 0.62 would still
# admit half the absent questions while already refusing a real one.
CONF_LOW = 0.62
CONF_HIGH = 0.70

# The books Phase 1 has actually extracted. Everything else in the V5 line is
# absent, and a query about it will still return the nearest thing in these
# five rather than nothing.
INDEXED_BOOKS = [
    "Vampire: The Masquerade 5th Edition (core rulebook)",
    "Player's Guide",
    "Vampire: The Masquerade Companion",
    "Cults of the Blood Gods",
    "Cults: Children of the Blood",
    "Cults: Forbidden Religions",
    "Cults: Trails of Ash and Bone",
    "Blood Sigils",
    "Anarch",
    "Camarilla",
    "Chicago by Night",
    "Chicago: Let the Streets Run Red",
    "Chicago: The Chicago Folios",
    "Chicago: The Folios Follow-up",
    "Gehenna War",
    "Blood-Stained Love",
    "The Book of Nod",
    "The Book of Nod Apocrypha",
    "Storyteller's Toolkit",
]

# One book is readable but not indexed, and the distinction matters to a
# caller: 'not indexed' and 'not yet indexed' are different facts. All three
# formerly-damaged PDFs turned out to be truncated on disk rather than corrupt
# and were re-extracted whole from the .7z on 2026-08-12; two of them were added
# to the corpus the same day. Boston by Night was held back because chunking
# recovers only 60% of its text layer -- it has no PDF outline and sets body
# text in three faces -- and a book indexed at 60% would be declared covered
# while two fifths of it was missing.
NOT_INDEXED = (
    "Boston by Night (readable, but extraction currently recovers only 60% of "
    "it, so it is deliberately excluded), plus the Storyteller's Screen, the "
    "starter-set material and the loose one-page handouts"
)

COVERAGE_NOTE = (
    "Covers 21 V5 books, including the core rulebook, Player's Guide, "
    "Companion, Anarch, Camarilla, Chicago by Night and its supplements, "
    "Cults of the Blood Gods and its supplements, Blood Sigils, Gehenna War, "
    "Blood-Stained Love, The Fall of London, In Memoriam and the Book of Nod. "
    "NOT covered: Boston by Night. Check the book and page on every result."
)

mcp = FastMCP("v5-rules", instructions=(
    "Rules lookup over the Vampire: The Masquerade 5th Edition corpus. "
    + COVERAGE_NOTE +
    " Every result carries its book and printed page; cite them, and treat a "
    "result whose book is unrelated to the question as a likely miss."
))

_index = None


def index():
    """The index, built once at startup.

    Nothing may call this for the first time after mcp.run() has started --
    see the comment at the bottom of this file. It stays lazy only so that
    importing this module for a test does not load a gigabyte of torch.
    """
    global _index
    if _index is None:
        _index = v5index.load()
    return _index


def _confidence(query: str) -> tuple[str, float]:
    """A graded hint at whether the corpus contains this at all.

    Derived from the best embedding similarity in the corpus, because the fused
    ranking score cannot do this job: reciprocal rank fusion uses only ordering,
    so the top result scores about 0.035 whether the answer is present or
    absent. There is no confidence information in the number the ranker returns.

    This signal is weak and deliberately reported as such. Measured on 60
    answerable questions against 8 confirmed-absent ones, the ranges overlap:
    absent questions reached 0.704 while answerable ones dropped to 0.620. It
    separates the clearly-missing from the clearly-present and is close to
    useless in between, which is why it is surfaced as a band with a caveat
    rather than used to refuse.
    """
    ix = index()
    if ix.semantic is None:
        return "unknown", 0.0
    top = float(ix.semantic.scores(query).max())
    if top < CONF_LOW:
        return "low", top
    if top < CONF_HIGH:
        return "moderate", top
    return "high", top


def _cite(h: dict) -> str:
    page = f"p.{h['page']}"
    if h.get("page_end") and h["page_end"] != h["page"]:
        page = f"pp.{h['page']}-{h['page_end']}"
    return f"{h['book']}, {page}"


@mcp.tool()
def search_rules(query: str, limit: int = 5, kind: str | None = None,
                 book: str | None = None, include_fiction: bool = False,
                 rephrasings: list[str] | None = None) -> dict:
    """Search the V5 rules corpus. Returns passages with book and page citations.

    PASS A REPHRASING FOR ANY QUESTION IN A PLAYER'S OWN WORDS. This is the
    single largest measured improvement available here, and it depends on you:
    add one rephrasing in V5's own vocabulary and results are fused across
    both. Measured on the two question sets nothing has been tuned against,
    `recall@20` went **25% -> 83% on both**. For comparison, tripling the
    embedding model's parameters moved it by nothing at all.

    "can I make someone forget they saw me" -> rephrasings=["Dominate Cloud
    Memory erasing a mortal's memory"]. "how do I stop a frenzy" ->
    rephrasings=["Quell the Beast, resisting frenzy with Willpower"].

    Name the mechanic you think is involved, not a synonym of the question. If
    you have no idea which term applies, omit it rather than guessing -- a
    rephrasing about the wrong mechanic pushes good results down the list.

    COVERAGE: 21 books -- core rulebook, Player's Guide, Companion, Anarch,
    Camarilla, Chicago by Night and its three supplements, Cults of the Blood
    Gods and its three supplements, Blood Sigils, Gehenna War, Blood-Stained
    Love, The Fall of London, In Memoriam, both Books of Nod, Storyteller's
    Toolkit. NOT indexed: Boston by Night (extraction recovers only 60% of it,
    so it is excluded rather than shipped incomplete). A question it would
    answer still returns results here, drawn from the 21 above.
    Always check the `book` field before citing, and call `coverage()` if
    unsure.

    Args:
        query: a natural-language question or a term to look up.
        limit: how many passages to return (default 5).
        kind: restrict to one of power, ritual, formula, discipline, clan, npc,
            table, outcome_table, prose, sidebar.
        book: restrict to books whose name contains this substring.
        include_fiction: include in-world fiction passages. Off by default --
            they read like rules text but are not rules.
        rephrasings: one or two restatements of the question in V5 rules
            vocabulary. Results are fused across all phrasings by rank, so a
            passage either finds is kept.

    Returns a dict with `confidence` (see `confidence_note`), and `results`,
    each carrying `citation`, `book`, `page`, `text`, `found_by`, `see_also`
    and -- when rephrasings were given -- `matched_by`, the indices of the
    phrasings that found it (0 is your original question).
    """
    ix = index()
    k = max(1, min(limit, 20))
    phrasings = [query] + [r for r in (rephrasings or []) if r and r.strip()]
    kw = dict(kind=kind, book=book, exclude_flavour=not include_fiction)
    hits = (ix.search_many(phrasings, k=k, **kw) if len(phrasings) > 1
            else ix.search(query, k=k, **kw))
    band, score = _confidence(query)

    results = []
    for h in hits:
        found = [n for n, r in (("keyword", h.get("lex_rank", 0)),
                                ("meaning", h.get("sem_rank", 0)),
                                ("definition", h.get("def_rank", 0))) if r]
        results.append({
            "name": h["name"] or "(untitled)",
            "kind": h["kind"],
            "citation": _cite(h),
            "book": h["book"],
            "page": h["page"],
            "page_end": h.get("page_end"),
            "section": h.get("breadcrumb") or "",
            "text": h["text"],
            "fields": h.get("fields") or {},
            # Which passes found it. 'keyword' alone on a paraphrased question
            # is a standing hint that the match may be vocabulary coincidence.
            "found_by": found,
            # The book's own '(see p. N)' cross-references from this passage,
            # resolved to pages that are actually in the corpus. These are
            # printed links, not similarity -- unlike everything else in this
            # result, a see_also entry is something the book states.
            "see_also": [
                {"citation": f"{l['book']}, p.{l['page']}",
                 "printed_as": l["printed_as"],
                 "sections": l["sections"][:4]}
                for l in (h.get("see_also") or [])],
            # Present only when rephrasings were given. A result matched only
            # by a rephrasing is one the original wording could not reach --
            # which is the whole point -- and one matched only by the original
            # is a hint that the rephrasing drifted off the question.
            **({"matched_by": h["matched_by"]} if "matched_by" in h else {}),
        })

    return {
        "query": query,
        "confidence": band,
        "confidence_score": round(score, 3),
        "confidence_note": (
            "Weak signal, and it overlaps: 'low' means the corpus probably does "
            "not cover this, 'high' means it probably does, and neither is "
            "reliable enough to act on alone. Judge by whether the book and "
            "section of each result actually match the question."),
        "coverage": COVERAGE_NOTE,
        "results": results,
    }


@mcp.tool()
def get_clan(name: str) -> dict:
    """Look up a clan's in-clan Disciplines and Bane by name. Exact, not search.

    Prefer this over `search_rules` for clan mechanics: it reads the typed
    records extracted from the Clans chapter, so there is no ranking involved
    and no chance of returning a passage that merely mentions the clan.

    Covers all 16 playable clans: the 7 core-rulebook clans plus Caitiff and
    the Thin-Blooded, and the 7 the Player's Guide adds (Banu Haqim, Hecata,
    Lasombra, Ministry, Ravnos, Salubri, Tzimisce). Anything else returns an
    explicit miss with the list of what is available.

    This is worth preferring even now that search covers the same ground:
    'what disciplines do the hecata have' still ranks a Cults supplement
    passage about Hecata characters above the clan's own Disciplines section,
    because more books make near misses closer.
    """
    import json
    path = os.path.join(os.path.dirname(HERE), "phase-1-extraction", "out", "clans.json")
    if not os.path.exists(path):
        return {"error": "clans.json not found; run phase-1-extraction/parse_clans.py"}
    records = json.load(open(path, encoding="utf-8"))
    want = (name or "").strip().lower()
    for r in records:
        if (r["clan"] or "").lower().startswith(want[:6]) and want:
            return {
                "clan": r["clan"],
                "disciplines": [d["name"] for d in r["disciplines"]],
                "discipline_notes": {d["name"]: d["note"] for d in r["disciplines"]},
                "bane": r["bane"],
                "citation": f"{r['book']}, p.{r['printed_page']}",
            }
    return {
        "error": f"no extracted clan record for {name!r}",
        "available": [r["clan"] for r in records],
        "note": ("All 16 playable clans are extracted, so this is a name that "
                 "is not one of them -- a bloodline, or a misspelling. Do not "
                 "substitute a different clan's mechanics."),
    }


@mcp.tool()
def coverage() -> dict:
    """What this corpus does and does not contain. Call before trusting a miss.

    A search always returns its nearest matches, so an unanswerable question
    produces confident-looking output. This tool is how to tell the difference.
    """
    ix = index()
    from collections import Counter
    kinds = Counter(d["kind"] for d in ix.docs)
    books = Counter(d["book"] for d in ix.docs)
    return {
        "documents": ix.N,
        "books_indexed": INDEXED_BOOKS,
        "books_not_indexed": NOT_INDEXED,
        "documents_per_book": dict(books.most_common()),
        "content_kinds": dict(kinds.most_common()),
        "semantic_pass": ix.semantic is not None,
        "measured_quality": {
            "keyword lookups": "100% hit@1, 100% hit@3 (9 held-out questions)",
            "definition lookups (core rulebook terms)":
                "70% hit@1, 100% hit@3 (10 held-out questions)",
            "definition lookups (terms only in supplements)":
                "100% hit@1, 100% hit@3 (8 held-out questions)",
            "paraphrased questions": "0% hit@1, 11% hit@3 (9 held-out questions)",
            "note": ("Two known weak spots. Paraphrase: a question in a "
                     "player's own words often does not surface the right "
                     "rule at all -- prefer looking up V5 terms by name. "
                     "Ranking across 21 books: a term with equally-titled "
                     "sections in several books can return the wrong book's "
                     "section, so check the book and breadcrumb on every "
                     "result."),
        },
        "caveat": ("Extraction is verified against the printed pages, but "
                   "retrieval can still return a passage that merely mentions "
                   "a term rather than defining it. Citations are exact; "
                   "relevance is not guaranteed."),
    }


if __name__ == "__main__":
    # Load everything before mcp.run(), and time it to stderr.
    #
    # This is not a performance choice, it is the only arrangement that works,
    # and the obvious improvement to it deadlocks. **Once the stdio transport
    # is up, this process can no longer import a C extension.** mcp reads stdin
    # on a worker thread, that thread sits in a blocking read whenever no
    # request is in flight, and a `import numpy` on any other thread then stops
    # forever inside `create_module` -- the same frame at 25s, 50s and 75s.
    # Ten lines reproduce it with no mcp and no asyncio involved: start a
    # thread reading lines from a stdin pipe, then import numpy from the main
    # thread. Without the thread the import takes 0.1s; with it, the process
    # never finishes. So a lazy `index()` on the first tool call hangs the tool
    # call, and a background thread overlapping the handshake hangs the thread.
    # Both were tried on 2026-08-19.
    #
    # That leaves the client's deadline as the thing to live with rather than
    # engineer around, and it is what "v5-rules keeps crashing" actually is.
    # The process does not read stdin until mcp.run(), so `initialize` goes
    # unanswered for the whole load, and Claude Desktop cancels the handshake
    # at exactly 60 seconds. Nothing crashes: the client tears down a server
    # that is still starting, which in its log looks identical to a crash.
    #
    # The load is ~6s with the page cache hot and 20-30s cold, almost all of it
    # `import sentence_transformers` pulling in torch -- about a gigabyte of
    # DLLs off disk. So the deciding factor is whether those pages are resident,
    # which is why it fails when the machine is under memory pressure and
    # succeeds when it is not. The Desktop log bears that out: successful
    # handshakes spread from 20s to 56s and one answered at 62s, two seconds
    # late. Nothing in this file can shorten that; see CLAUDE.md.
    #
    # The warm-up query stays for the same reason the load does: encoding
    # pulls in further torch modules, and anything still unimported when
    # mcp.run() starts can never be imported afterwards.
    t0 = time.time()
    ix = index()
    log.warning("index loaded in %.1fs", time.time() - t0)
    if ix.semantic is not None:
        t1 = time.time()
        ix.search("warm up the model", k=1)
        log.warning("model warm in %.1fs (%.1fs total; the client gives 60s)",
                    time.time() - t1, time.time() - t0)
    mcp.run()
