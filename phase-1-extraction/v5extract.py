"""
V5 DM Toolkit - Phase 1 extraction core.

Style-driven structural extraction of VTM V5 PDFs using PyMuPDF.

Design notes (see docs/phase-1-pdf-structure-analysis.md):
  * Every V5 PDF has a real text layer; no OCR anywhere.
  * Structure is recoverable from typography: each book uses a small,
    consistent set of (font, size, colour) styles that map onto heading
    levels, run-in power names and field labels.
  * Font NAMES differ per book, so the style profile is derived per book
    rather than hardcoded.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Iterable

import fitz
from wordfreq import zipf_frequency

# dict-mode extraction without image blocks (much faster on art-heavy pages)
TEXTFLAGS = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES

BULLET_CHARS = set("■▪•●◦◻□☐")


# --------------------------------------------------------------------------
# text normalisation
# --------------------------------------------------------------------------

def is_tracked(text: str) -> bool:
    """True for letter-spaced display type: 'C O R E B O O K', 'VA M P I R E'.

    V5 sets running heads and folios with wide tracking, which the text layer
    renders as mostly single characters separated by spaces. The test is the
    average token length rather than every token being one character -- the
    Player's Guide running head begins 'VA M P I R E', and requiring strictly
    single characters lets that one through as if it were a heading.
    """
    tokens = text.split()
    if len(tokens) < 4:
        return False
    singles = sum(1 for t in tokens if len(t) == 1)
    return singles / len(tokens) >= 0.7


def despace_tracked(text: str) -> str:
    """Collapse letter-spaced display type: 'C O R E B O O K' -> 'COREBOOK'."""
    t = text.strip()
    return "".join(t.split()) if is_tracked(t) else text


HYPHENS = "-‐‑­"
_WORDCHARS = re.compile(r"[^\w']", re.UNICODE)


def _boundary_words(left: str, right: str) -> tuple[str, str]:
    """The word fragments either side of a line-break hyphen."""
    lw = left.split()[-1] if left.split() else ""
    rw = right.split()[0] if right.split() else ""
    return _WORDCHARS.sub("", lw).lower(), _WORDCHARS.sub("", rw).lower()


def collect_real_compounds(doc: fitz.Document, pages: Iterable[int] | None = None) -> set[str]:
    """Hyphenated pairs that occur *mid-line* somewhere in the book.

    This is the decisive signal for de-hyphenation. A justification hyphen can
    only ever appear at a line end, so any hyphenated pair seen in the middle
    of a line is a real compound ('self-control', 'two-way'). Pairs that only
    ever appear at line ends ('Animal-ism') are line breaks.
    """
    found: set[str] = set()
    rng = pages if pages is not None else range(len(doc))
    pat = re.compile(r"(\w+)[" + HYPHENS + r"](\w+)")
    for i in rng:
        for blk in doc[i].get_text("dict", flags=TEXTFLAGS)["blocks"]:
            if blk["type"] != 0:
                continue
            for line in blk["lines"]:
                text = "".join(s["text"] for s in line["spans"])
                # drop the final token so a trailing 'word-' cannot be counted
                for m in pat.finditer(text.rstrip()):
                    if m.end() < len(text.rstrip()):
                        found.add(f"{m.group(1).lower()}-{m.group(2).lower()}")
    return found


def _rejoin(left: str, right: str, real: set[str] | None = None) -> bool:
    """True if a line-break hyphen is soft (justification) rather than real.

    V5's CORE book uses a narrow 3-column measure and produces ~2,800
    line-break hyphens, but real compounds ('blood-hungry') break at line
    ends too.
    """
    lw, rw = _boundary_words(left, right)
    if not lw or not rw:
        return False
    # a capitalised second element is a real compound: 'Animalism-proficient'
    if right.lstrip()[:1].isupper():
        return False
    if real and f"{lw}-{rw}" in real:
        return False
    zj = zipf_frequency(lw + rw, "en")
    if zj >= 0.5:
        return True
    # fusion is not a word; if both halves are common, it is a real compound
    if zipf_frequency(lw, "en") >= 2.5 and zipf_frequency(rw, "en") >= 2.5:
        return False
    return zj > 0.0


def join_lines(lines: list[str], real: set[str] | None = None) -> str:
    """Join physical lines into logical text, resolving line-break hyphens."""
    out = ""
    soft_break = False
    for raw in lines:
        # A soft hyphen (U+00AD) *is* a discretionary line break by definition,
        # so the halves rejoin with no space and no hyphen. Cults of the Blood
        # Gods uses these heavily; stripping them before the join is what
        # produced 'Dexter ity' and 'Cha risma'.
        ends_soft = raw.rstrip().endswith("­")
        ln = raw.replace("­", "").rstrip()
        if not ln.strip():
            continue
        if not out:
            out, soft_break = ln, ends_soft
            continue
        if soft_break:
            out = out.rstrip() + ln.lstrip()
            soft_break = ends_soft
            continue
        soft_break = ends_soft
        if out[-1] in HYPHENS and not out.endswith("--"):
            if _rejoin(out[:-1], ln, real):
                out = out[:-1].rstrip() + ln.lstrip()
            else:
                out = out.rstrip() + ln.lstrip()
        else:
            out = out.rstrip() + " " + ln.lstrip()
    return re.sub(r"[ \t]{2,}", " ", out).strip()


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = "".join(ch for ch in text if ch not in BULLET_CHARS)
    return re.sub(r"\s+", " ", text).strip()


# --------------------------------------------------------------------------
# style profile
# --------------------------------------------------------------------------

Style = tuple[str, float, int]  # (font, rounded size, colour)


def _accentish(colour: int) -> bool:
    """True for V5's crimson accent family (#76031a - #830b20 range)."""
    r, g, b = (colour >> 16) & 255, (colour >> 8) & 255, colour & 255
    return r >= 90 and g <= 60 and b <= 70 and r > g * 2 and r > b * 2


@dataclass
class BookProfile:
    body: Style
    body_size: float
    accent_colours: set[int] = field(default_factory=set)
    drop: set[Style] = field(default_factory=set)
    title_styles: set[Style] = field(default_factory=set)
    page_offset: int = 0  # printed_page = pdf_index_1based - page_offset
    styles: Counter = field(default_factory=Counter)
    real_compounds: set[str] = field(default_factory=set)

    def role(self, span: dict) -> str:
        st = style_of(span)
        if st in self.drop:
            return "drop"
        font, size, colour = st
        text = span["text"]
        if not text.strip():
            return "space"
        if all(ch in BULLET_CHARS or ch.isspace() for ch in text):
            return "bullet"
        if st in self.title_styles:
            return "h_chapter"
        if _accentish(colour) and is_tracked(text):
            return "drop"
        # A small-caps face is always structural, never body. Note that these
        # faces render the initial at full size and the rest at ~70%, so the
        # same word arrives as two spans of different sizes -- size must not be
        # part of this test or labels split mid-word ('S' + 'ystem').
        # Accent colour distinguishes the two uses: CORE names powers in
        # crimson small caps, Blood Sigils sets its field labels in near-black.
        if "SC" in font:
            return "h_runin" if _accentish(colour) else "label"
        if _accentish(colour) and size > self.body_size * 1.15:
            return "h_section"
        # Accent-coloured text at or below body size is a run-in heading unless
        # it reads as a field label. This must be tested *before* the generic
        # bold rule below: the Player's Guide names powers in accent-coloured
        # bold caps at 9.5pt ('ANIMAL MESSENGER'), which the bold rule would
        # otherwise claim as a label and discard for having no colon.
        if _accentish(colour) and size <= self.body_size * 1.15:
            if text.rstrip().endswith(":"):
                return "label"
            # An italic face here is a pull quote, not a heading: the Player's
            # Guide sets its in-fiction epigraphs in accent italic at body
            # size, and they would otherwise be read as run-in headings and
            # then used to name the stat block that follows.
            if "Italic" not in font:
                return "h_runin"
        # Ratio window, not an absolute point spread: the Companion sets field
        # labels at 9pt against an 11pt body.
        if any(w in font for w in ("Bold", "SemiBold", "Heavy", "Black")) and (
            self.body_size * 0.75 <= size <= self.body_size * 1.3
        ):
            return "label"
        # Bold and clearly larger than body, but not large enough to be a
        # chapter title: a block heading. Cults of the Blood Gods names its
        # NPCs in FuturaPT-Bold at 14pt against a 10pt body.
        if any(w in font for w in ("Bold", "SemiBold", "Heavy", "Black")) and (
            size > self.body_size * 1.3
        ):
            return "h_section"
        if "Italic" in font and abs(size - self.body_size) < 2.0:
            return "italic"
        return "body"


def style_of(span: dict) -> Style:
    return (span["font"], round(span["size"], 1), span["color"])


def profile_book(doc: fitz.Document, sample: int = 24) -> BookProfile:
    """Derive a per-book style profile: body style, accent colours, chrome."""
    n = len(doc)
    lo, hi = int(n * 0.12), max(int(n * 0.9), int(n * 0.12) + 1)
    # Sample *pairs* of consecutive pages. A single fixed stride aliases with
    # the recto/verso alternation of running heads: Blood Sigils prints its
    # head only on odd pages, and an even stride from an even start never
    # lands on one, so the head was never recognised as chrome.
    step = max(2, (hi - lo) // max(1, sample // 2))
    pages = sorted({p for base in range(lo, hi, step)
                    for p in (base, base + 1) if lo <= p < hi})

    styles: Counter = Counter()
    edge: Counter = Counter()
    # (style, text) seen at a page edge, counted once per page
    edge_text: dict[tuple[Style, str], set[int]] = {}
    # pages on which each style, and each (style, text), appears at all
    style_pages: dict[Style, set[int]] = {}
    text_pages: dict[tuple[Style, str], set[int]] = {}
    for i in pages:
        page = doc[i]
        h, w = page.rect.height, page.rect.width
        for blk in page.get_text("dict", flags=TEXTFLAGS)["blocks"]:
            if blk["type"] != 0:
                continue
            # Page furniture also lives in the outer margins, not just the top
            # and bottom: Blood Sigils prints a vertical chapter tab at x>0.9W
            # which was being read as a run-in heading and then naming the
            # stat block that followed it.
            near_edge = (
                blk["bbox"][1] < h * 0.08
                or blk["bbox"][3] > h * 0.92
                or blk["bbox"][0] > w * 0.88
                or blk["bbox"][2] < w * 0.12
            )
            for line in blk["lines"]:
                for sp in line["spans"]:
                    if not sp["text"].strip():
                        continue
                    st = style_of(sp)
                    styles[st] += len(sp["text"])
                    key = (st, re.sub(r"\s+", "", sp["text"]).lower())
                    style_pages.setdefault(st, set()).add(i)
                    text_pages.setdefault(key, set()).add(i)
                    if near_edge:
                        edge[st] += 1
                        edge_text.setdefault(key, set()).add(i)

    body = styles.most_common(1)[0][0]
    prof = BookProfile(body=body, body_size=body[1], styles=styles)
    prof.accent_colours = {c for (_, _, c) in styles if _accentish(c)}

    # Chrome = running heads and folios. Two signals, because either alone
    # misses cases: a style that shows up at the page edge a lot, and -- more
    # decisively -- the *same string* appearing at the edge across many pages,
    # which is what a running head actually is. Blood Sigils' 'Vampire: The
    # Masquerade' head slips past the frequency test but not the repeat test,
    # and it was being used to name 14 stat blocks.
    for st, cnt in edge.items():
        if cnt >= max(2, len(pages) * 0.4) and st != body:
            prof.drop.add(st)
    # Margin text repeating across pages is furniture at a lower bar than
    # body-area text: a chapter tab or banner only spans its own chapter, so
    # its share of the whole book is small. Blood Sigils sets the same 44pt
    # banner in two colours, one per chapter, and each alone covers well under
    # a quarter of the book.
    for (st, _text), page_set in edge_text.items():
        if st != body and len(page_set) >= max(3, len(pages) * 0.12):
            prof.drop.add(st)

    # Decorative section banners repeat the same words across a run of pages,
    # anywhere on the page rather than only at the edges -- Blood Sigils prints
    # 'THE SCENE' at 44pt on every page of that chapter, and it was cutting
    # stat blocks in half and then naming the remainder. A genuine heading
    # appears once or twice in a book, never on a quarter of its pages. Require
    # the repeated string to dominate the style's own usage, so a style shared
    # with real headings is not discarded wholesale.
    texts_per_style: Counter = Counter()
    for (st, text), _pages in text_pages.items():
        if len(text) >= 4:
            texts_per_style[st] += 1
    for st, page_set in style_pages.items():
        if st == body or st in prof.drop:
            continue
        # Few distinct strings, spread across many pages: a banner repeated
        # through a chapter, not a heading. Blood Sigils prints 'THE SCENE' /
        # 'THE SECRETS' at 44pt on every page of their chapters, which cut stat
        # blocks in half and then named the remainder. Counting distinct texts
        # matters because one style carries several banner words.
        if (
            len(page_set) >= max(3, len(pages) * 0.25)
            and 0 < texts_per_style[st] <= 6
            and st[1] >= prof.body_size * 1.5
        ):
            prof.drop.add(st)

    # Chapter titles are markedly larger than body text -- but so are the
    # script-face pull quotes in Cults of the Blood Gods, which run to whole
    # paragraphs. Titles are rare, so a genuine title style accounts for only
    # a sliver of the sampled characters; a display face used for prose does
    # not. This separation is wide in practice (0.6-1.1% vs 6.7%).
    total_chars = max(sum(styles.values()), 1)
    for st, cnt in styles.items():
        if st[1] >= prof.body_size * 1.8 and cnt / total_chars < 0.015:
            prof.title_styles.add(st)

    prof.page_offset = detect_page_offset(doc)
    prof.real_compounds = collect_real_compounds(doc)
    return prof


def detect_page_offset(doc: fitz.Document) -> int:
    """printed_page = pdf_1based_index - offset. Constant per V5 book."""
    votes: Counter = Counter()
    n = len(doc)
    for i in range(int(n * 0.15), int(n * 0.85), max(1, n // 30)):
        page = doc[i]
        h = page.rect.height
        best = None
        for blk in page.get_text("dict", flags=TEXTFLAGS)["blocks"]:
            if blk["type"] != 0:
                continue
            y = blk["bbox"][1]
            if not (y < h * 0.08 or y > h * 0.90):
                continue
            for line in blk["lines"]:
                for sp in line["spans"]:
                    t = sp["text"].strip()
                    digits = re.sub(r"\s+", "", t)
                    if digits.isdigit() and 1 <= len(digits) <= 4 and len(t) <= 10:
                        dist = abs(y - h / 2)
                        if best is None or dist > best[0]:
                            best = (dist, int(digits))
        if best:
            votes[(i + 1) - best[1]] += 1
    return votes.most_common(1)[0][0] if votes else 0


# --------------------------------------------------------------------------
# page reading order
# --------------------------------------------------------------------------

def column_sorted_blocks(page: fitz.Page, tol: float = 24.0) -> list[dict]:
    """Order text blocks by column, then vertically within each column.

    V5 uses 2- and 3-column grids. Clustering block left edges recovers the
    column structure explicitly rather than trusting a generic sort.
    """
    blocks = [b for b in page.get_text("dict", flags=TEXTFLAGS)["blocks"] if b["type"] == 0]
    if not blocks:
        return []
    lefts = sorted(b["bbox"][0] for b in blocks)
    cols: list[float] = []
    for x in lefts:
        if not cols or x - cols[-1] > tol:
            cols.append(x)
    def key(b):
        x0, y0 = b["bbox"][0], b["bbox"][1]
        ci = min(range(len(cols)), key=lambda k: abs(cols[k] - x0))
        return (ci, round(y0, 1), x0)
    return sorted(blocks, key=key)


@dataclass
class Item:
    role: str
    text: str
    pdf_page: int      # 1-based
    printed_page: int
    family: str = ""   # primary font family, e.g. 'Cormorant', 'GillSans'
    y0: float = 0.0    # top of the item on the page, in points
    y1: float = 0.0    # bottom


def font_family(font: str) -> str:
    """'GillSans-Bold-SC700' -> 'GillSans'."""
    return re.split(r"[-,]", font, 1)[0]


HEADING_ROLES = ("h_chapter", "h_section", "h_runin")


def _line_segments(line: dict, prof: BookProfile) -> list[tuple[str, str]]:
    """Split one physical line into (role, text) runs.

    Necessary because V5 sets power names as *run-in* headings: the heading and
    the first words of its body text share a line, e.g.
        [bond famulus]  When Blood Bonding an animal,
    Whitespace-only spans are retained so word gaps inside a small-caps
    heading survive ('bond' + ' ' + 'famulus').
    """
    segs: list[tuple[str, str, str]] = []
    for sp in line["spans"]:
        role = prof.role(sp)
        if role in ("drop", "bullet"):
            continue
        text = sp["text"]
        fam = font_family(sp["font"])
        if role == "space":
            if segs:
                segs[-1] = (segs[-1][0], segs[-1][1] + text, segs[-1][2])
            continue
        if segs and segs[-1][0] == role:
            segs[-1] = (role, segs[-1][1] + text, segs[-1][2])
        else:
            segs.append((role, text, fam))
    return [(r, t, f) for r, t, f in segs if t.strip()]


def dedupe_overlaid(blocks: list[dict]) -> list[dict]:
    """Drop spans that repeat identical text at identical coordinates.

    V5 fakes knockout and drop-shadow effects by printing the same string twice
    at the same position in different colours -- Cults of the Blood Gods sets
    every NPC name as black FuturaPT-Bold with a white copy exactly on top. The
    text layer therefore contains 'FRANKLIN BRYANT FRANKLIN BRYANT'.
    """
    seen: set[tuple[str, int, int, int, int]] = set()
    out: list[dict] = []
    for blk in blocks:
        lines = []
        for line in blk.get("lines", []):
            spans = []
            for sp in line["spans"]:
                t = sp["text"].strip()
                if t:
                    key = (t, *(round(v) for v in sp["bbox"]))
                    if key in seen:
                        continue
                    seen.add(key)
                spans.append(sp)
            if spans:
                lines.append({**line, "spans": spans})
        if lines:
            out.append({**blk, "lines": lines})
    return out


def page_items(page: fitz.Page, prof: BookProfile, pdf_page: int) -> list[Item]:
    """Flatten one page into a linear stream of role-tagged text items."""
    items: list[Item] = []
    printed = pdf_page - prof.page_offset

    for blk in dedupe_overlaid(column_sorted_blocks(page)):
        buf: list[str] = []
        buf_role: str | None = None
        buf_fam: str = ""

        def flush():
            nonlocal buf, buf_role, buf_fam
            if buf and buf_role:
                txt = join_lines(buf, prof.real_compounds)
                if buf_role not in ("body", "italic"):
                    txt = clean(txt)
                if txt:
                    items.append(Item(buf_role, txt, pdf_page, printed, buf_fam))
            buf, buf_role, buf_fam = [], None, ""

        def add(role: str, text: str, fam: str = ""):
            nonlocal buf, buf_role, buf_fam
            if buf_role is None:
                buf_role, buf_fam = role, fam
            elif role != buf_role:
                # body lines following a label are that label's continuation
                if buf_role == "label" and role == "body":
                    buf.append(text)
                    return
                flush()
                buf_role, buf_fam = role, fam
            buf.append(text)

        head_run: str | None = None   # heading role still wrapping in this block
        for lno, line in enumerate(blk["lines"]):
            ly0, ly1 = line["bbox"][1], line["bbox"][3]
            segs = _line_segments(line, prof)
            for idx, (role, text, fam) in enumerate(segs):
                # A heading *opens* a paragraph -- but it may then wrap onto
                # following lines ('DR. JAMES' / '"MORTIUS" HOWITT'). So a
                # heading role is honoured on the block's first line, or on a
                # later line only while the same heading is still running.
                #
                # Without the restriction, Cults of the Blood Gods breaks:
                # it sets stat values in accent crimson at body size, so
                # 'Attributes: Strength 3, Dexterity 3, Stamina 4; Cha' /
                # 'risma 1, Manipulation 3...' both read as headings, the
                # second as a wrapped continuation deep inside the block.
                if role in ("h_runin", "h_section"):
                    starts_block = idx == 0 and lno == 0
                    continues = idx == 0 and head_run == role
                    if not (starts_block or continues):
                        head_run = None
                        add("body", text, fam)
                        continue
                    head_run = role
                elif idx == 0:
                    head_run = None
                if role in HEADING_ROLES:
                    flush()
                    items.append(
                        Item(role, clean(despace_tracked(text)), pdf_page, printed,
                             fam, ly0, ly1)
                    )
                elif role == "label":
                    # A field label opens its line. Bold text carrying a colon
                    # *mid*-line is inline emphasis, not a field -- V5 books
                    # cite themselves constantly as '**Vampire: The
                    # Masquerade** (p. 272)', which would otherwise read as a
                    # 'Vampire:' field and break the paragraph in two.
                    if idx == 0 and ":" in text[:48]:
                        flush()
                        add("label", text, fam)
                    else:
                        add("body", text, fam)
                else:
                    add(role, text, fam)
        flush()

    return _merge_dropcaps(items)


def _merge_dropcaps(items: list[Item]) -> list[Item]:
    """V5 opens sections with a large decorative initial, which extracts as a
    lone capital in a title style followed by body starting mid-word."""
    out: list[Item] = []
    i = 0
    while i < len(items):
        it = items[i]
        nxt = items[i + 1] if i + 1 < len(items) else None
        if (
            it.role in ("h_chapter", "h_section")
            and len(it.text) == 1
            and it.text.isalpha()
            and nxt is not None
            and nxt.role in ("body", "italic")
            and nxt.text[:1].islower()
        ):
            out.append(Item(nxt.role, it.text + nxt.text, it.pdf_page, it.printed_page))
            i += 2
            continue
        out.append(it)
        i += 1
    return out


# Longest plausible heading. Anything longer in a heading style is display
# type used for prose (a pull quote), not a heading.
MAX_HEADING_CHARS = 90


def merge_headings(items: list[Item], real: set[str] | None = None) -> list[Item]:
    """Rejoin wrapped headings and demote over-long ones to prose.

    Two problems solved together:
      * A heading that wraps extracts as two items ('Thin-Blood' / 'Alchemy',
        "Wake with Evening's Fresh-" / 'ness'). Consecutive items in the same
        heading role on one page are always a single heading -- a real V5
        heading is never followed straight away by another with no body text
        between them.
      * Some books set flavour prose in a large display face (Cults of the
        Blood Gods uses Cornet-Regular at 1.8x body). Length separates the two.
    """
    merged: list[Item] = []
    for it in items:
        if (
            merged
            and it.role in ("h_chapter", "h_runin", "h_section")
            and merged[-1].role == it.role
            and merged[-1].pdf_page == it.pdf_page
            # Section headings only merge when they are physically consecutive
            # lines. Two h_sections separated by a gap are two different things
            # ('Level 2 Rituals' then the ritual name 'Craftmaster'); a name
            # split across lines ('DR. JAMES' / '"MORTIUS" HOWITT') sits
            # directly beneath its first line, in a separate block.
            # (a small negative gap is normal: consecutive lines of display
            # type overlap slightly because of their leading)
            and (it.role != "h_section" or -8 <= it.y0 - merged[-1].y1 <= 8)
        ):
            text = join_lines([merged[-1].text, it.text], real)
            merged[-1] = Item(it.role, text, it.pdf_page, it.printed_page,
                              merged[-1].family, merged[-1].y0, it.y1)
        else:
            merged.append(it)

    out: list[Item] = []
    for it in merged:
        if it.role in HEADING_ROLES and len(it.text) > MAX_HEADING_CHARS:
            out.append(Item("body", it.text, it.pdf_page, it.printed_page,
                            it.family, it.y0, it.y1))
        else:
            out.append(it)
    return out


def mark_asides(items: list[Item], body_family: str) -> list[Item]:
    """Tag sidebar titles and their contents so they don't split the main flow.

    V5 sets sidebars entirely in a secondary family (CORE's are GillSans
    against a Cormorant body). The distinction from a genuine run-in heading
    matters: the Player's Guide names powers in GillSans too, but *its* body
    text continues in the body family. So the test is not the heading's own
    family -- it is whether the text that follows stays in that same
    non-body family.

    Without this, CORE's 'HOW FAST IS FAST?' sidebar in the middle of Celerity
    reads as a power and steals the Cost and System fields belonging to Blink.
    """
    out = list(items)
    i = 0
    while i < len(out):
        it = out[i]
        if (
            it.role in ("h_runin", "h_section")
            and it.family
            and it.family != body_family
        ):
            nxt = out[i + 1] if i + 1 < len(out) else None
            if nxt and nxt.role in ("body", "italic", "label") and nxt.family == it.family:
                out[i] = Item("aside_title", it.text, it.pdf_page, it.printed_page, it.family)
                j = i + 1
                while j < len(out) and out[j].family == it.family and out[j].role in (
                    "body", "italic", "label"
                ):
                    # Labels keep their role: sidebars in Cults of the Blood
                    # Gods carry real NPC stat blocks, and their fields must
                    # still be detectable.
                    if out[j].role != "label":
                        out[j] = Item("aside", out[j].text, out[j].pdf_page,
                                      out[j].printed_page, out[j].family)
                    j += 1
                i = j
                continue
        i += 1
    return out


# --------------------------------------------------------------------------
# chapter selection
# --------------------------------------------------------------------------

def chapter_range(doc: fitz.Document, name: str, level: int = 2) -> tuple[int, int]:
    """1-based [start, end) PDF page range of a top-level TOC entry.

    The `level` default is CORE's, and books disagree: the Player's Guide files
    'Clans' at level 1 where CORE has it at level 2. A miss therefore reports
    which level *does* carry the name, because the bare StopIteration this used
    to raise carried no message at all and read as a missing chapter rather
    than a wrong depth.
    """
    toc = [t for t in doc.get_toc() if t[0] == level]
    idx = next((k for k, t in enumerate(toc) if t[1].strip().lower() == name.lower()), None)
    if idx is None:
        elsewhere = sorted({t[0] for t in doc.get_toc()
                            if t[1].strip().lower() == name.lower()})
        hint = (f"; it is at level {elsewhere[0]}" if len(elsewhere) == 1
                else f"; it is at levels {elsewhere}" if elsewhere
                else " and no other level has it either")
        raise LookupError(f"no level-{level} TOC entry named {name!r}{hint}")
    start = toc[idx][2]
    end = toc[idx + 1][2] if idx + 1 < len(toc) else len(doc) + 1
    return start, end


def subsections(doc: fitz.Document, start: int, end: int, level: int = 3) -> list[tuple[str, int, int]]:
    """(title, start_page, end_page) for TOC entries inside a page range."""
    hits = [t for t in doc.get_toc() if t[0] == level and start <= t[2] < end]
    out = []
    for k, (_, title, pg) in enumerate(hits):
        nxt = hits[k + 1][2] if k + 1 < len(hits) else end
        out.append((title.strip(), pg, nxt))
    return out


def iter_items(doc: fitz.Document, prof: BookProfile, start: int, end: int) -> Iterable[Item]:
    for p in range(start, end):
        yield from page_items(doc[p - 1], prof, p)


# --------------------------------------------------------------------------
# display helpers
# --------------------------------------------------------------------------

_SMALL = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on",
          "or", "the", "to", "with", "out"}


def title_case(name: str) -> str:
    """V5 sets power names in a small-caps face applied to lowercase text, so
    the text layer carries no capitalisation information at all."""
    words = name.split()
    out = []
    for i, w in enumerate(words):
        lw = w.lower()
        if i > 0 and lw in _SMALL:
            out.append(lw)
        else:
            out.append(lw[:1].upper() + lw[1:])
    return " ".join(out)


def to_dict(obj) -> dict:
    return asdict(obj)
