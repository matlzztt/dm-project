"""
Whole-book prose chunking for retrieval.

`parse_disciplines.py` handles one chapter of one book in depth. This walks an
entire book and emits heading-bounded chunks with a breadcrumb, a printed page
number and a content kind, which is what the rest of the corpus needs:

  * it covers the chapters the stat block extractors do not touch, which is
    what leaves cross-references unresolved; and
  * it is the right shape for the prose books (the Companion yields two stat
    blocks in 65 pages because it is prose, not records).

Chunk kinds, so retrieval can weight them differently:
  prose    body text -- the default
  flavour  in-fiction italic passages: useful for tone, noise for rules lookups
  sidebar  boxed asides, set in a secondary font family

Run:  python3 chunk_book.py ["Book Name.pdf" ...]
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter

import fitz

import v5extract as V

MAX_CHUNK_CHARS = 2400
MIN_CHUNK_CHARS = 120

# Chapters with no retrieval value: pure navigation or credits.
SKIP_CHAPTERS = {"index", "table of contents", "credits", "back cover",
                 "mature content warning", "kickstarter backers"}

# An alphabetical index is dropped by SKIP_CHAPTERS only when the PDF outline
# names it. The Player's Guide's outline stops at 'Consolidated Antagonists',
# so its index at printed pp.244-246 inherited that chapter and shipped as nine
# chunks -- 10,714 U+FFFD, because PyMuPDF cannot map the dot leaders' glyphs.
#
# Detect it by what it is rather than by where it is: a page whose text layer
# is mostly unmappable characters carries no retrievable text, whatever the
# breadcrumb claims. Measured over all 21 books, exactly three pages exceed
# zero and all three are that index, at density 0.734-0.746; every other page
# in the corpus is at 0.000. The threshold has the whole interval to itself,
# so it is set well clear of both ends rather than fitted to either.
UNMAPPABLE = "�"
UNMAPPABLE_PAGE_DENSITY = 0.20

# An italic run is 'flavour' -- an in-fiction passage -- only when it is a
# block. Mid-sentence emphasis is italic too: a book title, a cross-reference,
# a stressed word. Treating those as flavour flushes the buffer twice, and any
# resulting fragment under MIN_CHUNK_CHARS is then dropped outright, so the
# text is not merely split but lost. That is the '85 Stadium' defect -- its
# supporting cast reads 'On game night: 80,000 of them (see' / *Night Game,* /
# 'Core p. 326)...', and the chunk shipped starting at 'Core p. 326)' with its
# label gone -- and it was never confined to that entry: the rule below fires
# 1,756 times across all 19 books.
#
# Style alone cannot tell the two apart; style plus position can. Emphasis is
# short, sits between body text on the same page, and continues a sentence the
# preceding item left open. The last clause is what protects the genuine
# blocks: an italicised EXAMPLE, a ritual's liturgy and an epigraph are all
# introduced by a colon or a heading, so they close the preceding item and stay
# flavour.
INLINE_ITALIC_MAX_CHARS = 80
SENTENCE_CLOSERS = (".", "!", "?", "”", '"', "’", ":", ";", "—", "-")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")


def toc_chapter_map(doc: fitz.Document) -> dict[int, str]:
    """pdf page (1-based) -> chapter title, from the PDF outline.

    The outline is the authoritative spine where it exists: it names chapters
    the way the book's own contents page does, rather than however the running
    heads happen to be typeset.
    """
    lv2 = [t for t in doc.get_toc() if t[0] == 2]
    if not lv2:
        lv2 = [t for t in doc.get_toc() if t[0] <= 2]
    out: dict[int, str] = {}
    for i, (_lvl, title, page) in enumerate(lv2):
        end = lv2[i + 1][2] if i + 1 < len(lv2) else len(doc) + 1
        for p in range(page, end):
            # Outline titles carry the line breaks of the printed contents page
            # ('New Thin-Blood \nAlchemy Formulae'). They end up in breadcrumbs,
            # which are indexed and displayed, so collapse the whitespace here
            # rather than leaving every consumer to cope with it.
            out[p] = " ".join(title.split())
    return out


def split_paragraphs(paras: list[str], limit: int) -> list[str]:
    out: list[str] = []
    cur: list[str] = []
    size = 0
    for p in paras:
        if cur and size + len(p) > limit:
            out.append("\n\n".join(cur))
            cur, size = [], 0
        cur.append(p)
        size += len(p) + 2
    if cur:
        out.append("\n\n".join(cur))
    return out


def unmappable_pages(items: list[V.Item]) -> set[int]:
    """pdf pages whose text layer is mostly characters PyMuPDF could not map."""
    tally: dict[int, list[int]] = {}
    for it in items:
        row = tally.setdefault(it.pdf_page, [0, 0])
        row[0] += it.text.count(UNMAPPABLE)
        row[1] += len(it.text)
    return {p for p, (bad, total) in tally.items()
            if total and bad / total > UNMAPPABLE_PAGE_DENSITY}


def inline_italics(items: list[V.Item]) -> set[int]:
    """Indices of italic items that are mid-sentence emphasis, not flavour."""
    out: set[int] = set()
    for i, it in enumerate(items):
        if it.role != "italic" or len(it.text) > INLINE_ITALIC_MAX_CHARS:
            continue
        if not (0 < i < len(items) - 1):
            continue
        prev, nxt = items[i - 1], items[i + 1]
        if prev.role not in ("body", "label") or nxt.role not in ("body", "label"):
            continue
        if prev.pdf_page != it.pdf_page or nxt.pdf_page != it.pdf_page:
            continue
        if prev.text.rstrip().endswith(SENTENCE_CLOSERS):
            continue
        out.add(i)
    return out


def chunk(doc: fitz.Document, prof: V.BookProfile, book: str) -> list[dict]:
    items = V.merge_headings(list(V.iter_items(doc, prof, 1, len(doc) + 1)),
                             prof.real_compounds)
    items = V.mark_asides(items, V.font_family(prof.body[0]))
    skip_pages = unmappable_pages(items)
    items = [it for it in items if it.pdf_page not in skip_pages]
    emphasis = inline_italics(items)
    chapters = toc_chapter_map(doc)

    chunks: list[dict] = []
    section: str | None = None
    subsection: str | None = None
    buf: list[str] = []
    buf_kind = "prose"
    start: tuple[int, int] | None = None   # (printed, pdf) of the first item
    end: tuple[int, int] | None = None     # ...and of the last

    def flush():
        nonlocal buf, start, end, buf_kind
        if buf and start:
            for part in split_paragraphs([p for p in buf if p.strip()], MAX_CHUNK_CHARS):
                if len(part) >= MIN_CHUNK_CHARS:
                    chapter = chapters.get(start[1], "")
                    chunks.append({
                        "id": f"{slug(book)}.{slug(chapter)[:24]}.p{start[0]}.{len(chunks)}",
                        "book": book,
                        "chapter": chapter,
                        "section": section,
                        "subsection": subsection,
                        "kind": buf_kind,
                        "printed_page": start[0],
                        "pdf_page": start[1],
                        # A heading-bounded chunk can run over several pages;
                        # retrieval needs the span, not just where it began.
                        "printed_page_end": (end or start)[0],
                        "pdf_page_end": (end or start)[1],
                        "text": part,
                    })
        buf, start, end = [], None, None
        buf_kind = "prose"

    def add(text: str, kind: str, it: V.Item):
        nonlocal buf, start, buf_kind, end
        # The outline chapter can change at a page boundary with no heading
        # item to flush on, and a chunk takes its chapter and printed page from
        # its *first* item. A buffer spanning that boundary therefore mislabels
        # everything after it -- and when the chapter it opened in is one of
        # SKIP_CHAPTERS, the filter at the end discards the lot. Four pages of
        # Chicago Folios fiction inherited 'Table of Contents' from the page
        # the buffer happened to open on and vanished exactly that way, once
        # inline emphasis stopped flushing and let buffers run further.
        if start is not None and chapters.get(it.pdf_page, "") != chapters.get(start[1], ""):
            flush()
        if kind != buf_kind:
            flush()
            buf_kind = kind
        if start is None:
            start = (it.printed_page, it.pdf_page)
        end = (it.printed_page, it.pdf_page)
        buf.append(text)

    for i, it in enumerate(items):
        role, text = it.role, it.text
        if role == "italic" and i in emphasis:
            # keep it in the sentence it belongs to, at the buffer's own kind
            add(text, buf_kind, it)
        elif role == "h_chapter":
            flush()
            section, subsection = text, None
        elif role == "h_section":
            flush()
            subsection = text
        elif role == "h_runin":
            # a run-in heading opens a paragraph rather than a section
            add(f"**{V.title_case(text) if text.islower() else text}**", "prose", it)
        elif role == "aside_title":
            flush()
            add(f"**{text}**", "sidebar", it)
        elif role == "aside":
            add(text, "sidebar", it)
        elif role == "italic":
            add(text, "flavour", it)
        elif role in ("body", "label"):
            add(text, "prose", it)
    flush()

    # Drop navigation-only chapters, and front matter: the printed-page offset
    # makes cover and advisory pages come out at page <= 0, which is a reliable
    # marker for material that precedes the book's own numbering.
    return [c for c in chunks
            if c["chapter"].strip().lower() not in SKIP_CHAPTERS
            and c["printed_page"] >= 1]


def run(pdf_dir: str, books: list[str], out_dir: str) -> int:
    os.makedirs(out_dir, exist_ok=True)
    summary = []
    for bk in books:
        path = os.path.join(pdf_dir, bk)
        if not os.path.exists(path):
            print(f"  skip (not found): {bk}", file=sys.stderr)
            continue
        doc = fitz.open(path)
        title = re.sub(r"\.pdf$", "", bk, flags=re.I)
        title = re.sub(r"\s*-\s*V5E\s*$", "", title)
        title = re.sub(r"^(SOURCE|CORE|STORY)\s*-\s*", "", title).strip()
        prof = V.profile_book(doc)
        cs = chunk(doc, prof, title)

        # No length cap. `slug(title)[:40]` truncated exactly one book --
        # 'chicago-supplement-let-the-streets-run-red' is 42 characters and
        # landed on disk as '...run-r.chunks.jsonl'. `extract_statblocks.py`
        # does not truncate, so that book's chunks and its stat blocks had
        # different slugs, and `resolve_xrefs.build_index` derives the book
        # from the filename: it saw two books and could never resolve a
        # reference inside Let the Streets Run Red against its own 689 prose
        # chunks. The ids inside the file were always the full slug, so
        # nothing but the filename was ever wrong -- which is why it survived.
        name = slug(title)
        with open(os.path.join(out_dir, f"{name}.chunks.jsonl"), "w", encoding="utf-8") as fh:
            for c in cs:
                fh.write(json.dumps(c, ensure_ascii=False) + "\n")

        kinds = Counter(c["kind"] for c in cs)
        # Pages a chunk *covers*, not pages a chunk *begins on*. Counting starts
        # answers a different question and gets less accurate the longer chunks
        # get: when inline emphasis stopped splitting buffers, Chicago by Night
        # fell from 246 to 211 by that measure while its character count went
        # up. The span union is what 'printed pages covered' claims to mean --
        # 344 for that book, against 357 PDF pages.
        pages = set()
        for c in cs:
            pages |= set(range(c["printed_page"], c["printed_page_end"] + 1))
        chapters = len({c["chapter"] for c in cs if c["chapter"]})
        summary.append({"book": title, "pdf_pages": len(doc), "chunks": len(cs),
                        "pages": len(pages), "chapters": chapters, "kinds": dict(kinds),
                        "chars": sum(len(c["text"]) for c in cs)})
        print(f"{title[:34]:36} pages={len(doc):4} chunks={len(cs):5} "
              f"covering {len(pages):4} printed pages  {dict(kinds)}")
        doc.close()

    lines = ["# Prose chunking", "",
             "Heading-bounded retrieval chunks for whole books.", "",
             "| Book | PDF pages | Chunks | Printed pages covered | Chapters | Kinds |",
             "|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(f"| {s['book']} | {s['pdf_pages']} | {s['chunks']} | {s['pages']} | "
                     f"{s['chapters']} | {s['kinds']} |")
    with open(os.path.join(out_dir, "chunks_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return 0


# Every book the corpus covers. This was the original five for a long time
# after the corpus grew to nineteen, so the documented `python3 chunk_book.py`
# rebuilt a quarter of the chunks and silently left the rest at whatever the
# last explicit run produced. A default that does not reproduce the committed
# numbers is a trap, and the identical one had already been fixed in
# `extract_statblocks.py`.
#
# Boston by Night, The Fall of London and In Memoriam were absent because their
# PDFs were truncated on disk. Re-extracted from the .7z on 2026-08-12; all
# three now open with is_repaired=False, real text layers and zero U+FFFD, so
# they were added here on 2026-08-12. That is a corpus change and it invalidates
# the vectors: re-run semantic.py after this.
#
# Boston by Night is deliberately NOT here, and the reason is measured rather
# than suspected. Chunked, it keeps **60.1%** of its own text layer (76,250
# chars of 126,907) against 93-95% for every other book, and 28 of its 90 pages
# yield nothing at all. Reading order was the predicted problem and is not the
# actual one: the book has no PDF outline whatsoever (0 entries) and sets body
# text in three different faces -- EBGaramond-Regular in white, EBGaramond-
# Medium in near-black, and whole pages of EBGaramond-MediumItalic. The
# profiler locks onto one of the three and everything in the other two falls
# off. Fixing that is a profiler change, which moves all six extraction
# numbers, so it is its own measured piece of work rather than a passenger on
# a corpus batch.
#
# Shipping it at 60% would be worse than leaving it out: `coverage()` would
# declare Boston covered while two fifths of it is missing, which is exactly
# the confidently-wrong answer this project treats as worse than a gap.
DEFAULT_BOOKS = [
    "CORE - Vampire The Masquerade 5th Edition.pdf",
    "CORE - Storyteller's Toolkit - V5E.pdf",
    "SOURCE - Player's Guide - V5E.pdf",
    "SOURCE - VtM Companion - V5E.pdf",
    "SOURCE - Anarch - V5E.pdf",
    "SOURCE - Camarilla - V5E.pdf",
    "SOURCE - Blood Sigils - V5E.pdf",
    "SOURCE - Blood-Stained Love - V5E.pdf",
    "SOURCE - Gehenna War, the - V5E.pdf",
    "SOURCE - Book of Nod, the - V5E.pdf",
    "SOURCE - Book of Nod Apocrypha- the - V5E.pdf",
    "SOURCE - Chicago by Night - V5E.pdf",
    "SOURCE - Chicago Supplement - Let the Streets Run Red - V5E.pdf",
    "SOURCE - Chicago Supplement - The Chicago Folios - V5E.pdf",
    "SOURCE - Chicago Supplement - The Folios Follow-up - V5E.pdf",
    "SOURCE - Cults of the Blood Gods - V5E.pdf",
    "SOURCE - Cults Supplement - Children of the Blood - V5E.pdf",
    "SOURCE - Cults Supplement - Forbidden Religions - V5E.pdf",
    "SOURCE - Cults Supplement - Trails of Ash and Bone - V5E.pdf",
    "SOURCE - Fall of London - V5E.pdf",
    "SOURCE - In Memoriam - V5E.pdf",
]


def main(argv: list[str]) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(here), "pdfs", "V5E - All Official Assets"
    )
    return run(pdf_dir, argv[1:] or DEFAULT_BOOKS, os.path.join(here, "out"))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
