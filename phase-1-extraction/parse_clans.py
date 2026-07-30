"""
Phase 1: extract the CORE Clans chapter into typed records.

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
before the colon is one of the eleven Discipline names the corpus already
knows. That is what makes this extraction exact rather than merely plausible.

**The clan's name is not printed next to its mechanics.** It is on the display
spread pages before, in art type. Rather than hardcode a list of clans -- which
would silently produce nothing if a book named them differently -- the name is
derived from the `<Clan> Archetypes` heading that precedes every clan's
mechanics, and the parser fails loudly if a mechanics block has no name.
"""

from __future__ import annotations

import json
import os
import re
import sys

import fitz

import v5extract as V

BOOK = "CORE - Vampire The Masquerade 5th Edition.pdf"
BOOK_TITLE = "Vampire: The Masquerade 5th Edition (Core)"
CHAPTER = "Clans"

PDF_DIR = os.environ.get("V5_PDF_DIR", os.path.join("..", "pdfs", "V5E - All Official Assets"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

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


def known_disciplines() -> set[str]:
    """The eleven Discipline names, from the already-verified extraction.

    Read from disciplines.json rather than listed here, so that the vocabulary
    cannot drift away from what the Disciplines chapter actually yielded. If
    that file is missing the run stops: guessing the vocabulary is exactly the
    failure mode this closed set exists to prevent.
    """
    path = os.path.join(OUT, "disciplines.json")
    if not os.path.exists(path):
        sys.exit("disciplines.json not found - run parse_disciplines.py first")
    names = {d["name"].strip().lower() for d in json.load(open(path, encoding="utf-8"))}
    # Thin-Blood Alchemy is a Discipline for clan purposes but is titled as a
    # chapter section rather than a Discipline in the source.
    names.add("thin-blood alchemy")
    return names


def clan_records(doc: fitz.Document) -> tuple[list[dict], list[str]]:
    prof = V.profile_book(doc)
    start, end = V.chapter_range(doc, CHAPTER)
    vocab = known_disciplines()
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
            clan = V.title_case(m.group(1).strip())
            continue

        mk = MARKER_RE.match(text)
        if mk:
            key = MARKERS[mk.group(1).lower()]
            rest = text[mk.end():].strip()
            if key == "disciplines":
                # A new Disciplines marker opens a new clan block.
                flush()
                if not clan:
                    warnings.append(f"Disciplines block on printed p.{it.printed_page} "
                                    f"with no preceding '<Clan> Archetypes' heading")
                cur = {"clan": clan, "disciplines": [], "bane": "",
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


def cross_check(records: list[dict]) -> list[str]:
    """Check clan Disciplines against the NPCs printed in other books.

    This is the same trick the errata layer plays: an independent part of the
    corpus names the same facts, so agreement is evidence and disagreement is a
    lead. 143 extracted stat blocks carry a `clan` and a `disciplines` line, and
    a published Brujah should overwhelmingly have Brujah Disciplines.

    Reported, never enforced. Out-of-clan Disciplines are legal and common in
    V5 -- that is what Amalgams, diablerie and long unlives are for -- so a
    mismatch is only alarming in bulk.
    """
    import glob
    by_clan = {r["clan"].lower(): {d["name"].lower() for d in r["disciplines"]}
               for r in records if r["clan"]}
    seen, agree, total = 0, 0, 0
    notes: list[str] = []
    for f in glob.glob(os.path.join(OUT, "*.statblocks.json")):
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
    return notes


def main() -> int:
    path = os.path.join(PDF_DIR, BOOK)
    if not os.path.exists(path):
        sys.exit(f"not found: {path}  (set V5_PDF_DIR)")
    doc = fitz.open(path)
    records, warnings = clan_records(doc)

    for r in records:
        r["book"] = BOOK_TITLE
        r["chapter"] = CHAPTER
        r["id"] = "core.clan." + re.sub(r"[^a-z0-9]+", "-",
                                        (r["clan"] or "unknown").lower()).strip("-")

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

    checked, failed, failures = verify(doc, records)
    warnings += failures
    notes = cross_check(records)
    notes.append(f"{checked - failed}/{checked} extracted fragments trace to the "
                 f"pages they are attributed to ({(checked - failed) / checked:.0%})"
                 if checked else "no fragments to verify")

    lines = [f"# Clans extraction\n", f"{len(records)} clan records from {BOOK_TITLE}.\n",
             "| Clan | Disciplines | Bane | p. |", "|---|---|---|---|"]
    for r in records:
        lines.append("| %s | %s | %s | %s |" % (
            r["clan"], ", ".join(d["name"] for d in r["disciplines"]) or "--",
            (r["bane"][:70] + "...") if len(r["bane"]) > 70 else (r["bane"] or "--"),
            r["printed_page"]))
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
