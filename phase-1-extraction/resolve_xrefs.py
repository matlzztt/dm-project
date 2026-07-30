"""
Resolve '(see p. N)' page references into links between extracted records.

V5 books cross-reference constantly, both internally ('see Blood Potency,
p. 215') and across titles ('Vampire: The Masquerade, p. 298'). Those pointers
carry real retrieval value: a query about a Discipline power should be able to
pull in the rule it depends on. Unresolved, they are dead text.

Two things make this tractable:
  * every record already carries its printed page, and
  * the printed-to-PDF page offset is constant per book and already detected.

Outputs (to ./out/):
  xrefs.json          every reference found, resolved or not, with its target
  <book>.linked.json  records with an `xrefs` array attached
  xrefs_report.md     resolution rate and the unresolved remainder

Run:  python3 resolve_xrefs.py
"""

from __future__ import annotations

import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

CORE = "core"

# How many pages after its start a record may still be running. Records store
# only their first page, so this bounds the "still on that page" inference.
SPAN_TOLERANCE = 2

# How a book refers to itself and to the others. Keys are the slugs used by
# the extraction outputs.
BOOK_ALIASES = {
    # 'the masquerade' alone is listed so that the fragment left behind by
    # '(Vampire: The Masquerade, p. 298)' is recognised as part of a title and
    # not mistaken for a topic to match on.
    CORE: [r"vampire:?\s*the\s+masquerade", r"\bthe\s+masquerade\b", r"\bmasquerade\b",
           r"\bv5\b", r"\bcore\s*book\b", r"\bcorebook\b"],
    "player-s-guide": [r"player'?s?\s+guide"],
    "blood-sigils": [r"blood\s+sigils"],
    "cults-of-the-blood-gods": [r"cults\s+of\s+the\s+blood\s+gods"],
    "vtm-companion": [r"\bcompanion\b"],
}
ALIAS_RE = {
    slug: re.compile("|".join(p for p in pats), re.I) for slug, pats in BOOK_ALIASES.items()
}

# 'see Blood Potency, p. 215' / '(p. 226)' / '(pp. 142-147)' /
# '(Vampire: The Masquerade, p. 298)'
REF_RE = re.compile(
    r"(?:\(|\bsee\s+)?"
    r"(?P<lead>[A-Z][A-Za-z'’\- ]{2,44}?)?\s*,?\s*"
    r"\bpp?\.\s*(?P<page>\d{1,3})"
    r"(?:\s*[-–—]\s*(?P<page2>\d{1,3}))?",
)

FIELDS = ("description", "system", "cost", "duration", "dice_pools", "amalgam",
          "ingredients", "process", "special", "difficulty")


def norm_name(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


# ------------------------------------------------------------------ indexing

def build_index(out_dir: str) -> dict[str, list[dict]]:
    """book slug -> entries sorted by printed page."""
    idx: dict[str, list[dict]] = defaultdict(list)

    powers = os.path.join(out_dir, "powers.json")
    if os.path.exists(powers):
        for r in json.load(open(powers, encoding="utf-8")):
            idx[CORE].append({"id": r["id"], "name": r["name"], "kind": r["kind"],
                              "printed_page": r["printed_page"]})
    disc = os.path.join(out_dir, "disciplines.json")
    if os.path.exists(disc):
        for r in json.load(open(disc, encoding="utf-8")):
            idx[CORE].append({"id": f"core.discipline.{norm_name(r['name'])}",
                              "name": r["name"], "kind": "discipline",
                              "printed_page": r["printed_page"]})
    chunks = os.path.join(out_dir, "prose_chunks.jsonl")
    if os.path.exists(chunks):
        for n, line in enumerate(open(chunks, encoding="utf-8")):
            c = json.loads(line)
            idx[CORE].append({"id": f"core.chunk.{n}",
                              "name": c.get("subsection") or c.get("section") or "",
                              "kind": "prose", "printed_page": c["printed_page"]})
    tables = os.path.join(out_dir, "tables_verified.json")
    if os.path.exists(tables):
        for t in json.load(open(tables, encoding="utf-8")):
            if t["status"] == "table":
                idx[CORE].append({"id": f"core.table.{t['id']}", "name": t["title"],
                                  "kind": "table", "printed_page": t["printed_page"]})

    for f in sorted(glob.glob(os.path.join(out_dir, "*.statblocks.json"))):
        slug = os.path.basename(f).replace(".statblocks.json", "")
        for r in json.load(open(f, encoding="utf-8")):
            idx[slug].append({"id": r["id"], "name": r["name"], "kind": r["kind"],
                              "printed_page": r["printed_page"]})

    # Whole-book prose chunks. These carry most of the cross-reference targets,
    # because V5 cites rules text far more often than it cites stat blocks.
    for f in sorted(glob.glob(os.path.join(out_dir, "*.chunks.jsonl"))):
        base = os.path.basename(f).replace(".chunks.jsonl", "")
        slug = CORE if "masquerade" in base and "player" not in base else base
        for line in open(f, encoding="utf-8"):
            c = json.loads(line)
            if c["kind"] == "flavour":
                continue          # in-fiction passages are never a rules target
            idx[slug].append({
                "id": c["id"],
                "name": c.get("subsection") or c.get("section") or c.get("chapter") or "",
                "kind": c["kind"],
                "printed_page": c["printed_page"],
            })

    for slug in idx:
        idx[slug].sort(key=lambda e: (e["printed_page"], e["id"]))
    return idx


def resolve(index: dict[str, list[dict]], book: str, page: int,
            lead: str | None) -> list[dict]:
    """Entries a page reference points at, best first.

    A record stores the page it starts on, so a reference to page N is served
    by anything starting on N, and failing that by whatever was still running
    when page N began. A named lead ('see Blood Potency, p. 215') is the
    strongest signal and is preferred over position.
    """
    entries = index.get(book) or []
    if not entries:
        return []
    if lead:
        want = norm_name(lead)
        named = [e for e in entries
                 if want and (norm_name(e["name"]) == want
                              or (len(want) > 5 and want in norm_name(e["name"])))]
        # Prefer a named match near the cited page; a named match far from it
        # is more likely a coincidence of wording than the intended target.
        near = [e for e in named if abs(e["printed_page"] - page) <= 3]
        if near:
            return near[:4]
    exact = [e for e in entries if e["printed_page"] == page]
    if exact:
        return exact[:4]
    # A record that began shortly before the cited page may still be running
    # on it. Beyond a page or two that reasoning fails, and the honest answer
    # is that nothing indexed covers the target -- the extraction currently
    # spans only part of each book, so most out-of-range references genuinely
    # cannot be resolved yet. Returning the nearest record regardless would
    # manufacture a 100% resolution rate out of nothing.
    before = [e for e in entries if page - SPAN_TOLERANCE <= e["printed_page"] < page]
    if before:
        last = before[-1]["printed_page"]
        return [e for e in before if e["printed_page"] == last][:4]
    return []


# ------------------------------------------------------------------ parsing

STOP_LEADS = {"see", "and", "the", "on", "at", "in", "of", "a", "an", "or", "p", "pp"}


def find_refs(text: str, self_book: str) -> list[dict]:
    out: list[dict] = []
    for m in REF_RE.finditer(text or ""):
        page = int(m.group("page"))
        if not 1 <= page <= 600:
            continue
        window = text[max(0, m.start() - 60):m.start()]
        target_book = self_book
        for slug, rx in ALIAS_RE.items():
            if rx.search(window + " " + (m.group("lead") or "")):
                target_book = slug
                break
        lead = (m.group("lead") or "").strip(" ,;:")
        # '(See Dominate, p. 254)' captures 'See Dominate'; the topic is what
        # follows the verb.
        lead = re.sub(r"^(?:see\s+also\s+|see\s+|cf\.?\s+)", "", lead, flags=re.I).strip()
        # a book title consumed as the lead is not a topic
        if lead and any(rx.search(lead) for rx in ALIAS_RE.values()):
            lead = ""
        if lead.lower() in STOP_LEADS or len(lead) < 3:
            lead = ""
        out.append({
            "raw": m.group(0).strip(),
            "topic": lead or None,
            "book": target_book,
            "printed_page": page,
            "page_to": int(m.group("page2")) if m.group("page2") else None,
        })
    return out


# ------------------------------------------------------------------ driver

def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "out")
    if not os.path.isdir(out):
        print("run the extractors first", file=sys.stderr)
        return 1

    index = build_index(out)
    all_refs: list[dict] = []

    def scan(book: str, rec_id: str, name: str, page: int, field: str, text: str):
        for ref in find_refs(text, book):
            targets = resolve(index, ref["book"], ref["printed_page"], ref["topic"])
            all_refs.append({
                "from_book": book, "from_id": rec_id, "from_name": name,
                "from_printed_page": page, "field": field, **ref,
                "targets": [{"id": t["id"], "name": t["name"], "kind": t["kind"],
                             "printed_page": t["printed_page"]} for t in targets],
                "resolved": bool(targets),
            })

    # CORE powers
    p = os.path.join(out, "powers.json")
    if os.path.exists(p):
        recs = json.load(open(p, encoding="utf-8"))
        for r in recs:
            for f in FIELDS:
                if r.get(f):
                    scan(CORE, r["id"], r["name"], r["printed_page"], f, str(r[f]))
        attach(recs, all_refs, key="id")
        json.dump(recs, open(os.path.join(out, "core-powers.linked.json"), "w",
                             encoding="utf-8"), indent=2, ensure_ascii=False)

    # other books' stat blocks
    for f in sorted(glob.glob(os.path.join(out, "*.statblocks.json"))):
        slug = os.path.basename(f).replace(".statblocks.json", "")
        recs = json.load(open(f, encoding="utf-8"))
        for r in recs:
            for k, v in r["fields"].items():
                scan(slug, r["id"], r["name"], r["printed_page"], k, str(v))
        attach(recs, all_refs, key="id")
        json.dump(recs, open(os.path.join(out, f"{slug}.linked.json"), "w",
                             encoding="utf-8"), indent=2, ensure_ascii=False)

    # CORE prose chunks
    cf = os.path.join(out, "prose_chunks.jsonl")
    if os.path.exists(cf):
        for n, line in enumerate(open(cf, encoding="utf-8")):
            c = json.loads(line)
            scan(CORE, f"core.chunk.{n}", c.get("subsection") or c.get("section") or "",
                 c["printed_page"], "text", c["text"])

    # Sort before writing so the file is byte-reproducible: the scan order
    # otherwise follows glob(), which is filesystem-dependent.
    all_refs.sort(key=lambda r: (r["from_book"], r["from_id"], r["field"],
                                 r["printed_page"], r["raw"]))
    json.dump(all_refs, open(os.path.join(out, "xrefs.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)

    res = sum(1 for r in all_refs if r["resolved"])
    cross = sum(1 for r in all_refs if r["book"] != r["from_book"])
    by_book = Counter(r["from_book"] for r in all_refs)
    lines = ["# Cross-reference resolution", "",
             f"**{len(all_refs)} page references** found in extracted content; "
             f"**{res} resolved** ({100 * res / max(len(all_refs),1):.0f}%). "
             f"{cross} point at a different book.", "",
             "| Citing book | References |", "|---|---|"]
    for b, n in by_book.most_common():
        lines.append(f"| {b} | {n} |")
    lines += ["", "## Sample of resolved links", "",
              "| From | Ref | Target |", "|---|---|---|"]
    for r in [x for x in all_refs if x["resolved"]][:20]:
        t = r["targets"][0]
        lines.append(f"| {r['from_name'][:32]} | `{r['raw'][:30]}` | "
                     f"{t['name'][:32]} ({t['kind']}, p.{t['printed_page']}) |")
    un = [x for x in all_refs if not x["resolved"]]
    lines += ["", "## Indexed coverage", "",
              "Resolution is bounded by how much of each book has been extracted. "
              "A reference to a page outside the indexed range cannot resolve, and "
              "is reported as unresolved rather than snapped to the nearest record.",
              "", "| Book | Indexed entries | Printed pages covered |", "|---|---|---|"]
    for slug, entries in sorted(index.items()):
        pp = sorted({e["printed_page"] for e in entries})
        span = f"{pp[0]}–{pp[-1]} ({len(pp)} pages)" if pp else "—"
        lines.append(f"| {slug} | {len(entries)} | {span} |")

    lines += ["", f"## Unresolved ({len(un)})", ""]
    miss = Counter((u["book"], u["printed_page"]) for u in un)
    lines += [f"- {b} p.{p} — cited {n}x, outside indexed content"
              for (b, p), n in miss.most_common()] or ["- none"]
    open(os.path.join(out, "xrefs_report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

    print(f"references={len(all_refs)} resolved={res} cross_book={cross}")
    return 0


def attach(recs: list[dict], refs: list[dict], key: str) -> None:
    by_id: dict[str, list[dict]] = defaultdict(list)
    for r in refs:
        by_id[r["from_id"]].append(
            {"field": r["field"], "raw": r["raw"], "topic": r["topic"],
             "book": r["book"], "printed_page": r["printed_page"],
             "targets": r["targets"]}
        )
    for rec in recs:
        rec["xrefs"] = by_id.get(rec[key], [])


if __name__ == "__main__":
    raise SystemExit(main())
