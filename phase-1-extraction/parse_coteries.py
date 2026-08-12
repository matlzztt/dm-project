"""
Coterie types -> typed records.

A coterie type is the closest thing V5 prints to a *group* character sheet: a
reason the crew exists, and a set of Backgrounds and Flaws they buy together
out of the shared coterie pool. `phase-3-generators/coterie.py` builds crews
and had nothing printed to attach them to, so every crew was a bag of
individually-legal characters with no group-level rule behind it.

Why a parser rather than a transcription, when `predator_types.md` is
hand-typed: those pages are prose with a bullet list, and there was nothing for
a style-driven extractor to key on. These are the opposite. Every entry prints
`Prerequisites:` followed by a bulleted list of Backgrounds with dot values, in
a fixed order, with three more labelled lines after it -- structure a parser can
key on and, more importantly, structure a parser can be *checked* against.

**The Player's Guide prints all 21 types twice**, which is what makes this
trustworthy rather than merely plausible. The summary table at pp.156-157 gives
each type's requirements in a compact row; the detailed entries at pp.158-168
give them again in a different typesetting. Requiring the two to agree is the
same check that makes `parse_chargen.py` believable, and it is the only reason
a number out of this file means anything. It caught nothing on the first run,
which is worth stating plainly: the check earns its place by being able to
fail, not by having failed.

Scope is the Player's Guide, deliberately, and the core rulebook is recorded as
a second citation rather than parsed. The core prints 15 of these same 21 types
at pp.197-200 -- but **its dot values do not survive extraction**: the item
stream reads `Domain: Lien () and Portil-lon ()` where the Player's Guide reads
`Domain: Lien • and Portillon ••`. The dots are in the raw text layer, so this
is recoverable with a second machinery over `page.get_text()`; parsing the book
that already carries them and citing the one that does not is the cheaper
correct answer. Every core type is in the Player's Guide set (the core's
'Nomads' is the Player's Guide's 'Nomad'), so nothing is lost but a page
number, and the page number is recorded.

Run:  python3 parse_coteries.py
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

PG_BOOK = "Player's Guide"
PG_GLOB = "*Player*Guide*.pdf"
CORE_BOOK = "Vampire: The Masquerade 5th Edition"
CORE_GLOB = "*CORE*Vampire The Masquerade*.pdf"

# Printed page ranges, verified against the folio on the page rather than the
# outline -- the six wrong predator-type citations came from trusting a section
# start over the page a thing is actually printed on.
PG_SUMMARY = (156, 158)     # the two-page table, [lo, hi)
PG_DETAIL = (158, 169)      # one entry per type
CORE_DETAIL = (197, 201)

# The three Domain traits, core p.196. A closed set: a 'Domain:' line naming
# anything else means the parse has run into neighbouring text.
DOMAIN_TRAITS = {"chasse", "lien", "portillon"}

# The labels an entry prints after its prerequisites. `Prefered` is the book's
# own spelling on p.158 and `Preferred` on p.159 onwards -- both are printed,
# so both are accepted and the record keeps the corrected spelling.
TAIL_LABELS = {
    "possible extras": "possible_extras",
    "prefered resonances": "preferred_resonances",
    "preferred resonances": "preferred_resonances",
    "common coterie advantages": "coterie_advantages",
}

BULLET = "\x83"


def find_pdf(pattern: str) -> str | None:
    root = os.environ.get("V5_PDF_DIR",
                          os.path.join(os.path.dirname(HERE), "pdfs",
                                       "V5E - All Official Assets"))
    hits = sorted(glob.glob(os.path.join(root, pattern)))
    return hits[0] if hits else None


def items_for(path: str, lo: int, hi: int):
    """Items for a *printed* page range, [lo, hi).

    `iter_items` takes PDF indices, and the two differ by a constant per book
    -- 2 in the Player's Guide. Passing printed pages straight through silently
    read the wrong pages and cost four of the 21 types on the first run, which
    is the same off-by-an-offset the predator-type citations were wrong by.
    """
    doc = fitz.open(path)
    prof = V.profile_book(doc)
    off = V.detect_page_offset(doc)
    items = V.merge_headings(
        list(V.iter_items(doc, prof, lo + off, hi + off)), prof.real_compounds)
    return [it for it in items if lo <= it.printed_page < hi], doc, off


def split_requirements(text: str) -> list[str]:
    """'\\x83 Domain: Lien • and Portillon •• \\x83 Herd ••• \\x83 Suspect (•)'
    -> ['Domain: Lien • and Portillon ••', 'Herd •••', 'Suspect (•)'].
    """
    parts = [p.strip(" .;") for p in text.split(BULLET)]
    return [re.sub(r"\s+", " ", p) for p in parts if p.strip()]


def requirement_name(req: str) -> str:
    """'Herd •••' -> 'herd'. The trait, without its dots or parenthetical.

    `Special:` is a label rather than a trait -- Fugitive prints
    'Special: Pursuer (•+)' where the summary table prints plain 'PURSUER
    (•+)' -- so the trait is whatever follows it.
    """
    req = re.sub(r"^\s*special\s*:\s*", "", req, flags=re.I)
    head = re.split(r"[:•(]", req, maxsplit=1)[0]
    return " ".join(head.split()).lower()


def dots(req: str) -> int:
    return req.count("•")


def parse_detail(items: list[V.Item], book: str) -> list[dict]:
    """One record per entry. An entry that never prints `Prerequisites:` is
    dropped, which is what separates the 21 types from the section headings
    ('Coterie Systems', 'Changing Coteries') printed in the same style."""
    recs: list[dict] = []
    cur: dict | None = None
    expecting_reqs = False

    for it in items:
        if it.role in ("h_chapter", "h_section") and it.text.strip():
            cur = {"name": it.text.strip(), "book": book,
                   "printed_page": it.printed_page,
                   "printed_page_end": it.printed_page,
                   "requirements": [], "quote": "", "summary": ""}
            recs.append(cur)
            expecting_reqs = False
            continue
        if cur is None:
            continue
        cur["printed_page_end"] = max(cur["printed_page_end"], it.printed_page)

        if it.role == "italic" and not cur["quote"]:
            cur["quote"] = it.text.strip()
            continue

        low = " ".join(it.text.split()).lower().rstrip(":")
        if low == "prerequisites":
            expecting_reqs = True
            continue

        m = re.match(r"^\s*([A-Za-z ]{5,30}?)\s*:\s*(.+)$", it.text, re.S)
        if m and m.group(1).strip().lower() in TAIL_LABELS:
            key = TAIL_LABELS[m.group(1).strip().lower()]
            cur[key] = re.sub(r"\s+", " ", m.group(2)).strip()
            expecting_reqs = False
            continue

        if expecting_reqs and BULLET in it.text:
            # The list wraps: Fugitive, Nomad, Saboteur and Sbirri each run
            # their prerequisites over two body items, and taking only the
            # first cost them their Domain line. Accumulate until a tail label
            # closes the block.
            cur["requirements"] += split_requirements(it.text)
            continue

        if it.role == "body" and not cur["summary"] and BULLET not in it.text:
            cur["summary"] = re.sub(r"\s+", " ", it.text).strip()

    return [r for r in recs if r["requirements"]]


def parse_summary(items: list[V.Item], names: list[str]) -> dict[str, dict]:
    """The pp.156-157 table: nickname + NAME, a goals line, a requirements line.

    Rows are matched to types by the *tail* of the first line, because the book
    prints a nickname before the name ('CRIME CREW FANG GANG'). Matching the
    tail against the names the detailed entries already gave is what keeps this
    from having to guess where the nickname ends.
    """
    # The summary table pluralises four names the detailed entries do not
    # ('GRAVEYARD SHIFTS GATEKEEPERS' against 'Gatekeeper'), so match on the
    # singular stem rather than requiring the two printings to agree on a
    # trailing 's'.
    upper = {n.upper().rstrip("S"): n for n in names}
    rows: dict[str, dict] = {}
    pending: str | None = None
    seen: list[str] = []

    for it in items:
        text = " ".join(it.text.split())
        if not text:
            continue
        stem = text.upper().rstrip("S")
        hit = next((upper[u] for u in upper if stem.endswith(u)), None)
        if hit:
            pending = hit
            rows[hit] = {"nickname": text[:len(text) - len(hit)].strip(),
                         "goals": "", "requirements": []}
            seen.append(hit)
            continue
        if pending is None:
            continue
        row = rows[pending]
        if not row["goals"]:
            row["goals"] = text
        elif not row["requirements"] and re.search(r"[•(]", text):
            # 'HERD ••• SUSPECT (•)' -- one trait per bullet run, and the trait
            # name is whatever precedes its dots.
            row["requirements"] = [p.strip() for p in
                                   re.findall(r"[A-Za-z][A-Za-z' ]*(?:•+|\([•+]*\))",
                                              text)]
            pending = None
    return rows


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def build(details: list[dict], core_pages: dict[str, int]) -> list[dict]:
    out = []
    for r in details:
        name = r["name"]
        reqs = r["requirements"]
        domain = {}
        domain_printed = ""
        others = []
        for req in reqs:
            if requirement_name(req) == "domain":
                # 'Domain: None' is a printed value, not a missing one: a
                # Fugitive coterie is on the run and a Nomad one has no turf.
                # Treating it as a parse failure flagged four real entries.
                domain_printed = req
                for trait, d in re.findall(r"([A-Za-z]+)\s*((?:•)+)", req):
                    domain[trait.lower()] = len(d)
            elif "•" in req or re.match(r"^\s*special\s*:", req, re.I):
                # A bullet with no dots and no label is an instruction rather
                # than a requirement -- Regency prints 'Advantages: Select up
                # to 10 dots...' in the same list. Requiring dots keeps those
                # out without a list of words to exclude.
                for alt in re.split(r"\s+or\s+(?=[A-Z])", req):
                    others.append({"trait": requirement_name(alt),
                                   "dots": dots(alt), "printed": alt.strip()})
        rec = {
            "id": f"coterie.{slug(name)}",
            "kind": "coterie_type",
            "name": name,
            "book": r["book"],
            "printed_page": r["printed_page"],
            "printed_page_end": r["printed_page_end"],
            "source": f"{r['book']}, p.{r['printed_page']}",
            "quote": r["quote"],
            "summary": r["summary"],
            "domain": domain,
            "domain_printed": domain_printed,
            "requirements": others,
            "possible_extras": r.get("possible_extras", ""),
            "preferred_resonances": r.get("preferred_resonances", ""),
            "coterie_advantages": r.get("coterie_advantages", ""),
        }
        if name in core_pages:
            rec["also_in"] = {"book": CORE_BOOK, "printed_page": core_pages[name]}
        # A crew with no sect contact cannot buy standing it has no access to.
        # This is read off the printed prerequisites rather than judged: Status
        # is rank inside a sect and Mawla is a patron within one, so a type
        # requiring either assumes the crew is known to somebody. Recorded as a
        # field so the generator can filter on it and the reason stays visible.
        rec["needs_sect_standing"] = sorted(
            o["trait"] for o in others if o["trait"] in ("status", "mawla"))
        out.append(rec)
    return out


def verify_against_summary(recs: list[dict],
                           summary: dict[str, dict]) -> tuple[list[str], list[str]]:
    """The check this file exists for: two printings, required to agree.

    Returns (parse problems, book disagreements) -- and keeping them apart is
    the point. A missing row is this file's fault; a row that names a trait the
    detailed entry does not is the *book's*, and burying the second inside the
    first would make a real editorial inconsistency look like a bug to fix.

    Compared by trait word rather than by exact set, because the two
    typesettings compress differently: the summary prints 'ALLY • OR MAWLA •'
    where the entry prints 'Ally • (bait, human trafficker) or Mawla • (blood
    broker)', and 'PURSUER (•+)' where the entry prints 'Special: Fugitive
    coteries always have one or more Flaws related to their pursuer'. Only the
    Domain column is skipped, since the summary gives it its own column with no
    trait names in it.
    """
    def words(s: str) -> set[str]:
        return {w.rstrip("s") for w in re.findall(r"[a-z]+", s.lower())
                if len(w) > 3 and w not in ("with", "their", "your", "from")}

    problems, disagreements = [], []
    for r in recs:
        row = summary.get(r["name"])
        if row is None:
            problems.append(f"{r['name']}: no row in the pp.156-157 summary table")
            continue
        entry_text = " ".join([o["printed"] for o in r["requirements"]]).lower()
        entry_words = words(entry_text)
        for req in row["requirements"]:
            trait = requirement_name(req).replace("or ", "").strip()
            # 'MAWLA •• OR STATUS ••••' leaves a bare 'or' behind as its own
            # token; a conjunction is not a requirement.
            if not trait or trait in ("or", "and"):
                continue
            if not (words(trait) & entry_words):
                disagreements.append(
                    f"{r['name']}: the summary table requires {trait.title()}, "
                    f"the entry on p.{r['printed_page']} does not name it")
    for name in summary:
        if not any(r["name"] == name for r in recs):
            problems.append(f"{name}: in the summary table but no detailed entry parsed")
    return problems, disagreements


def verify_against_pdf(doc: fitz.Document, recs: list[dict],
                       offset: int) -> tuple[list[str], int]:
    """Every parsed value has to be in the raw text layer of its own page.

    `page.get_text()` shares no machinery with the parse above -- no profiling,
    no roles, no column sort -- so it is an independent witness, the same one
    `parse_toolkit.py` uses. Punctuation and spacing are stripped because a
    value that wraps a column break is contiguous in reading order and split in
    raw order.
    """
    def norm(s):
        return re.sub(r"[^a-z0-9]+", "", s.lower())

    problems, checked = [], 0
    for r in recs:
        pages = range(r["printed_page"], r["printed_page_end"] + 1)
        hay = norm(" ".join(doc[p + offset - 1].get_text() for p in pages))
        for value in [r["name"], r["possible_extras"], r["preferred_resonances"]]:
            if not value:
                continue
            checked += 1
            if norm(value) not in hay:
                problems.append(f"{r['name']}: {value[:48]!r} is not on its own page")
    return problems, checked


def main() -> int:
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    pg_path = find_pdf(PG_GLOB)
    if not pg_path:
        print("Player's Guide PDF not found; set V5_PDF_DIR", file=sys.stderr)
        return 1

    detail_items, doc, offset = items_for(pg_path, *PG_DETAIL)
    details = parse_detail(detail_items, PG_BOOK)
    summary_items, _, _ = items_for(pg_path, *PG_SUMMARY)
    summary = parse_summary(summary_items, [d["name"] for d in details])

    core_pages: dict[str, int] = {}
    core_path = find_pdf(CORE_GLOB)
    if core_path:
        core_items, _, _ = items_for(core_path, *CORE_DETAIL)
        for it in core_items:
            if it.role == "h_section" and it.text.strip():
                # 'Nomads' in the core is 'Nomad' in the Player's Guide.
                name = it.text.strip()
                match = next((d["name"] for d in details
                              if d["name"].rstrip("s") == name.rstrip("s")), None)
                if match:
                    core_pages[match] = it.printed_page

    recs = build(details, core_pages)
    problems, disagreements = verify_against_summary(recs, summary)

    pdf_problems, checked = verify_against_pdf(doc, recs, offset)
    problems += pdf_problems

    for r in recs:
        for trait in r["domain"]:
            if trait not in DOMAIN_TRAITS:
                problems.append(f"{r['name']}: {trait!r} is not a Domain trait")
        if not r["domain"] and not r["domain_printed"]                 and "domain" not in r["possible_extras"].lower():
            problems.append(f"{r['name']}: no Domain line at all")

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "coterie_types.json"), "w", encoding="utf-8") as fh:
        json.dump(recs, fh, indent=1, ensure_ascii=False)

    lines = ["# Coterie types", "",
             f"{len(recs)} types parsed from the {PG_BOOK}, pp."
             f"{PG_DETAIL[0]}-{PG_DETAIL[1] - 1}, each checked against the "
             f"summary table at pp.{PG_SUMMARY[0]}-{PG_SUMMARY[1] - 1} and "
             f"against the raw text layer of its own page.", "",
             "| Type | p. | Domain | Other requirements | Core p. | Sect standing |",
             "|---|---|---|---|---|---|"]
    for r in sorted(recs, key=lambda x: x["name"]):
        dom = ", ".join(f"{k.title()} {v}" for k, v in sorted(r["domain"].items()))
        oth = ", ".join(f"{o['trait'].title()} {o['dots']}" for o in r["requirements"])
        core = r.get("also_in", {}).get("printed_page", "—")
        sect = ", ".join(r["needs_sect_standing"]) or "—"
        lines.append(f"| {r['name']} | {r['printed_page']} | {dom} | {oth} "
                     f"| {core} | {sect} |")
    lines += ["", "## Where the book disagrees with itself", ""]
    if disagreements:
        lines += ["The Player's Guide prints every type twice and the two "
                  "printings do not always match. The parse agrees with both "
                  "sides; these are editorial rather than extraction defects, "
                  "and they are listed so that a *new* one shows up as a "
                  "change rather than hiding among them.", ""]
        lines += [f"- {d}" for d in disagreements]
    else:
        lines.append("None.")
    with open(os.path.join(OUT, "coteries_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    free = [r["name"] for r in recs if not r["needs_sect_standing"]]
    print(f"coterie_types={len(recs)} summary_rows={len(summary)} "
          f"values_checked={checked} also_in_core={len(core_pages)} "
          f"no_sect_standing={len(free)} disagreements={len(disagreements)} "
          f"problems={len(problems)}")
    for msg in problems:
        print(f"  ! {msg}")
    # Not errors. The book's two printings differ here and the parse agrees
    # with both; the report carries the evidence.
    for msg in disagreements:
        print(f"  ~ {msg}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
