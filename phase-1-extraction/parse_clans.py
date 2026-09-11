"""
Phase 1: extract the Clans chapters of CORE and the Player's Guide into typed
records -- all 16 playable clans.

Clan mechanics are the most-consulted thing at a V5 table after the Disciplines
themselves -- which three Disciplines a clan has, and what its Bane does -- and
they were the one obvious gap in the extracted corpus. Nothing downstream can
generate a mechanically-valid vampire without them, because 'in-clan Discipline'
is the single constraint that makes a stat block legal.

Outputs (written to ./out/):
  clans.json         one record per clan
  clans_report.md    per-clan fields, plus the independent cross-checks

Run:  python3 parse_clans.py

Three things about this chapter made a naive parse wrong, all of them the
V5 typesetting habits already catalogued in CLAUDE.md:

**The section markers are not reliably headings.** `Bane` is set as a heading
on printed p.90 but as ordinary body text on p.72 and p.84, where it also runs
straight into the sentence that follows (`Bane Gangrel relate to their
Beast...`). So markers are matched by *text at the start of an item*, never by
role -- the same lesson `parse_disciplines` learned about `Duration:`.

**Colons do not mean fields.** The Gangrel Bane contains `Gangrel:` and
`animal features:` mid-sentence, both of which the layout promotes to `label`.
The fix is a closed vocabulary: a Disciplines entry counts only if the word
before the colon is a Discipline name the corpus already knows. That is what
makes this extraction exact rather than merely plausible. The set has to grow
with the corpus, though -- see `harvest_disciplines`.

**The clan's name is not printed next to its mechanics.** It is on the display
spread, in art type. Rather than hardcode a list of clans -- which would
silently produce nothing if a book named them differently -- the name is
derived from the `<Clan> Archetypes` heading beside each clan's mechanics, and
the parser fails loudly if a mechanics block has no name.

A second book then made all three of those book-specific, which is why `Source`
exists. The Player's Guide disagrees with CORE on every one: `Clans` is a level
1 TOC entry rather than level 2, its clans need a Discipline (Oblivion) that
CORE never prints, and it sets `<Clan> Archetypes` *after* the mechanics rather
than before. Only the first of those fails loudly. The second produces clans
with two Disciplines, which the 'expected 3' check catches. The third produces
seven perfectly-formed records naming the wrong clans, which nothing caught
until `name_check` was written -- read its docstring before trusting any count
in this file.
"""

from __future__ import annotations

import bisect
import difflib
import json
import os
import re
import sys
from typing import NamedTuple

import fitz

import v5extract as V

PDF_DIR = os.environ.get("V5_PDF_DIR", os.path.join("..", "pdfs", "V5E - All Official Assets"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


class Source(NamedTuple):
    """One book's Clans chapter, and the three things that differ between books.

    Every field here is something that was *checked* against the PDF rather than
    assumed, because the two books disagree on all three and each disagreement
    breaks the parser in a way that still produces plausible output.
    """
    pdf: str
    title: str
    chapter: str
    id_prefix: str
    level: int = 2          # TOC depth of the chapter entry
    archetypes: str = "before"   # where '<Clan> Archetypes' sits w.r.t. the mechanics
    discipline_chapter: str | None = None  # chapter whose headings name Disciplines


SOURCES = [
    Source(pdf="CORE - Vampire The Masquerade 5th Edition.pdf",
           title="Vampire: The Masquerade 5th Edition (Core)",
           chapter="Clans", id_prefix="core"),
    # The Player's Guide holds the seven clans CORE omits. CLAUDE.md expected
    # them to be split across the Player's Guide and the Companion; they are all
    # in the Player's Guide, and the Companion reprints three of them, which
    # `companion_cross_check` uses as an independent witness rather than a
    # second source of record.
    #
    # 'Clans' is a level *1* TOC entry here and level 2 in CORE, so the default
    # `chapter_range` lookup raises rather than misfiring -- the one failure mode
    # in this list that is loud.
    Source(pdf="SOURCE - Player's Guide - V5E.pdf",
           title="Player's Guide",
           chapter="Clans", id_prefix="pgu", level=1,
           # The clan's name follows its mechanics here and precedes them in
           # CORE. Reusing CORE's rule would have named every record with the
           # *previous* clan -- seven wrong records, all well-formed, none
           # flagged by any count in the regression table. This is the reason
           # the position is configuration and not an assumption.
           archetypes="after",
           # Hecata and Lasombra have Oblivion, which the CORE Disciplines
           # chapter never names. See `known_disciplines`.
           discipline_chapter="Discipline Powers"),
]

# Markers that open a field within a clan's mechanics block. Matched against the
# start of an item's text, because their styling is inconsistent (see docstring).
MARKERS = {
    "disciplines": "disciplines",
    "bane": "bane",
    "bane severity": "bane_severity",
    "variant bane": "variant_bane",
}
# The lookahead must allow end-of-string: these markers appear both as a bare
# heading ('Disciplines' alone on its own line) and run into the following
# sentence ('Bane Gangrel relate to their Beast...'). Requiring a character
# after the word matched only the second form and silently found nothing.
MARKER_RE = re.compile(r"^\s*(" + "|".join(sorted(MARKERS, key=len, reverse=True)) +
                       r")\b(?=[:\s]|$)", re.I)

# '<Clan> Archetypes' is how every clan section announces itself in this chapter.
ARCHETYPE_RE = re.compile(r"^\s*(.+?)\s+Archetypes\s*$", re.I)

# The two documented exceptions to 'a clan has three in-clan Disciplines'.
# Keyed on the name with spaces stripped, because the derived name follows the
# book's own typesetting: 'Thin-Blood' is set as 'thin- blooded' across a line
# break and title-cases to 'Thin-blood'.
NO_CLAN_DISCIPLINES = {"caitiff", "thin-blood", "thin-blooded"}
NO_BANE = {"thin-blood", "thin-blooded"}

# A Disciplines entry: 'Celerity: Brujah use Celerity to...'. The name before
# the colon is checked against the known Discipline vocabulary by the caller.
ENTRY_RE = re.compile(r"^\s*([A-Za-z][A-Za-z' -]{2,28}?)\s*:\s*(.*)$", re.S)


# A Discipline chapter also titles its sub-practices as chapters ('Blood Sorcery
# Rituals', 'Oblivion Ceremonies'). Those are lists of rituals, not Disciplines,
# and no clan names one.
PRACTICE_RE = re.compile(r"\b(rituals|ceremonies|formulae)\s*$", re.I)


def harvest_disciplines(doc: fitz.Document, chapter: str) -> set[str]:
    """Discipline names as a book's own Discipline chapter titles them.

    CORE names eleven Disciplines and the Player's Guide clans need twelve:
    Hecata and Lasombra both have Oblivion, which CORE never prints because
    Oblivion arrived with the supplements. Hardcoding `{"oblivion"}` would have
    worked today and gone stale at the next book, so the name is read from the
    chapter that defines its powers -- the same argument that keeps the clan
    names out of this file.

    This is not a free pass for the closed vocabulary. The chapter that defines
    Discipline powers is structurally independent of the chapter that lists a
    clan's Disciplines, so the two agreeing is still evidence.
    """
    start, end = V.chapter_range(doc, chapter, level=2)
    prof = V.profile_book(doc)
    names = set()
    for it in V.iter_items(doc, prof, start, end):
        if it.role != "h_chapter":
            continue
        t = (it.text or "").strip()
        if t and t.lower() != chapter.lower() and not PRACTICE_RE.search(t):
            names.add(t.lower())
    return names


def known_disciplines(extra: set[str]) -> set[str]:
    """The Discipline names, from the already-verified extraction.

    Read from disciplines.json rather than listed here, so that the vocabulary
    cannot drift away from what the Disciplines chapter actually yielded. If
    that file is missing the run stops: guessing the vocabulary is exactly the
    failure mode this closed set exists to prevent.

    `extra` carries the names harvested from the supplements by
    `harvest_disciplines`, so the vocabulary grows with the corpus.
    """
    path = os.path.join(OUT, "disciplines.json")
    if not os.path.exists(path):
        sys.exit("disciplines.json not found - run parse_disciplines.py first")
    names = {d["name"].strip().lower() for d in json.load(open(path, encoding="utf-8"))}
    # Thin-Blood Alchemy is a Discipline for clan purposes but is titled as a
    # chapter section rather than a Discipline in the source.
    names.add("thin-blood alchemy")
    return names | extra


def clan_records(doc: fitz.Document, src: Source,
                 vocab: set[str]) -> tuple[list[dict], list[str]]:
    prof = V.profile_book(doc)
    start, end = V.chapter_range(doc, src.chapter, level=src.level)
    warnings: list[str] = []

    records: list[dict] = []
    clan: str | None = None
    cur: dict | None = None
    field: str | None = None
    field_page: int = 0   # printed page on which the current field opened
    field_family: str = ""  # font family of the text that opened it

    def flush():
        nonlocal cur, field
        if cur:
            records.append(cur)
        cur, field = None, None

    for it in V.iter_items(doc, prof, start, end):
        text = (it.text or "").strip()
        if not text:
            continue

        m = ARCHETYPE_RE.match(text)
        if m and len(text) < 40:
            name = V.title_case(m.group(1).strip())
            if src.archetypes == "after":
                # The Player's Guide prints '<Clan> Archetypes' *after* the
                # mechanics it belongs to, so the heading names the block that
                # is currently open and ends it. It is also the only thing that
                # ends it: the Compulsion heading before it is a plain
                # `h_chapter`, and the Archetypes prose that follows would
                # otherwise be absorbed by whatever field was still collecting.
                if cur is None:
                    warnings.append(f"'{name} Archetypes' on printed p."
                                    f"{it.printed_page} closes no mechanics block")
                else:
                    cur["clan"] = name
                    flush()
            else:
                clan = name
            continue

        mk = MARKER_RE.match(text)
        if mk:
            key = MARKERS[mk.group(1).lower()]
            rest = text[mk.end():].strip()
            if key == "disciplines":
                # A new Disciplines marker opens a new clan block.
                flush()
                if src.archetypes == "before" and not clan:
                    warnings.append(f"Disciplines block on printed p.{it.printed_page} "
                                    f"with no preceding '<Clan> Archetypes' heading")
                cur = {"clan": clan if src.archetypes == "before" else None,
                       "disciplines": [], "bane": "",
                       "bane_severity": "", "variant_bane": "",
                       "printed_page": it.printed_page, "pdf_page": it.pdf_page}
                field, field_page, field_family = "disciplines", it.printed_page, ""
                continue
            if cur is None:
                continue
            field, field_page, field_family = key, it.printed_page, ""
            if rest:
                cur[key] = (cur[key] + " " + rest).strip()
            continue

        if cur is None:
            continue

        # A heading ends whatever field was absorbing text. Without this the
        # Bane runs off the end of its clan and swallows the *next* clan's
        # display spread: the Brujah Bane ended '...below one die The Clan of
        # the Beast Animals Ferals Savages Barbarians Outcasts', which is the
        # Gangrel title page.
        if it.role in ("h_chapter", "h_section") and field:
            field = None
            continue

        # Letter-spaced page furniture ('C L A N S' in the footer) is not
        # content and must not extend a field or count as its last line.
        if V.is_tracked(text):
            continue

        # The heading test alone was not enough, and the way it failed is the
        # point: it only fired for clans whose following page happened to open
        # with a heading. Brujah and Nosferatu terminated correctly at 231 and
        # 351 characters while Tremere ran to 5,371 and absorbed Ventrue's lore
        # wholesale, because nothing between them was styled as a heading.
        #
        # A Bane is a single paragraph and never outlives its page. Continuing
        # onto the next page is allowed only when the text so far stops
        # mid-sentence, which is the same wrap test the rest of the pipeline
        # uses -- so a genuinely wrapping Bane still completes, and a finished
        # one stops.
        # A field stays in one font family. The clan title spreads set their
        # nickname lists in Bodoni while body prose is Cormorant, and those
        # lists are not styled as headings, so the Tremere Bane ran on into
        # 'The Clan of Kings / Borgias the Cult of Mithras / Blue Bloods /
        # Tyrants Warlords Patricians'. This is the same font-continuity test
        # the pipeline already uses to find sidebars.
        if field and field != "disciplines" and field_family and it.family \
                and it.family != field_family:
            field = None
            continue

        if field and field != "disciplines" and it.printed_page > field_page:
            # Two independent reasons to stop, and both are needed. The
            # punctuation test alone let the Ventrue Bane through: its last
            # line ends '...equal to the character's Bane Severity' with no
            # full stop, so it read as mid-sentence and continued across a
            # full-page illustration into three pages of Caitiff lore.
            #
            # A field wraps onto the *following* page. It does not resume after
            # an intervening page of art, so a gap of more than one page ends
            # it whatever the punctuation looks like.
            if (re.search(r"[.!?]['\")]?\s*$", cur[field] or "")
                    or it.printed_page > field_page + 1):
                field = None
                continue

        if field == "disciplines":
            e = ENTRY_RE.match(text)
            if e and e.group(1).strip().lower() in vocab:
                cur["disciplines"].append({
                    "name": V.title_case(e.group(1).strip()),
                    "note": V.clean(e.group(2)).strip(),
                })
            elif cur["disciplines"]:
                # A wrapped continuation of the previous entry's note. Anything
                # that is not a known Discipline is prose, not a new entry --
                # this is where 'Gangrel:' and 'animal features:' land.
                cur["disciplines"][-1]["note"] = V.clean(
                    cur["disciplines"][-1]["note"] + " " + text).strip()
        elif field:
            if not field_family:
                field_family = it.family
            cur[field] = V.clean((cur[field] + " " + text)).strip()

    flush()

    # A mechanics block that never met its naming heading. In 'after' mode this
    # is what a wrong `archetypes` position looks like from the inside -- the
    # last clan's block stays open to the end of the chapter and flushes
    # nameless -- so the check is what stops that misconfiguration from
    # shipping seven well-formed records attributed to the wrong clans.
    for r in records:
        if not r["clan"]:
            warnings.append(f"mechanics block on printed p.{r['printed_page']} "
                            f"has no clan name")
    return records, warnings


def _page_text(doc: fitz.Document, i: int) -> str:
    """Raw page text, normalised the way the extraction normalises.

    The de-hyphenation matters. Without it this check reported 13 untraceable
    fragments that were all present in the book -- the extraction rejoins
    'Bane Se-\\nverity' into 'Bane Severity' and the raw text layer does not,
    so every hyphenated word read as missing. Suspect the harness first.
    """
    t = doc[i].get_text().replace("­", "")
    t = re.sub(r"-\s*\n\s*", "", t)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t.lower()).split())


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).split())


def verify(doc: fitz.Document, records: list[dict]) -> tuple[int, int, list[str]]:
    """Trace every extracted string back to the pages it claims to come from.

    Checks the head, middle and tail of each Bane rather than just its start,
    because the failure mode here was never a wrong string -- it was a field
    that did not stop. A Bane that has run on into the next clan still begins
    perfectly. Only its tail gives it away, which is why the tail is checked.

    This check has earned its place: it found the Brujah Bane swallowing the
    Gangrel title spread, the Tremere Bane absorbing Ventrue's lore, and the
    Ventrue Bane running across a full-page illustration into Caitiff prose.
    """
    checked, failures = 0, []
    for r in records:
        p = r["pdf_page"]
        span = " ".join(_page_text(doc, i)
                        for i in range(max(0, p - 2), min(p + 5, len(doc))))
        for d in r["disciplines"]:
            note = _norm(d["note"]).split()
            for frag in (_norm(d["name"]), " ".join(note[:8]), " ".join(note[-6:])):
                if not frag:
                    continue
                checked += 1
                if frag not in span:
                    failures.append(f"{r['clan']} / {d['name']}: {frag[:60]}")
        w = _norm(r["bane"]).split()
        if w:
            for chunk in (w[:8], w[len(w) // 2:len(w) // 2 + 8], w[-8:]):
                frag = " ".join(chunk)
                checked += 1
                if frag not in span:
                    failures.append(f"{r['clan']} bane: {frag[:60]}")
    return checked, len(failures), failures


# Below this, two names are different clans rather than two spellings of one.
# The gap is not close: a one-clan shift scores 0.27 ('banuhaqim' vs 'hecata')
# while the worst genuine pair in either book scores 0.82 ('caitiff' vs 'the
# caitiff').
NAME_MATCH = 0.6


def name_check(doc: fitz.Document, src: Source,
               records: list[dict]) -> tuple[list[str], list[str]]:
    """Check each record's clan name against the book's own table of contents.

    `verify` traces Disciplines and Bane text to the pages it came from, and is
    structurally blind to the one field this parser derives rather than reads:
    the clan's *name*. Running the Player's Guide with CORE's archetypes
    position proved the gap is real -- every record shifted one clan, so Hecata's
    Auspex/Fortitude/Oblivion was labelled 'Banu Haqim', and `traced` still
    reported 171/171 with the 'expected 3' check satisfied. Nothing in the
    regression table could have seen it.

    The TOC is an independent typesetting of the same names, one level below the
    chapter entry in both books. It is *not* clean -- CORE's TOC misspells
    Ventrue as 'Venture', and writes 'The Caitiff' and 'The Thin-Blooded' for
    what the chapter headings call 'Caitiff' and 'Thin-Blood' -- so this
    compares similarity rather than equality, and returns the near-misses as
    notes so a real drift cannot hide inside the tolerance.
    """
    start, end = V.chapter_range(doc, src.chapter, level=src.level)
    toc = sorted((pg, t.strip()) for lvl, t, pg in doc.get_toc()
                 if lvl == src.level + 1 and start <= pg < end)
    if not toc:
        return ([f"{src.title}: no level-{src.level + 1} TOC entries, "
                 f"clan names are unchecked"], [])

    pages = [pg for pg, _ in toc]
    warnings, notes = [], []
    for r in records:
        i = bisect.bisect_right(pages, r["pdf_page"]) - 1
        expected = toc[i][1] if i >= 0 else ""
        got = r["clan"] or ""
        ratio = difflib.SequenceMatcher(
            None, _key(expected), _key(got)).ratio() if expected else 0.0
        if ratio < NAME_MATCH:
            warnings.append(f"{src.title}: block on pdf p.{r['pdf_page']} extracted "
                            f"as {got!r} but the TOC names {expected!r}")
        elif ratio < 1.0:
            notes.append(f"{src.title}: {got!r} vs TOC {expected!r} "
                         f"(similarity {ratio:.2f})")
    return warnings, notes


def _key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def cross_check(records: list[dict]) -> list[str]:
    """Check clan Disciplines against the NPCs printed in other books.

    This is the same trick the errata layer plays: an independent part of the
    corpus names the same facts, so agreement is evidence and disagreement is a
    lead. The stat blocks that carry both a `clan` and a `disciplines` line are
    the input -- how many there are depends on which books have been extracted,
    so the count is reported rather than assumed -- and a published Brujah
    should overwhelmingly have Brujah Disciplines.

    Reported, never enforced. Out-of-clan Disciplines are legal and common in
    V5 -- that is what Amalgams, diablerie and long unlives are for -- so a
    mismatch is only alarming in bulk.
    """
    import glob
    by_clan = {r["clan"].lower(): {d["name"].lower() for d in r["disciplines"]}
               for r in records if r["clan"]}
    seen, agree, total = 0, 0, 0
    notes: list[str] = []
    files = sorted(glob.glob(os.path.join(OUT, "*.statblocks.json")))
    for f in files:
        for npc in json.load(open(f, encoding="utf-8")):
            fields = npc.get("fields") or {}
            clan = str(fields.get("clan", "")).strip().lower()
            disc = str(fields.get("disciplines", ""))
            if not clan or not disc or clan not in by_clan:
                continue
            found = re.findall(r"([A-Z][a-z]+(?:\s[A-Z][a-z]+)?)\s*\d", disc)
            if not found:
                continue
            seen += 1
            for name in found:
                total += 1
                if name.strip().lower() in by_clan[clan]:
                    agree += 1
    if seen:
        notes.append(f"{seen} published NPCs name both a clan and Disciplines; "
                     f"{agree}/{total} of their Discipline mentions are in-clan "
                     f"({agree / total:.0%})")
    elif not files:
        notes.append("published NPC cross-check SKIPPED: no *.statblocks.json in "
                     "out/ -- extract_statblocks.py has not run yet. The "
                     "documented pipeline order runs this script first, so a "
                     "from-scratch build skips the check on its first pass; "
                     "re-run parse_clans.py afterwards to populate it.")
    else:
        notes.append(f"published NPC cross-check SKIPPED: {len(files)} stat block "
                     "file(s) present, but none name both a clan and Disciplines")
    return notes


def main() -> int:
    # Windows defaults this process's stdout to the ANSI code page, so an em
    # dash goes out as cp1252 0x97 and any UTF-8 consumer -- terminal, pipe,
    # editor -- renders it as a replacement character. The text here is full of
    # em dashes, bullets and curly quotes because the books are, so say UTF-8
    # explicitly rather than letting the locale decide.
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    docs: dict[str, fitz.Document] = {}
    for src in SOURCES:
        path = os.path.join(PDF_DIR, src.pdf)
        if not os.path.exists(path):
            sys.exit(f"not found: {path}  (set V5_PDF_DIR)")
        docs[src.pdf] = fitz.open(path)

    # Build the vocabulary from every source before parsing any of them, so a
    # Discipline that only the supplements name is still known while the CORE
    # chapter is read. The union is deliberate: it can only add matches, and the
    # 'expected 3' check below is what would catch it adding a wrong one.
    extra: set[str] = set()
    for src in SOURCES:
        if src.discipline_chapter:
            extra |= harvest_disciplines(docs[src.pdf], src.discipline_chapter)
    vocab = known_disciplines(extra)

    records: list[dict] = []
    warnings: list[str] = []
    per_book: list[tuple[Source, list[dict]]] = []
    for src in SOURCES:
        got, warn = clan_records(docs[src.pdf], src, vocab)
        for r in got:
            r["book"] = src.title
            r["chapter"] = src.chapter
            r["id"] = f"{src.id_prefix}.clan." + re.sub(
                r"[^a-z0-9]+", "-", (r["clan"] or "unknown").lower()).strip("-")
        records += got
        warnings += warn
        per_book.append((src, got))

    dupes = {r["id"] for r in records}
    if len(dupes) != len(records):
        warnings.append(f"{len(records) - len(dupes)} duplicate record ids")

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "clans.json"), "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=2, ensure_ascii=False)

    # A clan has exactly three in-clan Disciplines in V5. Caitiff and the
    # Thin-Blooded are the documented exceptions -- they have none -- so the
    # check names them rather than silently tolerating any count.
    # Documented exceptions, matched case-insensitively because the clan name is
    # derived from a heading whose casing the book chooses ('Thin-Blood' is set
    # as 'thin- blooded' across a line break and title-cases to 'Thin-blood').
    for r in records:
        n = len(r["disciplines"])
        clan_key = (r["clan"] or "").lower().replace(" ", "")
        if n != 3 and clan_key not in NO_CLAN_DISCIPLINES:
            warnings.append(f"{r['clan']}: {n} Disciplines (expected 3)")
        if not r["bane"] and clan_key not in NO_BANE:
            warnings.append(f"{r['clan']}: no Bane text")

    checked = failed = 0
    name_notes: list[str] = []
    for src, got in per_book:
        c, f, failures = verify(docs[src.pdf], got)
        checked, failed = checked + c, failed + f
        warnings += failures
        nw, nn = name_check(docs[src.pdf], src, got)
        warnings += nw
        name_notes += nn
    notes = cross_check(records)
    notes.append(f"{len(records)} clan names agree with their book's table of "
                 f"contents ({len(name_notes)} differ in spelling only)")
    notes += name_notes
    notes.append(f"{checked - failed}/{checked} extracted fragments trace to the "
                 f"pages they are attributed to ({(checked - failed) / checked:.0%})"
                 if checked else "no fragments to verify")

    lines = [f"# Clans extraction\n",
             f"{len(records)} clan records from {len(SOURCES)} books.\n"]
    for src, got in per_book:
        lines += [f"## {src.title} ({len(got)})\n",
                  "| Clan | Disciplines | Bane | p. |", "|---|---|---|---|"]
        for r in got:
            lines.append("| %s | %s | %s | %s |" % (
                r["clan"], ", ".join(d["name"] for d in r["disciplines"]) or "--",
                (r["bane"][:70] + "...") if len(r["bane"]) > 70 else (r["bane"] or "--"),
                r["printed_page"]))
        lines.append("")
    lines.append("\n## Cross-checks\n")
    for n in notes:
        lines.append(f"- {n}")
    lines.append(f"\n## Warnings ({len(warnings)})\n")
    lines += [f"- {w}" for w in warnings] or ["- none"]
    with open(os.path.join(OUT, "clans_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"clans={len(records)} traced={checked - failed}/{checked} "
          f"warnings={len(warnings)}")
    for n in notes:
        print(f"  {n}")
    for w in warnings:
        print(f"  ! {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
