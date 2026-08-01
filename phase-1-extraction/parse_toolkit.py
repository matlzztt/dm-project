"""
The Storyteller's Toolkit's two random-generator chapters -> typed records.

'100 Victims' (pp.9-21) and '100 Sites' (pp.23-38) are a random-mortal
generator printed in book form: each victim is a pair of names, a description,
a motive and a Resonance; each site is its supporting cast, its Resonance and a
mechanical modifier. That is a feeding scene with a mechanical hook already
attached, and it is the single best thing in the corpus for a street-level
chronicle -- which is what `phase-3-generators/feeding_scene.py` draws from.

Why a parser at all, when `chunk_book.py` already covers these pages: a prose
chunk is the wrong shape for 'give me a victim whose blood boosts Potence'.
That question needs the Resonance as a *field*, not as a sentence retrieval
happens to rank highly.

Two checks do the real work, and they are aimed at different failure modes.

**The raw text layer is an independent witness.** Every parsed value is
checked, with punctuation and spacing removed, against `page.get_text()` for
the pages the record claims -- no profiling, no roles, no column sorting, so it
shares no machinery with the parse it is checking. It catches a value that
absorbed neighbouring prose, a mis-joined hyphen, and a record attributed to
the wrong page.

**The prose chunks are a second, weaker witness.** `chunk_book.py` is a
different state machine over the *same* item stream, so agreement says nothing
about `role()` -- but a disagreement localises a state-machine bug in one of
the two. It found one on the first run, in the chunker rather than here: an
italicised cross-reference inside `85 Stadium`'s supporting cast splits the
prose buffer, so that chunk begins mid-sentence and the field label is lost.
The chunk is missing text the book prints; this parser is not.

Run:  python3 parse_toolkit.py
"""

from __future__ import annotations

import glob
import json
import os
import re
import sys

import fitz

import v5extract as V

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

BOOK = "Storyteller's Toolkit"
PDF_GLOB = "*Toolkit*.pdf"

VICTIM_CHAPTER = "100 Victims"
SITE_CHAPTER = "100 Sites"

# The labels each chapter prints, in the order it prints them. Keyed by the
# label as it appears on the page; the value is the field name in the record.
VICTIM_FIELDS = {
    "names": "names",
    "who they are": "who",
    "what they want": "wants",
    "resonance": "resonance",
}
SITE_FIELDS = {
    "supporting cast": "supporting_cast",
    "resonance(s)": "resonance",
    "other systems": "other_systems",
}

# A value continues onto the next item when it visibly has not finished. The
# same rule as `extract_statblocks.continues()`, and it exists here for the
# same reason: the last field of the last entry in a chapter is followed by
# ordinary prose ('50 Omens...' after `00 Zoo`), and an unbounded continuation
# swallows it. Requiring positive evidence -- an unterminated value -- costs
# nothing on the 199 entries that end in a full stop.
TERMINAL = ".!?\"”’'"

# Resonance names the book actually prints, mapped onto the vocabulary of the
# hand-verified table at core p.227. The book is not internally consistent --
# 'Melancholy' and 'Melancholic' both appear, and sites say 'Animal' where the
# table says 'Animal Blood' -- so the map is the normalisation, and anything
# outside it is reported rather than silently accepted.
RESONANCE_ALIASES = {
    "choleric": "Choleric",
    "melancholy": "Melancholy",
    "melancholic": "Melancholy",
    "phlegmatic": "Phlegmatic",
    "sanguine": "Sanguine",
    "animal": "Animal Blood",
    "animal blood": "Animal Blood",
}

# Two sites print `resonance(s): None` -- the Coal Tunnels and the Crematorium
# have no living supporting cast to have a Resonance. That is a real value, not
# a parse failure, and it has to be distinguishable from one: an empty
# Resonance list with `resonance_raw` set is a site with nobody to feed on.
RESONANCE_NONE = {"none", "none living"}


def find_pdf() -> str | None:
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(HERE), "pdfs", "V5E - All Official Assets")
    hits = glob.glob(os.path.join(pdf_dir, PDF_GLOB))
    return hits[0] if hits else None


def normalise(text: str) -> str:
    """Letters and digits only, lowercased.

    Comparing against the raw text layer has to survive de-hyphenation, soft
    hyphens, tracked-out small caps and the line breaks a narrow column
    introduces. Every one of those is punctuation or whitespace, so removing
    both leaves exactly the content and nothing that differs between the two
    code paths.
    """
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def resonance_vocabulary() -> tuple[dict[str, list[str]], str]:
    """The Resonance -> Disciplines map, read from the hand-verified table.

    Not hardcoded: `out/tables_verified.md` was transcribed from the printed
    page and checked by hand, which makes it better evidence than anything this
    file could assert. If the table is missing the parser says so and stops,
    rather than falling back on a copy of it that could drift.
    """
    path = os.path.join(OUT, "tables_verified.json")
    if not os.path.exists(path):
        return {}, "out/tables_verified.json not found; run build_tables.py"
    for t in json.load(open(path, encoding="utf-8")):
        if t["title"] == "Resonance and Disciplines":
            rows = [r for r in t["rows"][1:] if len(r) == 2]
            return ({r[0]: [d.strip() for d in r[1].split(",")] for r in rows},
                    f"{t['book']}, p.{t['printed_page']}")
    return {}, "no 'Resonance and Disciplines' row in tables_verified.json"


# ------------------------------------------------------------------- parsing

def label_of(text: str, fields: dict[str, str]) -> tuple[str, str] | None:
    """('resonance: Sanguine (...)', VICTIM_FIELDS) -> ('resonance', 'Sanguine (...)')."""
    m = re.match(r"^\s*([A-Za-z()' ]{4,20}?)\s*:\s*(.*)$", text, re.S)
    if not m:
        return None
    key = " ".join(m.group(1).split()).lower()
    if key not in fields:
        return None
    return fields[key], m.group(2).strip()


def parse_chapter(items: list[V.Item], chapter: str, fields: dict[str, str]) -> list[dict]:
    """Entries are opened by a numbered heading and closed by the next one."""
    recs: list[dict] = []
    cur: dict | None = None
    open_field: str | None = None
    inside = False

    for it in items:
        if it.role == "h_chapter":
            inside = it.text == chapter
            cur, open_field = None, None
            continue
        if not inside:
            continue

        if it.role == "h_section":
            m = re.match(r"^(\d{2})\s+(.+)$", it.text.strip())
            if not m:
                # Not a numbered entry: the chapter is over in all but name.
                cur, open_field = None, None
                continue
            # The book numbers its hundred entries for percentile rolls, so the
            # hundredth is printed '00'. Store it as 100 and roll d100.
            num = int(m.group(1)) or 100
            cur = {"number": num, "name": m.group(2).strip(),
                   "printed_page": it.printed_page, "pdf_page": it.pdf_page,
                   "printed_page_end": it.printed_page, "_pieces": {}}
            open_field = None
            recs.append(cur)
            continue

        if cur is None:
            continue

        got = label_of(it.text, fields) if it.role in ("label", "body") else None
        if got:
            key, value = got
            cur[key] = value
            cur["_pieces"][key] = [value]
            open_field = key
            cur["printed_page_end"] = it.printed_page
            continue

        complete = all(f in cur for f in fields.values())
        if it.role == "label" and complete:
            # A labelled line that is not one of this chapter's fields, in an
            # entry that already has all of them, means the chapter has ended:
            # `00 Zoo` is followed by a page of omens, every one of which is a
            # labelled line ('01-02: An unusual number of dead insects...').
            cur, open_field = None, None
            continue
        if not open_field or it.role not in ("label", "body", "italic"):
            continue
        # ...but a labelled line *before* the entry has all its fields is part
        # of one. `47 Hospital` prints its Resonance as a roll, and each
        # outcome is its own colon-led line ('1-6: Melancholy,'); closing the
        # entry there cost it its `other systems` field entirely.
        if cur[open_field][-1:] in TERMINAL:
            open_field = None
            continue
        cur[open_field] = f"{cur[open_field]} {it.text}".strip()
        cur["_pieces"][open_field].append(it.text)
        cur["printed_page_end"] = it.printed_page

    return recs


def split_names(value: str) -> list[str]:
    return [n.strip() for n in value.split(",") if n.strip()]


def split_resonance(value: str) -> tuple[list[str], str, list[str]]:
    """'Sanguine (still got their looks)' -> (['Sanguine'], 'still got...', []).

    Returns the normalised Resonance names, the parenthetical note the book
    prints with them, and any name it could not normalise. Sites print several
    forms: a single name, 'Choleric or Animal', and a random table
    ('Random (1-3: Phlegmatic; 4-6: Melancholy; ...)'), which is why the names
    are pulled out of the whole string rather than off the front of it.
    """
    note = ""
    m = re.search(r"\((.*)\)\s*$", value, re.S)
    if m:
        note = " ".join(m.group(1).split())

    found: list[str] = []
    unknown: list[str] = []
    if " ".join(value.split()).lower().rstrip(".") in RESONANCE_NONE:
        return [], note, []
    for word in re.findall(r"[A-Za-z][A-Za-z ]*[A-Za-z]", value):
        w = " ".join(word.split()).lower()
        if w in RESONANCE_ALIASES:
            found.append(RESONANCE_ALIASES[w])
            continue
        # Only the head of the value has to be a Resonance; the parenthetical
        # is free prose and naming nothing is normal there.
        for part in re.split(r"\bor\b|[,;/]", w):
            part = part.strip()
            if part in RESONANCE_ALIASES:
                found.append(RESONANCE_ALIASES[part])
    if not found:
        unknown.append(value.split("(")[0].strip())

    seen: list[str] = []
    for r in found:
        if r not in seen:
            seen.append(r)
    return seen, note, unknown


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")


def build(recs: list[dict], kind: str) -> tuple[list[dict], list[str]]:
    out: list[dict] = []
    problems: list[str] = []
    for r in recs:
        rec = {
            "id": f"toolkit.{kind}.{r['number']:03d}-{slug(r['name'])}",
            "kind": kind,
            "number": r["number"],
            "name": r["name"],
            "book": BOOK,
            "printed_page": r["printed_page"],
            "pdf_page": r["pdf_page"],
            "printed_page_end": r["printed_page_end"],
        }
        if kind == "victim":
            rec["names"] = split_names(r.get("names", ""))
            rec["who"] = r.get("who", "")
            rec["wants"] = r.get("wants", "")
        else:
            rec["supporting_cast"] = r.get("supporting_cast", "")
            rec["other_systems"] = r.get("other_systems", "")

        raw = r.get("resonance", "")
        names, note, unknown = split_resonance(raw) if raw else ([], "", [])
        rec["resonance"] = names
        rec["resonance_note"] = note
        rec["resonance_raw"] = raw
        for u in unknown:
            problems.append(f"{rec['id']}: {u!r} is not a Resonance in the p.227 table")
        out.append(rec)
    return out, problems


# -------------------------------------------------------------- verification

def verify_against_pdf(doc: fitz.Document, recs: list[dict], parsed: list[dict],
                       fields: dict[str, str]) -> tuple[list[str], int, int]:
    """Every piece of every parsed value must be in the raw text layer.

    Piece by piece, not value by value, and the reason is the failure this
    check had on its first run: it reported 16 values 'not found' that are all
    printed exactly as parsed. A value that wraps across a column break is
    contiguous in *reading* order and split in *raw* order, so the joined
    string cannot appear in `get_text()` however the comparison is normalised.
    That is the harness being wrong about the data -- the repo's standing
    lesson -- and the fix is to check what the raw layer can actually witness.

    So each item that contributed to a value is checked on its own. What this
    cannot check is the *join*: that two pieces belong to the same field, in
    that order. `chunk_book.py` reassembles the same items independently and is
    the witness for that half.
    """
    problems: list[str] = []
    cache: dict[int, str] = {}
    checked = joined = 0

    def page_text(pdf_page: int) -> str:
        if pdf_page not in cache:
            cache[pdf_page] = normalise(doc[pdf_page - 1].get_text())
        return cache[pdf_page]

    for raw, rec in zip(recs, parsed):
        # A value can wrap onto the following page, so the haystack is the
        # record's own page plus one, which is as far as a field ever runs.
        hay = "".join(page_text(p) for p in
                      range(raw["pdf_page"], raw["pdf_page"] + 2)
                      if 1 <= p <= doc.page_count)
        for label, key in fields.items():
            value = raw.get(key)
            if not value:
                problems.append(f"{rec['id']}: no {label!r} field")
                continue
            pieces = raw["_pieces"][key]
            joined += len(pieces) > 1
            for piece in pieces:
                checked += 1
                if normalise(piece) not in hay:
                    problems.append(
                        f"{rec['id']}: {label!r} not found in the text layer of "
                        f"p.{raw['printed_page']} -- {piece[:60]!r}")
    return problems, checked, joined


def verify_against_chunks(parsed: list[dict], raws: list[dict],
                          fields: dict[str, str], section: str) -> list[str]:
    """Cross-check the prose chunker's reading of the same pages."""
    path = os.path.join(OUT, f"{slug(BOOK)}.chunks.jsonl")
    if not os.path.exists(path):
        return [f"{path} not found; run chunk_book.py"]

    text: dict[str, str] = {}
    for line in open(path, encoding="utf-8"):
        c = json.loads(line)
        if c.get("section") == section and c.get("subsection"):
            text[c["subsection"]] = text.get(c["subsection"], "") + " " + c["text"]

    problems: list[str] = []
    for raw, rec in zip(raws, parsed):
        heading = f"{raw['number'] % 100:02d} {rec['name']}"
        chunk = normalise(text.get(heading, ""))
        if not chunk:
            problems.append(f"{rec['id']}: no prose chunk headed {heading!r}")
            continue
        for label, key in fields.items():
            value = raw.get(key)
            if value and normalise(value) not in chunk:
                problems.append(
                    f"{rec['id']}: {label!r} disagrees with the prose chunk")
    return problems


def main() -> int:
    # Windows defaults this process's stdout to the ANSI code page, so an em
    # dash goes out as cp1252 0x97 and any UTF-8 consumer -- terminal, pipe,
    # editor -- renders it as a replacement character. The text here is full of
    # em dashes, bullets and curly quotes because the books are, so say UTF-8
    # explicitly rather than letting the locale decide.
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    path = find_pdf()
    if not path:
        print("Storyteller's Toolkit PDF not found; set V5_PDF_DIR", file=sys.stderr)
        return 1

    res_map, res_source = resonance_vocabulary()
    if not res_map:
        print(res_source, file=sys.stderr)
        return 1

    doc = fitz.open(path)
    prof = V.profile_book(doc)
    items = V.merge_headings(list(V.iter_items(doc, prof, 1, len(doc) + 1)),
                             prof.real_compounds)

    raw_victims = parse_chapter(items, VICTIM_CHAPTER, VICTIM_FIELDS)
    raw_sites = parse_chapter(items, SITE_CHAPTER, SITE_FIELDS)
    victims, problems = build(raw_victims, "victim")
    sites, site_problems = build(raw_sites, "site")
    problems += site_problems

    for label, recs in (("victims", victims), ("sites", sites)):
        if len(recs) != 100:
            problems.append(f"expected 100 {label}, parsed {len(recs)}")
        numbers = [r["number"] for r in recs]
        missing = sorted(set(range(1, 101)) - set(numbers))
        if missing:
            problems.append(f"{label}: no entry numbered {missing}")
        if len(set(numbers)) != len(numbers):
            problems.append(f"{label}: duplicate entry numbers")

    vp, vchecked, vjoined = verify_against_pdf(doc, raw_victims, victims, VICTIM_FIELDS)
    sp, schecked, sjoined = verify_against_pdf(doc, raw_sites, sites, SITE_FIELDS)
    problems += vp + sp
    checked, joined = vchecked + schecked, vjoined + sjoined
    chunk_problems = (
        verify_against_chunks(victims, raw_victims, VICTIM_FIELDS, VICTIM_CHAPTER)
        + verify_against_chunks(sites, raw_sites, SITE_FIELDS, SITE_CHAPTER))

    for r in victims:
        if len(r["names"]) != 2:
            problems.append(f"{r['id']}: {len(r['names'])} names, expected 2")

    # The chapter's own introduction is a free correctness test, in the same
    # way the errata is: 'These victims offer an even breakdown of the four
    # Resonance types' (p.8) is a claim the book makes about its own table, and
    # 25/25/25/25 is what satisfying it looks like. It is checkable without
    # reading the hundred entries, and it fails if the parse loses an entry, or
    # if a Resonance is read off the wrong line -- neither of which moves the
    # entry count. The sites are deliberately *not* checked this way: they are
    # uneven by design (Phlegmatic 43, Animal Blood 4).
    from collections import Counter as _C
    spread = _C(r for x in victims for r in x["resonance"])
    if sorted(spread.values()) != [25, 25, 25, 25]:
        problems.append(
            f"victims: p.8 promises an even breakdown of the four Resonances; "
            f"got {dict(spread)}")

    with open(os.path.join(OUT, "toolkit_victims.json"), "w", encoding="utf-8") as fh:
        json.dump(victims, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "toolkit_sites.json"), "w", encoding="utf-8") as fh:
        json.dump(sites, fh, indent=2, ensure_ascii=False)

    from collections import Counter
    vres = Counter(r for x in victims for r in x["resonance"])
    sres = Counter(r for x in sites for r in x["resonance"])
    lines = [
        "# Storyteller's Toolkit — victims and sites", "",
        f"`{len(victims)}` victims (printed pp.{victims[0]['printed_page']}–"
        f"{victims[-1]['printed_page_end']}) and `{len(sites)}` sites "
        f"(pp.{sites[0]['printed_page']}–{sites[-1]['printed_page_end']}), "
        "parsed from the Toolkit's two random-generator chapters.", "",
        f"Resonance vocabulary is the hand-verified table at {res_source}.", "",
        "| Resonance | Victims | Sites |", "|---|---|---|"]
    for name in res_map:
        lines.append(f"| {name} | {vres.get(name, 0)} | {sres.get(name, 0)} |")
    lines += ["", "The victims' 25/25/25/25 is checked, not observed: p.8 promises "
              "'an even breakdown of the four Resonance types', which is a claim "
              "the book makes about its own table and so a test the parse can "
              "fail. The sites are uneven by design and are not checked that way.",
              "", "Two sites have no Resonance at all — the Coal Tunnels and the "
              "Crematorium print `resonance(s): None`, having no living "
              "supporting cast. That is a value, not a miss."]
    lines += ["", f"## Checks ({len(problems)} problems, "
                  f"{len(chunk_problems)} chunk disagreements)", "",
              f"`{checked}` text fragments were checked against `page.get_text()` "
              "for the pages they claim — a code path that shares no profiling, "
              "role classification or column sorting with the parse. "
              f"`{joined}` of the {len(victims) * len(VICTIM_FIELDS) + len(sites) * len(SITE_FIELDS)}"
              " values were assembled from more than one fragment, and for "
              "those the raw layer can witness the pieces but not the join; "
              "the prose-chunk cross-check below is the witness for that.", ""]
    lines += [f"- {p}" for p in problems] or ["- none"]
    lines += ["", "A zero here is only worth reading because the checks were "
              "shown to fire. Six mutations of the parsed data — a value edited "
              "by one word, a record moved to the wrong page, an entry deleted, "
              "a field run on into the next entry, an invented Resonance, and a "
              "Resonance taken from the neighbouring entry — were each caught.",
              "", "### Prose-chunk cross-check", "",
              "`chunk_book.py` reads the same item stream with a different state "
              "machine. A disagreement localises a bug in one of the two; it does "
              "not by itself say which.", ""]
    lines += [f"- {p}" for p in chunk_problems] or ["- none"]
    lines += ["", "This sat at one disagreement for months — `85 Stadium`, whose "
              "supporting cast contains an italicised cross-reference "
              "(*Night Game*, Core p.326). An italic item was `flavour` rather "
              "than prose, so it flushed the chunker's buffer, and the fragments "
              "either side fell under `MIN_CHUNK_CHARS` and were dropped: the "
              "chunk shipped beginning `Core p. 326)` with its field label gone. "
              "Fixed 2026-08-01, and the one visible case turned out to be one of "
              "**1,756** across 19 books — inline emphasis is italic in every "
              "book. Only this entry had a second parser watching it, which is "
              "the argument for keeping a redundant witness at all. Because this "
              "check reads the PDF rather than the chunks, the zero is "
              "independent confirmation rather than the chunker agreeing with "
              "itself."]
    with open(os.path.join(OUT, "toolkit_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"victims={len(victims)} sites={len(sites)} problems={len(problems)} "
          f"chunk_disagreements={len(chunk_problems)}")
    for p in problems:
        print(f"  ! {p}")
    for p in chunk_problems:
        print(f"  ~ {p}")
    doc.close()
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
