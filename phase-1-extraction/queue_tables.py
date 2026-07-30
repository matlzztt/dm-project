"""
Table review queue.

V5's rules tables are borderless -- columns are separated by whitespace only --
and PyMuPDF's `find_tables()` both under-detects them and silently mis-merges
cells: on the CORE success-threshold table, alternating rows lose the
right-hand column into the left cell. Wrong numbers in a rules reference are
worse than missing ones, so tables are never auto-accepted.

This builds a review queue instead:
  * geometric detection of table-shaped regions (aligned short text runs)
  * a draft markdown table per candidate
  * a cropped PNG of the region so a human can confirm at a glance
  * a manifest to record decisions

Run:  python3 queue_tables.py "CORE - Vampire The Masquerade 5th Edition.pdf" [first_page last_page]
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict

import fitz

import v5extract as V

# A row must have at least this many horizontally separated cells.
MIN_COLS = 2
# A candidate must have at least this many rows.
MIN_ROWS = 3
# Cells are considered the same column if their left edges are within this many
# points of each other.
COL_TOL = 12.0
# Gap between cells on a row, in points, that implies a column boundary.
CELL_GAP = 9.0
# Text longer than this in a single cell is prose, not tabular.
MAX_CELL_CHARS = 220


def line_cells(line: dict, prof: V.BookProfile) -> list[tuple[float, float, str]]:
    """Split a line into (x0, x1, text) cells at wide internal gaps."""
    spans = [s for s in line["spans"] if s["text"].strip()
             and prof.role(s) not in ("drop", "bullet")]
    if not spans:
        return []
    cells: list[list] = []
    for sp in spans:
        x0, x1 = sp["bbox"][0], sp["bbox"][2]
        if cells and x0 - cells[-1][1] < CELL_GAP:
            cells[-1][1] = x1
            cells[-1][2] += sp["text"]
        else:
            cells.append([x0, x1, sp["text"]])
    return [(c[0], c[1], re.sub(r"\s+", " ", c[2]).strip()) for c in cells
            if c[2].strip()]


def _rows_from_block(blk: dict, prof: V.BookProfile) -> list[dict] | None:
    """A block is table-shaped if most of its lines split into >=2 cells.

    Scoping to a single block matters: on a 3-column page, scanning whole-page
    lines makes ordinary body text in adjacent columns look like table rows.
    """
    lines = [line for line in blk["lines"]
             if any(s["text"].strip() for s in line["spans"])]
    if len(lines) < MIN_ROWS:
        return None
    rows = []
    multi = 0
    for line in lines:
        cells = line_cells(line, prof)
        if not cells:
            continue
        if len(cells) >= MIN_COLS:
            multi += 1
        if any(len(c[2]) > MAX_CELL_CHARS for c in cells):
            return None
        rows.append({"y": line["bbox"][1], "cells": cells, "bbox": list(line["bbox"])})
    if len(rows) < MIN_ROWS or multi / len(rows) < 0.35:
        return None
    return rows


def _pack(rows: list[dict]) -> dict:
    xs = [c[0] for r in rows for c in r["cells"]]
    cols: list[float] = []
    for x in sorted(xs):
        if not cols or x - cols[-1] > COL_TOL:
            cols.append(x)
    bbox = [
        min(r["bbox"][0] for r in rows), min(r["bbox"][1] for r in rows),
        max(r["bbox"][2] for r in rows), max(r["bbox"][3] for r in rows),
    ]
    return {"rows": rows, "columns": cols, "bbox": bbox}


def candidates(page: fitz.Page, prof: V.BookProfile) -> list[dict]:
    """Find table-shaped regions, from geometry and from find_tables().

    The two detectors disagree often, and that disagreement is itself useful
    review signal, so both are kept and the source is recorded.
    """
    found: list[dict] = []
    for blk in page.get_text("dict", flags=V.TEXTFLAGS)["blocks"]:
        if blk["type"] != 0:
            continue
        rows = _rows_from_block(blk, prof)
        if rows:
            c = _pack(rows)
            c["source"] = "geometry"
            found.append(c)

    try:
        tf = page.find_tables()
    except Exception:
        tf = None
    for t in (tf.tables if tf else []):
        if t.row_count < MIN_ROWS or t.col_count < MIN_COLS:
            continue
        r = fitz.Rect(t.bbox)
        if any(fitz.Rect(c["bbox"]).intersects(r) for c in found):
            for c in found:
                if fitz.Rect(c["bbox"]).intersects(r):
                    c["source"] = "geometry+find_tables"
            continue
        rows = []
        for row in t.extract():
            cells = [(0.0, 0.0, (v or "").replace("\n", " ").strip()) for v in row]
            rows.append({"y": 0.0, "cells": cells, "bbox": list(t.bbox)})
        found.append({"rows": rows, "columns": [0.0] * t.col_count,
                      "bbox": list(t.bbox), "source": "find_tables",
                      "extracted": t.extract()})
    return found


def to_markdown(cand: dict) -> str:
    if cand.get("extracted"):
        grid = [[(v or "").replace("\n", " ").strip() for v in row]
                for row in cand["extracted"]]
        width = max(len(r) for r in grid)
        grid = [r + [""] * (width - len(r)) for r in grid]
        lines = ["| " + " | ".join(grid[0]) + " |",
                 "|" + "|".join(["---"] * width) + "|"]
        lines += ["| " + " | ".join(r) + " |" for r in grid[1:]]
        return "\n".join(lines)

    cols = cand["columns"]

    def col_of(x: float) -> int:
        return min(range(len(cols)), key=lambda k: abs(cols[k] - x))

    grid: list[list[str]] = []
    for r in cand["rows"]:
        cells = [""] * len(cols)
        for x0, _, text in r["cells"]:
            i = col_of(x0)
            cells[i] = (cells[i] + " " + text).strip()
        grid.append(cells)

    width = len(cols)
    head = grid[0]
    lines = ["| " + " | ".join(head) + " |",
             "|" + "|".join(["---"] * width) + "|"]
    for row in grid[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def run(pdf_path: str, out_dir: str, first: int, last: int) -> int:
    doc = fitz.open(pdf_path)
    prof = V.profile_book(doc)
    img_dir = os.path.join(out_dir, "table_crops")
    os.makedirs(img_dir, exist_ok=True)

    manifest = []
    md = ["# Table review queue", "",
          f"Source: `{os.path.basename(pdf_path)}`  ",
          f"Pages {first}-{last} (printed {first - prof.page_offset}-{last - prof.page_offset})",
          "",
          "Each candidate below is a **draft** produced by geometry, not a verified "
          "table. `find_tables()` mis-merges V5's borderless tables, so every entry "
          "needs a human decision. Compare the draft against the crop, then set "
          "`status` in `tables_manifest.json` to `ok`, `fixed` or `not_a_table`.",
          ""]

    n = 0
    for pno in range(first, min(last, len(doc)) + 1):
        page = doc[pno - 1]
        for c in candidates(page, prof):
            n += 1
            printed = pno - prof.page_offset
            cid = f"p{printed}-t{n}"
            # Generous padding, biased upward: V5 prints a table's caption as a
            # separate heading above the detected region, and that caption is
            # what tells a reviewer which table they are looking at.
            rect = (fitz.Rect(*c["bbox"]) + (-18, -52, 18, 24)) & page.rect
            pix = page.get_pixmap(clip=rect, dpi=140)
            img = os.path.join(img_dir, f"{cid}.png")
            pix.save(img)

            draft = to_markdown(c)
            # Cell assignment is unreliable, but the raw text of the region is
            # complete. Giving the reviewer both means nothing is lost even
            # when the grid is wrong -- they can retype the layout, not hunt
            # for missing values.
            region_text = page.get_text("text", clip=rect).strip()
            manifest.append({
                "id": cid, "pdf_page": pno, "printed_page": printed,
                "rows": len(c["rows"]), "columns": len(c["columns"]),
                "detector": c.get("source", "geometry"),
                "crop": os.path.relpath(img, out_dir),
                "draft_markdown": draft, "region_text": region_text,
                "status": "unreviewed", "notes": "",
            })
            md += [f"## {cid} — printed p.{printed} "
                   f"({len(c['rows'])} rows x {len(c['columns'])} cols, "
                   f"detector: {c.get('source', 'geometry')})", "",
                   f"![{cid}]({os.path.relpath(img, out_dir).replace(os.sep, '/')})", "",
                   "**Draft grid (cell assignment unreliable):**", "",
                   draft, "",
                   "<details><summary>Raw region text (complete)</summary>", "",
                   "```", region_text, "```", "", "</details>", ""]

    with open(os.path.join(out_dir, "tables_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(out_dir, "tables_review.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")

    by_page = defaultdict(int)
    for m in manifest:
        by_page[m["printed_page"]] += 1
    print(f"{n} table candidates across {len(by_page)} pages -> out/tables_review.md")
    return 0


def main(argv: list[str]) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.environ.get("V5_PDF_DIR") or os.path.join(
        os.path.dirname(here), "pdfs", "V5E - All Official Assets"
    )
    book = argv[1] if len(argv) > 1 else "CORE - Vampire The Masquerade 5th Edition.pdf"
    # default range: the CORE Rules and Characters chapters, where tables live
    first = int(argv[2]) if len(argv) > 2 else 117
    last = int(argv[3]) if len(argv) > 3 else 205
    return run(os.path.join(pdf_dir, book), os.path.join(here, "out"), first, last)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
