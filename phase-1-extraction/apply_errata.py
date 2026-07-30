"""
Errata patch layer.

The official V5 rules errata is a single page of instructions of the form

    Prowess (p. 264): Change "<old text>" to "<new text>".

Applying it as a *patch over extracted records* means the knowledge base is
correct by construction rather than shipping known-wrong rules. It also
doubles as an end-to-end correctness test: each entry names a page and a
target, so a failure to locate either is evidence of an extraction bug.

Three outcomes per entry:
  applied        the old text was found in a record and replaced
  already-fixed  the new text is present and the old text absent -- this PDF
                 printing already incorporates the correction
  unresolved     needs a human, or names something outside this chapter

Run:  python3 apply_errata.py
"""

from __future__ import annotations

import json
import os
import re
import sys

import fitz

import v5extract as V

ERRATA_PDF = "CORE Errata - Vampire the Masquerade 5th Edition.pdf"

ENTRY_RE = re.compile(
    r"^(?P<target>[^(]{2,60}?)\s*\(p+\.?\s*(?P<page>\d+)(?P<note>[^)]*)\)\s*:?\s*(?P<instr>.+)$"
)
CHAPTER_RE = re.compile(r"^Chapter\s+(\d+)$", re.I)
# Change "A" to "B"  -- V5 uses curly quotes
Q = r"[\"“”‘’']"
CHANGE_RE = re.compile(
    rf"change\s+(?:the\s+)?(?P<what>[\w\s]*?)\s*{Q}(?P<old>.+?){Q}\s+to\s*:?\s*{Q}(?P<new>.+?){Q}",
    re.I | re.S,
)
CHANGE_FIELD_RE = re.compile(
    rf"change\s+(?P<field>Duration|Cost|System|Dice Pools|Amalgam)\s+(?:text\s+)?to\s*:?\s*{Q}(?P<new>.+?){Q}",
    re.I | re.S,
)

FIELDS = ("description", "system", "cost", "duration", "dice_pools",
          "amalgam", "ingredients", "process")


def norm(s: str) -> str:
    """Compare text ignoring quote style, whitespace and case."""
    s = re.sub(r"[“”‘’]", '"', s or "")
    return re.sub(r"\s+", " ", s).strip().lower().rstrip(".")


def parse_errata(path: str) -> list[dict]:
    doc = fitz.open(path)
    prof = V.profile_book(doc)
    entries: list[dict] = []
    chapter = None
    for it in V.page_items(doc[0], prof, 1):
        m = CHAPTER_RE.match(it.text.strip())
        if m:
            chapter = int(m.group(1))
            continue
        em = ENTRY_RE.match(it.text.strip())
        if not em:
            continue
        entries.append(
            {
                "chapter": chapter,
                "target": em.group("target").strip(),
                "printed_page": int(em.group("page")),
                "note": em.group("note").strip(" ,"),
                "instruction": em.group("instr").strip(),
            }
        )
    return entries


def classify(entry: dict) -> dict:
    instr = entry["instruction"]
    m = CHANGE_FIELD_RE.search(instr)
    if m:
        return {**entry, "op": "set_field",
                "field": m.group("field").lower().replace(" ", "_"),
                "new": m.group("new").strip()}
    m = CHANGE_RE.search(instr)
    if m:
        return {**entry, "op": "replace",
                "old": m.group("old").strip(), "new": m.group("new").strip()}
    if re.search(r"^\s*add\b", instr, re.I):
        return {**entry, "op": "structural"}
    return {**entry, "op": "manual"}


def candidates(records: list[dict], entry: dict) -> list[dict]:
    """Records plausibly addressed by an errata entry.

    Matched on name first, then on printed page proximity -- an errata page
    number refers to where the text sits, which may be a page after the
    power's own heading when a stat block straddles a page break.
    """
    tgt = norm(entry["target"])
    named = [r for r in records if norm(r["name"]) == tgt]
    if named:
        return named
    disc = [r for r in records if norm(r["discipline"]) == tgt]
    if disc:
        return disc
    page = entry["printed_page"]
    return [r for r in records if abs(r["printed_page"] - page) <= 2]


def apply_entry(records: list[dict], entry: dict) -> dict:
    op = entry["op"]
    cands = candidates(records, entry)
    result = {**entry, "status": "unresolved", "matched": [], "detail": ""}

    if op == "structural":
        # e.g. 'Add "Level 3" header prior to Scry the Soul' -- verify the
        # level grouping this implies rather than editing text.
        m = re.search(r"Level\s+(\d)", entry["instruction"])
        after = re.search(r"prior to\s+(.+?)\.?$", entry["instruction"], re.I)
        if m and after:
            want_level = int(m.group(1))
            name = norm(after.group(1))
            hit = [r for r in records if norm(r["name"]) == name]
            if hit:
                got = hit[0]["level"]
                if got == want_level:
                    result["status"] = "already-fixed"
                    result["detail"] = (
                        f"{hit[0]['name']} already parsed at Level {got}; this PDF "
                        f"printing includes the header"
                    )
                else:
                    result["status"] = "conflict"
                    result["detail"] = (
                        f"{hit[0]['name']} parsed at Level {got}, errata expects "
                        f"Level {want_level}"
                    )
                result["matched"] = [hit[0]["id"]]
                return result
        result["detail"] = "structural change needs manual review"
        return result

    if op == "set_field":
        fld, new = entry["field"], entry["new"]
        for r in cands:
            if norm(r["name"]) != norm(entry["target"]):
                continue
            cur = r.get(fld)
            result["matched"] = [r["id"]]
            if norm(cur) == norm(new):
                result["status"] = "already-fixed"
                result["detail"] = f"{fld} already reads as errata specifies"
            else:
                r[fld] = new
                r.setdefault("errata", []).append(
                    {"field": fld, "was": cur, "now": new, "source": "V5 Rules Errata 1.0"}
                )
                result["status"] = "applied"
                result["detail"] = f"set {fld}"
            return result
        result["detail"] = f"no record named {entry['target']!r}"
        return result

    if op == "replace":
        old, new = entry["old"], entry["new"]
        for r in cands:
            for fld in FIELDS:
                val = r.get(fld)
                if not isinstance(val, str) or not val:
                    continue
                if norm(old) in norm(val):
                    # replace on the real string, tolerating quote/space drift
                    pat = re.compile(
                        r"\s+".join(re.escape(w) for w in old.split()), re.I
                    )
                    r[fld] = pat.sub(new, val)
                    r.setdefault("errata", []).append(
                        {"field": fld, "was": val, "now": r[fld],
                         "source": "V5 Rules Errata 1.0"}
                    )
                    result["status"] = "applied"
                    result["matched"] = [r["id"]]
                    result["detail"] = f"replaced text in {fld}"
                    return result
                if norm(new) in norm(val):
                    result["status"] = "already-fixed"
                    result["matched"] = [r["id"]]
                    result["detail"] = f"{fld} already contains the corrected text"
                    return result
        result["detail"] = "old and new text both absent from candidate records"
        return result

    result["detail"] = "unrecognised instruction form"
    return result


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(here), "pdfs", "V5E - All Official Assets"
    )
    out = os.path.join(here, "out")
    powers_path = os.path.join(out, "powers.json")
    if not os.path.exists(powers_path):
        print("run parse_disciplines.py first", file=sys.stderr)
        return 1

    records = json.load(open(powers_path, encoding="utf-8"))
    entries = [classify(e) for e in parse_errata(os.path.join(pdf_dir, ERRATA_PDF))]

    # Chapter 8 is Disciplines; everything else is outside this prototype.
    in_scope = [e for e in entries if e["chapter"] == 8]
    results = [apply_entry(records, e) for e in in_scope]

    with open(os.path.join(out, "powers.errata.json"), "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "errata_log.json"), "w", encoding="utf-8") as fh:
        json.dump({"all_entries": entries, "results": results}, fh, indent=2, ensure_ascii=False)

    lines = ["# Errata patch report", "",
             f"Parsed **{len(entries)}** errata entries across chapters "
             f"{sorted({e['chapter'] for e in entries if e['chapter']})}.",
             f"**{len(in_scope)}** target Chapter 8 (Disciplines) and are in scope "
             f"for this prototype.", "",
             "| Target | p. | Operation | Status | Detail |", "|---|---|---|---|---|"]
    for r in results:
        lines.append(
            f"| {r['target']} | {r['printed_page']} | {r['op']} | **{r['status']}** | {r['detail']} |"
        )

    lines += ["", "## Out-of-scope entries (for later chapters)", "",
              "| Chapter | Target | p. | Instruction |", "|---|---|---|---|"]
    for e in entries:
        if e["chapter"] != 8:
            lines.append(
                f"| {e['chapter']} | {e['target']} | {e['printed_page']} | "
                f"{e['instruction'][:110]} |"
            )

    with open(os.path.join(out, "errata_report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    from collections import Counter
    tally = Counter(r["status"] for r in results)
    print(f"errata entries={len(entries)} in_scope={len(in_scope)} -> {dict(tally)}")
    for r in results:
        print(f"  [{r['status']:>13}] {r['target']} (p.{r['printed_page']}): {r['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
