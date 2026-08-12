"""
Generic, book-agnostic stat block extraction.

`parse_disciplines.py` is a chapter-specific state machine. This module instead
finds stat blocks *anywhere* in *any* V5 book by looking for clusters of known
field labels, and classifies each cluster by which vocabulary it uses:

  power  Cost / System / Duration / Dice Pools / Ingredients / Process ...
  npc    Clan / Sire / Embraced / Attributes / Skills / Disciplines ...

Requiring at least two labels from a known vocabulary is what makes this safe.
V5 books are full of colon-led lines that are not fields at all -- dialogue
('Zhang: ...', 'Subject 23: ...'), running heads and TOC entries -- and none of
those cluster with real field names.

Run:  python3 extract_statblocks.py ["Book Name.pdf" ...]
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict

import fitz

import v5extract as V

# ---------------------------------------------------------------- vocabularies

POWER_FIELDS = {
    "amalgam": "amalgam",
    "prerequisite": "prerequisites",
    "prerequisites": "prerequisites",
    "prerequisite power": "prerequisites",
    "prerequisite powers": "prerequisites",
    "dice pool": "dice_pools",
    "dice pools": "dice_pools",
    "cost": "cost",
    "activation cost": "cost",
    "system": "system",
    "duration": "duration",
    "ingredients": "ingredients",
    "process": "process",
    "general difficulty": "difficulty",
    "general difficulties": "difficulty",
    "special": "special",
    "possible extras": "extras",
    "additional rolls": "additional_rolls",
    "possible rewards": "rewards",
    "rewards": "rewards",
    "possible consequences": "consequences",
    "athanor": "athanor",
    "preferred resonances": "resonance",
    "resonance": "resonance",
    "blood resonance": "resonance",
    "type": "type",
    "masquerade threat": "masquerade_threat",
}

NPC_FIELDS = {
    "clan": "clan",
    "sire": "sire",
    "embraced": "embraced",
    "generation": "generation",
    "ambition": "ambition",
    "desire": "desire",
    "convictions": "convictions",
    "conviction": "convictions",
    "touchstones": "touchstones",
    "touchstone": "touchstones",
    "attributes": "attributes",
    "secondary attributes": "secondary_attributes",
    "skills": "skills",
    "disciplines": "disciplines",
    "disciplines and powers": "disciplines",
    "blood potency": "blood_potency",
    "humanity": "humanity",
    "standard dice pools": "standard_dice_pools",
    "exceptional dice pools": "exceptional_dice_pools",
    "equipment": "equipment",
    "quote": "quote",
    "predator type": "predator_type",
    "notable traits": "notable_traits",
    "advantages": "advantages",
    "flaws": "flaws",
    "merits": "merits",
    "true age": "true_age",
    "apparent age": "apparent_age",
}

ALL_FIELDS = {**POWER_FIELDS, **NPC_FIELDS}

# Minimum recognised labels for a cluster to count as a stat block.
MIN_FIELDS = 2
# A cluster is broken by this many consecutive non-label items.
MAX_GAP = 3

LEVEL_RE = re.compile(r"^Level\s+([1-5])\b", re.I)

# Longest body item that can plausibly be the tail of a wrapped field value.
# A value continued across a column break is the remainder of one line; the
# prose that follows a stat block is a whole paragraph.
MAX_CONTINUATION_CHARS = 60

_TERMINAL = ('.', '!', '?', '"', '”', '’', "'")
_CONNECTIVE = (',', ';', ':', '-', '–', '—', '/')
# Words that cannot end a field value. 'Disciplines: ... Dominate or' and
# 'Equipment: ... copied fragments of' are mid-phrase by construction, so the
# next item continues them however long it is -- the length test below would
# otherwise drop a wrapped Skills or Disciplines list, which is exactly what
# it did to Blood Sigils p.122 and the Chicago Folios p.143.
_DANGLING = {"or", "and", "of", "to", "the", "a", "an", "in", "with", "plus",
             "per", "for", "from", "by", "on", "at"}

# Fields whose value is a paragraph of rules text rather than a list of terms.
# The distinction decides how a value may continue: `Clan: Brujah` is a closed
# token list and anything after it belongs to something else, while `System:`
# runs to several sentences and continues across a column break as a matter of
# course. Applying the strict rule to both cut 19 genuine System/Dice Pools
# continuations in the Player's Guide, which is what made the split necessary.
PROSE_FIELDS = {
    "system", "process", "special", "amalgam", "difficulty", "extras",
    "rewards", "consequences", "additional_rolls", "masquerade_threat",
    "quote", "notable_traits", "advantages", "flaws", "merits", "ingredients",
}


def dangles(value: str, text: str) -> bool:
    """Is the value *obviously* mid-phrase, whatever else this item looks like?

    The strict half of `continues`, without the prose-field exemption, and it
    exists to settle a precedence question. `System:` values are prose and may
    continue across anything, so asking `continues` whether a body item extends
    one always says yes -- which swallowed every power name in Chicago by
    Night's Oblivion appendix, since each follows a System paragraph. Only the
    positive evidence can outrank a name: the value breaks off on a connective,
    or the item starts mid-sentence.
    """
    v, t = value.rstrip(), text.strip()
    if not v or not t:
        return False
    if v.endswith(_TERMINAL):
        return False
    return (t[:1].islower()
            or v.endswith(_CONNECTIVE)
            or v.split()[-1].lower() in _DANGLING)


def continues(field: str, value: str, text: str) -> bool:
    """True if a body item is the tail of `value` rather than the next paragraph.

    The append used to be unconditional, on the theory that a field value can
    wrap across a column break. It can -- but so does the write-up that follows
    the block, and nothing distinguished the two. The last field of an NPC sheet
    was therefore absorbing up to MAX_GAP paragraphs of clan lore: 86 of 679
    blocks carried foreign prose in a field, and only 11 of them were flagged,
    because a runaway field still *begins* perfectly.

    Note that the common case -- a value wrapping onto the next line of the same
    text block -- never reaches here; `v5extract.page_items` folds those into
    the label. What arrives here comes from a *different* block, which is
    already weak evidence of continuation. So require positive signs of one:

      * the value does not already end in sentence punctuation, and
      * the item is a line remainder rather than a paragraph, and
      * it does not open a sentence of its own -- either it starts lowercase,
        or the value breaks off on a connective that demands more.

    Prose fields are exempt: see PROSE_FIELDS.
    """
    v = value.rstrip()
    t = text.strip()
    if not t:
        return False
    if field in PROSE_FIELDS:
        return True
    if not v:
        return True   # 'Touchstones:' with the value starting on the next line
    if v.endswith(_TERMINAL):
        return False
    if v.endswith(_CONNECTIVE) or v.split()[-1].lower() in _DANGLING:
        return True
    # A lowercase start means mid-sentence, but that alone is not enough to
    # lift the length cap, and the pair of cases that proves it is worth
    # keeping. Both look identical at the join:
    #
    #   Skills: ...Persuasion (Lovebomb | ing) 5, Subterfuge 3; Academics...
    #   Clan:   Lasombra              | ed in history books as one of the...
    #
    # The first is a Skills list broken mid-word across a column, 119
    # characters of it. The second is a stranded suffix at the head of a
    # paragraph of clan lore, and letting it through put 190 characters of
    # prose in a `Clan:` field. Capping both truncated the Skills list;
    # capping neither re-broke the Clan field.
    #
    # What separates them is what the continuation *is*. An enumerated field
    # continues as more enumeration -- 'Subterfuge 3; Academics (Psychology)
    # 3' -- and prose does not carry ratings. So past the cap, require the
    # continuation to keep counting.
    if t[:1].islower():
        return len(t) <= MAX_CONTINUATION_CHARS or _enumerated(t)
    return len(t) <= MAX_CONTINUATION_CHARS and not t[:1].isupper()


def _enumerated(text: str) -> bool:
    """Does this read as more of a rated list rather than as prose?"""
    toks = text.split()
    if len(toks) < 4:
        return False
    rated = sum(1 for w in toks if re.fullmatch(r"\(?\d+[.,;)]?", w))
    return rated / len(toks) >= 0.15

# V5's long character write-ups are divided by all-caps section markers --
# 'MORTAL DAYS: SELFIES AND BRUNCH', 'KINDRED NIGHTS: ...', 'PLOTS AND
# SCHEMES:', 'DOMAIN AND HAVEN:'. The stat block sits at the end of the
# write-up, so the *nearest* heading is one of these markers rather than the
# character. Naming has to step back past them to reach the actual name.
# Not case-sensitive on the marker itself: the Chicago Folios set the same
# dividers in title case ('Mortal Days: The Hand of the Lord'), and an
# all-caps-only pattern let those through to name a stat block.
SECTION_MARKER_RE = re.compile(r"^[A-Za-z][\w '’&/-]{2,}:")

# A pull-quote attribution, set as display type and therefore arriving in a
# heading role: '— Honor Mercer, bemoaning her fate as a childe of Mark
# Decker'. It names the speaker but is not the heading of anything, and it was
# naming 10 stat blocks in the Chicago books.
ATTRIBUTION_RE = re.compile(r"^\s*[—–-]\s*\w")

# How far back a heading may reach to name a block. Without a bound the nearest
# heading at *any* distance wins. Chicago by Night's Oblivion appendix sets its
# power names in a style that reads as body text, so no heading intervenes at
# all, and all ten powers took the name of the last thing that was one: the
# loresheet titled 'WAUNEKA' on p.287, six pages earlier. This is the same
# failure the cross-reference resolver had -- an unbounded fallback reports a
# match for everything and therefore measures nothing.
#
# Four is measured, not chosen. Chicago's NPC entries print the name, then a
# multi-page write-up, then the rest of the sheet, so a real name is often
# pages away: 78% of blocks are named from their own page, 97.5% within two
# pages, and the furthest genuine case is Kevin Jackson at four (Chicago by
# Night p.209-213). Setting it to one cost 87 correctly-named blocks.
NAME_PAGE_REACH = 4

# How many fallbacks to remember, for the shared-name demotion below.
MAX_NAME_CANDIDATES = 4

# Pages a name-shaped line may appear on before it is furniture rather than a
# name. Three, to match the profiler's own repeat test; a stat block name is
# printed once, and the two-page allowance covers a heading that straddles a
# spread.
NAME_REPEAT_LIMIT = 3


def name_candidates(stack: list[tuple[str, str, int]], page: int) -> list[str]:
    """Names a block might take, nearest first, within reach of `page`."""
    out: list[str] = []
    for text, _role, pg in reversed(stack):
        if page - pg > NAME_PAGE_REACH:
            break
        t = text.strip()
        if SECTION_MARKER_RE.match(t) or ATTRIBUTION_RE.match(t):
            continue
        if t and t not in out:
            out.append(t)
            if len(out) >= MAX_NAME_CANDIDATES:
                break
    return out


_NAME_SMALL = {"of", "the", "and", "a", "an", "in", "to", "for", "with", "or"}


def namelike(it: V.Item, body_family: str) -> bool:
    """True for a block name that arrived as body text rather than a heading.

    Some books set stat block names in a secondary family with no bold and no
    accent colour -- Chicago by Night's Oblivion powers, Gehenna War's rituals
    -- and style alone cannot tell that from prose, so `role()` calls it body.
    Position and family together can: it is a short, capitalised line in a
    family the body text does not use, sitting immediately before the block.

    The family test is what keeps running heads out, since those are set in the
    same secondary families. 'ready made characters' and 'chapter five
    Coteries' are lowercase, and a name is not.
    """
    if it.role not in ("body", "italic") or not it.family or it.family == body_family:
        return False
    t = it.text.strip()
    if not (3 <= len(t) <= 60) or LEVEL_RE.match(t):
        return False
    if t.endswith((".", "!", "?", ",", ";")):
        return False
    # A colon anywhere makes it a divider or a field label, not a name: the
    # Chicago books head each part of a write-up with 'Mortal Days: The Hand
    # of the Lord', which is mixed case and so slips past SECTION_MARKER_RE.
    if ":" in t:
        return False
    words = t.split()
    letters = [c for c in t if c.isalpha()]
    if len(letters) < 3 or len(words) > 6:
        return False
    # A name does not end on a preposition. Blood Sigils' glossary produced
    # 'Short for', which passed every other test here.
    if words[-1].lower() in _DANGLING:
        return False
    caps = sum(1 for c in letters if c.isupper())
    if caps / len(letters) >= 0.6:
        return True
    return all(w[:1].isupper() or w.lower() in _NAME_SMALL for w in words)


_ALL_LABEL_RE = re.compile(
    r"^(" + "|".join(re.escape(k) for k in sorted(ALL_FIELDS, key=len, reverse=True))
    + r")\s*:\s",
    re.I,
)


def norm_key(raw: str) -> str:
    return re.sub(r"\s+", " ", raw.strip().lower())


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ---------------------------------------------------------------- extraction


def statblocks(doc: fitz.Document, prof: V.BookProfile, book_title: str) -> tuple[list[dict], dict]:
    items = V.merge_headings(list(V.iter_items(doc, prof, 1, len(doc) + 1)), prof.real_compounds)
    # Sidebar titles name their sidebar's stat block, so they count as headings
    # here; what matters is that they no longer split main-flow blocks.
    body_family = V.font_family(prof.body[0])
    items = V.mark_asides(items, body_family)

    chapter = None
    section = None
    level = None
    headings: list[tuple[str, str, int]] = []   # recent (text, role, page)
    clusters: list[dict] = []

    cur: dict | None = None
    gap = 0

    def close():
        nonlocal cur, gap
        if cur and len(cur["fields"]) >= MIN_FIELDS:
            clusters.append(cur)
        cur, gap = None, 0

    # Running heads are set in the same secondary families as these names, so
    # `namelike` alone let 'CHICAGO BY NIGHT' name three Oblivion powers. What
    # separates them is what separates any furniture from any heading: a name
    # appears once, a running head appears on page after page. This is the
    # profiler's own chrome test, applied to the one style class it cannot see
    # -- text that the profiler classified as body.
    seen_on: dict[str, set[int]] = {}
    for it in items:
        if namelike(it, body_family):
            seen_on.setdefault(it.text.strip(), set()).add(it.printed_page)
    chrome = {t for t, pages in seen_on.items() if len(pages) >= NAME_REPEAT_LIMIT}

    for it in items:
        role, text = it.role, it.text
        if role == "body" and _ALL_LABEL_RE.match(text):
            role = "label"

        if role == "aside":
            role = "body"
        if role in ("h_chapter", "h_section", "h_runin", "aside_title"):
            close()
            m = LEVEL_RE.match(text)
            if m:
                level = int(m.group(1))
            else:
                if role == "h_chapter":
                    chapter, section, level = text, None, None
                elif role == "h_section":
                    section, level = text, None
                headings.append((text, role, it.printed_page))
                del headings[:-8]   # only the local neighbourhood can name a block
            continue

        if role == "label":
            key, _, val = text.partition(":")
            k = norm_key(key)
            if k not in ALL_FIELDS:
                # unknown colon-led line: tolerate inside a block, else ignore
                if cur:
                    gap += 1
                    if gap > MAX_GAP:
                        close()
                continue
            if cur is None:
                cands = name_candidates(headings, it.printed_page)
                cur = {
                    "name": cands[0] if cands else None,
                    "candidates": cands,
                    "chapter": chapter,
                    "section": section,
                    "level": level,
                    "printed_page": it.printed_page,
                    "pdf_page": it.pdf_page,
                    "fields": {},
                    "order": [],
                    "last": None,
                }
            fld = ALL_FIELDS[k]
            v = val.strip()
            cur["fields"][fld] = f"{cur['fields'][fld]} {v}".strip() if fld in cur["fields"] else v
            cur["order"].append(k)
            cur["last"] = fld
            gap = 0
            continue

        # body / italic
        #
        # Continuation is tested first, and the order is load-bearing. V5
        # italicises book titles inside running text, so Blood Sigils'
        # `Equipment: Dogeared copied fragments of` / *The Book of Nod* /
        # `, preserved Kindred heart, ritual knife` arrives as three items --
        # and the middle one satisfies every test in `namelike`. Claiming it as
        # a name lost the rest of the field and closed the block on top of a
        # dangling 'of'. A value that is still obviously mid-phrase outranks any
        # guess about what the item might otherwise be.
        open_value = (cur["fields"][cur["last"]]
                      if cur is not None and cur["last"] is not None
                      and cur["last"] in cur["fields"] else None)
        continuing = open_value is not None and continues(cur["last"], open_value, text)

        if (not (open_value is not None and dangles(open_value, text))
                and namelike(it, body_family) and text.strip() not in chrome):
            # A name in body clothing: it neither continues the open block's
            # last field nor belongs to it, so close and record it as the next
            # block's candidate.
            close()
            headings.append((text, "namelike", it.printed_page))
            del headings[:-8]
            continue

        if cur is not None:
            # Continuation of the previous field, which may have wrapped across
            # a column break. Test for the key's presence, not truthiness: a
            # label whose value starts on the next line arrives as an empty
            # string, and `if value` would drop the continuation entirely.
            if continuing:
                cur["fields"][cur["last"]] = V.join_lines(
                    [cur["fields"][cur["last"]], text], prof.real_compounds
                ).strip()
            gap += 1
            if gap > MAX_GAP:
                close()
        continue

    close()
    clusters = _merge_split_sheets(clusters, prof)
    _settle_names(clusters)
    _drop_name_sections(clusters)

    # ---------------- classify, score and shape ----------------
    records: list[dict] = []
    for c in clusters:
        pw = sum(1 for k in c["order"] if k in POWER_FIELDS)
        np_ = sum(1 for k in c["order"] if k in NPC_FIELDS)
        outcome = sum(1 for k in c["order"] if ALL_FIELDS.get(k) in
                      ("rewards", "consequences", "additional_rolls", "extras"))
        if outcome and outcome >= max(pw - outcome, np_):
            kind = "outcome_table"
        elif np_ > pw:
            kind = "npc"
        else:
            kind = "power"

        name = (c["name"] or "").strip()
        problems = name_problems(name)
        empty = sum(1 for v in c["fields"].values() if not str(v).strip())
        if c["fields"] and empty / len(c["fields"]) > 0.4:
            problems.append(f"{empty}/{len(c['fields'])} fields empty")
        gone = missing_attributes(str(c["fields"].get("attributes", "")))
        if gone:
            problems.append("attributes line incomplete, missing " + ", ".join(gone))

        rec = {
            "id": f"{slug(book_title)}.{kind}.{slug(name) or 'unnamed'}.p{c['printed_page']}",
            "book": book_title,
            "kind": kind,
            "name": V.title_case(name) if name.islower() else name,
            "chapter": c["chapter"],
            "section": c["section"],
            "level": c["level"],
            "printed_page": c["printed_page"],
            "pdf_page": c["pdf_page"],
            "fields": c["fields"],
            "field_count": len(c["fields"]),
            "needs_review": bool(problems),
            "review_reasons": problems,
        }
        records.append(rec)

    name_counts = Counter(r["name"] for r in records if r["name"])
    for r in records:
        if not r["name"]:
            continue
        n = name_counts.get(r["name"], 0)
        if n > 2:
            r["review_reasons"].append(f"name shared by {n} blocks; likely not its own")
            r["needs_review"] = True

    stats = {
        "items": len(items),
        "clusters": len(clusters),
        "kinds": dict(Counter(r["kind"] for r in records)),
        "unnamed": sum(1 for r in records if not r["name"]),
        "needs_review": sum(1 for r in records if r["needs_review"]),
        "clean": sum(1 for r in records if not r["needs_review"]),
    }
    return records, stats


def _settle_names(clusters: list[dict]) -> None:
    """Give up a name that several blocks share in favour of the next candidate.

    A real name identifies one thing, so a name held by more than two blocks is
    known to be the wrong one -- a running head, a chapter title, a section
    divider. The existing check already said so; it just said it at the end,
    as a reason for quarantine. But the right name is usually still on the
    stack, one place further down, because the generic heading was simply
    nearer. Demoting and recounting recovers those blocks instead of discarding
    them, and anything with no candidate left is still reported unnamed.

    Recount after each pass: demotions can themselves collide, and a name that
    was unique only because two blocks were mislabelled must be re-judged.
    """
    for _ in range(MAX_NAME_CANDIDATES):
        counts = Counter(c["name"] for c in clusters if c["name"])
        moved = False
        for c in clusters:
            if not c["name"] or counts.get(c["name"], 0) <= 2:
                continue
            rest = [x for x in c["candidates"] if x != c["name"]]
            c["name"] = rest[0] if rest else None
            c["candidates"] = rest
            moved = True
        if not moved:
            return


def _drop_name_sections(clusters: list[dict]) -> None:
    """Clear a `section` breadcrumb that is really another block's name.

    The Chicago books set NPC names as h_section, so the section trail latches
    onto a character and then labels everything after it: 'FELICIA PAGE' was
    given as the section of 14 later blocks, one of them 27 pages away, and
    'WAUNEKA' as the section of the Oblivion powers. A breadcrumb that
    confidently names the wrong character is the plausible-but-wrong answer
    this project exists to avoid, and it is served on every result.

    Unlike naming, distance is the wrong test here -- a real section legitimately
    spans a dozen pages ('Ready-Made Characters' covers p.238-250). What
    separates them is what the string *is*: if some block in the book is called
    that, it is a name, not a section.
    """
    names = {c["name"] for c in clusters if c["name"]}
    for c in clusters:
        if c["section"] and c["section"] in names:
            c["section"] = None


def _merge_split_sheets(clusters: list[dict], prof: V.BookProfile) -> list[dict]:
    """Rejoin an NPC sheet that was cut in two by a column break.

    A character sheet lists each field once, so two adjacent clusters on the
    same page whose recognised fields do not overlap are one sheet that got
    split -- not two characters. Overlapping fields mean two real sheets, and
    those are left alone. The surviving name is the first non-empty one, since
    the sheet's heading precedes its fields.
    """
    out: list[dict] = []
    for c in clusters:
        prev = out[-1] if out else None
        if (
            prev
            and prev["printed_page"] == c["printed_page"]
            and not (set(prev["fields"]) & set(c["fields"]))
            and sum(1 for k in prev["order"] if k in NPC_FIELDS) >= 1
            and sum(1 for k in c["order"] if k in NPC_FIELDS) >= 1
        ):
            prev["fields"].update(c["fields"])
            prev["order"].extend(c["order"])
            prev["last"] = c["last"]
            continue
        out.append(c)
    return out


# A heading that named a stat block should look like a title. These checks
# quarantine records whose name was picked up from body text or table data
# instead, so that bad records are visible rather than silently wrong.
_SENTENCE_END = re.compile(r"[.!?]\s*$")
_LOOKS_LIKE_DATA = re.compile(r"\b\d+\s*,|\b(Health|Willpower)\s+\d", re.I)


# There was a `truncated()` check here that flagged a field value whose last
# word looked like a stump left at a column break. It is gone, and the reason
# is worth keeping: across 679 blocks it fired 17 times and was wrong 17 times.
# It tested the tail against *English* word frequency, and V5's vocabulary is
# proper nouns that English does not contain -- `Sire: Lodin`, `Clan: Banu
# Haqim`, `Sire: Adahy`, `Convictions: Always turn the other cheek`. All were
# checked against the printed page and all were complete. Rebuilding the test
# on the book's own vocabulary instead did not save it: it then flagged 19,
# still with no true positive, because `Duration: N/A` and `Sire: Jezebel
# Locke` are indistinguishable from a stump by any property of the string.
#
# A check that has never once been right is not a quality gate -- it is a
# filter removing good records from the index, which is what quarantine means
# here. Genuine cuts are handled where they occur rather than guessed at
# afterwards: `continues()` above keeps a wrapped value attached, and
# `missing_attributes()` below tests a field against what it must contain.


# The nine V5 Attributes, in printed order. An `Attributes:` line names all of
# them or it is not an attribute line.
ATTRIBUTES = ("strength", "dexterity", "stamina", "charisma", "manipulation",
              "composure", "intelligence", "wits", "resolve")


def missing_attributes(value: str) -> list[str]:
    """Which of the nine Attributes an attribute line fails to name.

    Unlike the mid-word test this check has a fixed expectation to fail against,
    which is why it earns its place: it found LIANNE MILLER (Chicago Folios
    p.103), whose Mental Attributes were dropped outright because the line they
    sat on was read as a heading. That block was passing every other check.

    Values that name only two or three Attributes are not sheets at all -- they
    are advice ('Charisma and Manipulation' for an archetype), so the check
    only applies once a value looks like a real spread.
    """
    named = [a for a in ATTRIBUTES if re.search(a, value, re.I)]
    return [] if len(named) < 5 else [a for a in ATTRIBUTES if a not in named]


def name_problems(name: str) -> list[str]:
    out: list[str] = []
    if not name:
        out.append("no name found")
        return out
    if len(name) > 60:
        out.append("name too long to be a heading")
    if _SENTENCE_END.search(name):
        out.append("name ends like a sentence")
    if _LOOKS_LIKE_DATA.search(name):
        out.append("name looks like stat data")
    if name[:1].isdigit():
        out.append("name starts with a digit")
    return out


def run(pdf_dir: str, books: list[str], out_dir: str) -> int:
    os.makedirs(out_dir, exist_ok=True)
    summary = []
    for bk in books:
        path = os.path.join(pdf_dir, bk)
        if not os.path.exists(path):
            print(f"  skip (not found): {bk}", file=sys.stderr)
            continue
        doc = fitz.open(path)
        title = re.sub(r"\s*-\s*V5E\.pdf$", "", bk)
        title = re.sub(r"^(SOURCE|CORE|STORY)\s*-\s*", "", title)
        prof = V.profile_book(doc)
        recs, stats = statblocks(doc, prof, title)

        name = slug(title)
        with open(os.path.join(out_dir, f"{name}.statblocks.json"), "w", encoding="utf-8") as fh:
            json.dump(recs, fh, indent=2, ensure_ascii=False)

        fieldc = Counter()
        for r in recs:
            fieldc.update(r["fields"].keys())
        summary.append({
            "book": title, "pages": len(doc), "body": f"{prof.body[0]} {prof.body[1]}pt",
            "offset": prof.page_offset, **stats, "top_fields": fieldc.most_common(8),
        })
        print(f"{title[:34]:36} pages={len(doc):4} blocks={len(recs):4} "
              f"clean={stats['clean']:4} review={stats['needs_review']:4} {stats['kinds']}")
        doc.close()

    lines = ["# Generic stat block extraction", "",
             "Label-cluster detection applied across books with no per-book code.", "",
             "| Book | Pages | Blocks | Clean | Needs review | Kinds | Body style | Offset |",
             "|---|---|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(f"| {s['book']} | {s['pages']} | {s['clusters']} | {s['clean']} | "
                     f"{s['needs_review']} | {s['kinds']} | {s['body']} | {s['offset']} |")
    lines += ["", "## Most common fields per book", ""]
    for s in summary:
        lines.append(f"- **{s['book']}**: " + ", ".join(f"`{k}`×{v}" for k, v in s["top_fields"]))
    with open(os.path.join(out_dir, "statblocks_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return 0


# Every book that has ever yielded a stat block, plus the two that correctly
# yield none. The default was the original four mechanics books, which meant
# the documented `python3 extract_statblocks.py` silently rebuilt a third of
# the records and left the other seven books' files stale -- and the report it
# wrote covered whichever set was passed last. A default that does not
# reproduce the committed numbers is a trap.
DEFAULT_BOOKS = [
    "SOURCE - Player's Guide - V5E.pdf",
    "SOURCE - Blood Sigils - V5E.pdf",
    "SOURCE - Cults of the Blood Gods - V5E.pdf",
    "SOURCE - VtM Companion - V5E.pdf",
    "SOURCE - Chicago by Night - V5E.pdf",
    "SOURCE - Camarilla - V5E.pdf",
    "SOURCE - Anarch - V5E.pdf",
    "SOURCE - Chicago Supplement - Let the Streets Run Red - V5E.pdf",
    "SOURCE - Chicago Supplement - The Chicago Folios - V5E.pdf",
    "SOURCE - Gehenna War, the - V5E.pdf",
    "SOURCE - Blood-Stained Love - V5E.pdf",
    # Added 2026-08-12 with the two recovered books that extract cleanly.
    # Whether they yield stat blocks at all is a result, not an assumption --
    # the list already carries two books that correctly yield none. Boston by
    # Night is excluded for the reason recorded in chunk_book.py: it keeps only
    # 60% of its text layer.
    "SOURCE - Fall of London - V5E.pdf",
    "SOURCE - In Memoriam - V5E.pdf",
]


def main(argv: list[str]) -> int:
    # Windows defaults this process's stdout to the ANSI code page, so an em
    # dash goes out as cp1252 0x97 and any UTF-8 consumer -- terminal, pipe,
    # editor -- renders it as a replacement character. The text here is full of
    # em dashes, bullets and curly quotes because the books are, so say UTF-8
    # explicitly rather than letting the locale decide.
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    here = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(here), "pdfs", "V5E - All Official Assets"
    )
    books = argv[1:] or DEFAULT_BOOKS
    return run(pdf_dir, books, os.path.join(here, "out"))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
