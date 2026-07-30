"""
Turn the hand-verified table markdown into JSON records and a self-contained
HTML review page.

`out/tables_verified.md` is the single source of truth. Edit it to correct a
table, then re-run this to regenerate both outputs.

The HTML embeds each crop as base64 so it is one portable file -- no image
folder to keep alongside it.

Run:  python3 build_tables.py
"""

from __future__ import annotations

import base64
import html
import json
import os
import re
import sys

SRC = "tables_verified.md"
HEADER = re.compile(
    r"^###\s+(?P<id>\S+)\s*\|\s*p(?P<page>\d+)\s*\|\s*(?P<conf>verified|high|medium|low)\s*\|\s*"
    r"(?P<status>table|not_a_table)\s*\|\s*(?P<title>.+?)\s*$"
)
# 'verified' outranks 'high': a human compared it against the printed book,
# rather than me comparing the crop against the text layer.
CONF_ORDER = ("verified", "high", "medium", "low")


def parse(path: str) -> list[dict]:
    entries: list[dict] = []
    cur: dict | None = None
    for line in open(path, encoding="utf-8"):
        m = HEADER.match(line.rstrip())
        if m:
            if cur:
                entries.append(cur)
            cur = {
                "id": m.group("id"),
                "printed_page": int(m.group("page")),
                "confidence": m.group("conf"),
                "status": m.group("status"),
                "title": m.group("title"),
                "notes": [],
                "body": [],
            }
            continue
        if cur is None:
            continue
        s = line.rstrip("\n")
        if s.startswith(">"):
            cur["notes"].append(s.lstrip("> ").rstrip())
        else:
            cur["body"].append(s)
    if cur:
        entries.append(cur)

    for e in entries:
        while e["body"] and not e["body"][0].strip():
            e["body"].pop(0)
        while e["body"] and not e["body"][-1].strip():
            e["body"].pop()
        e["markdown"] = "\n".join(e["body"]).strip()
        e["note"] = " ".join(n for n in e["notes"] if n).strip()
        e["rows"] = grid(e["markdown"])
        del e["body"], e["notes"]
    return entries


def grid(md: str) -> list[list[str]]:
    """Parse markdown pipe tables into rows. Handles multiple tables per entry."""
    out: list[list[str]] = []
    for line in md.splitlines():
        s = line.strip()
        if not s.startswith("|") or not s.endswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        out.append(cells)
    return out


def b64_crop(crops_dir: str, tid: str) -> str | None:
    p = os.path.join(crops_dir, f"{tid}.png")
    if not os.path.exists(p):
        return None
    with open(p, "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")


CSS = """
:root{--bg:#14100f;--fg:#e8e0dc;--dim:#a89a94;--line:#3a2f2c;--accent:#a3121f;
--ok:#3f7d4a;--warn:#8a6a1f;--bad:#a3121f;--card:#1c1716}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
header{padding:26px 32px;border-bottom:1px solid var(--line)}
h1{margin:0 0 6px;font-size:22px;letter-spacing:.02em}
.sub{color:var(--dim);font-size:13px}
.bar{display:flex;gap:8px;flex-wrap:wrap;padding:16px 32px;border-bottom:1px solid var(--line);
position:sticky;top:0;background:var(--bg);z-index:5}
button{background:var(--card);color:var(--fg);border:1px solid var(--line);
padding:7px 13px;border-radius:6px;cursor:pointer;font-size:13px}
button:hover{border-color:var(--accent)}
button.on{background:var(--accent);border-color:var(--accent);color:#fff}
main{padding:8px 32px 80px}
.t{border:1px solid var(--line);border-radius:9px;margin:20px 0;background:var(--card);overflow:hidden}
.th{display:flex;align-items:center;gap:12px;padding:13px 16px;border-bottom:1px solid var(--line);
flex-wrap:wrap}
.th h2{margin:0;font-size:16px;font-weight:600}
.id{color:var(--dim);font-size:12px;font-family:ui-monospace,monospace}
.tag{font-size:11px;padding:3px 8px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em}
.verified{background:rgba(63,125,74,.30);color:#a8e0b2;border:1px solid var(--ok)}
.high{background:rgba(63,125,74,.16);color:#8fc79a;border:1px solid var(--ok)}
.medium{background:rgba(138,106,31,.22);color:#dcc178;border:1px solid var(--warn)}
.low{background:rgba(163,18,31,.22);color:#f0a3aa;border:1px solid var(--bad)}
.nt{background:rgba(120,120,120,.18);color:var(--dim);border:1px solid var(--line)}
.note{margin:0;padding:11px 16px;background:rgba(163,18,31,.07);color:#e6c9cd;
font-size:13px;border-bottom:1px solid var(--line)}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:0}
@media(max-width:1100px){.cols{grid-template-columns:1fr}}
.pane{padding:16px;min-width:0}
.pane+.pane{border-left:1px solid var(--line)}
@media(max-width:1100px){.pane+.pane{border-left:0;border-top:1px solid var(--line)}}
.lbl{font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.07em;margin-bottom:9px}
img{max-width:100%;background:#fff;border-radius:5px;display:block}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
th{background:rgba(255,255,255,.04);font-size:11px;text-transform:uppercase;letter-spacing:.05em}
td.chk{background:rgba(163,18,31,.16)}
.hide{display:none}
footer{padding:20px 32px;color:var(--dim);font-size:12px;border-top:1px solid var(--line)}
"""

JS = """
function filter(mode,btn){
  document.querySelectorAll('.bar button').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
  document.querySelectorAll('.t').forEach(el=>{
    const c=el.dataset.conf, s=el.dataset.status;
    let show = mode==='all'
      || (mode==='check' && (c==='low'|| el.dataset.haschk==='1'))
      || (mode==='tables' && s==='table')
      || (mode==='discard' && s==='not_a_table')
      || (mode===c);
    el.classList.toggle('hide',!show);
  });
}
"""


def render(entries: list[dict], crops_dir: str, out_html: str) -> None:
    tables = [e for e in entries if e["status"] == "table"]
    n_low = sum(1 for e in tables if e["confidence"] in ("low",))
    n_ver = sum(1 for e in tables if e["confidence"] == "verified")
    n_chk = sum(1 for e in tables if "CHECK:" in e["markdown"])

    parts = [
        "<!doctype html><html lang='en'><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>V5 CORE - table review</title>",
        f"<style>{CSS}</style>",
        "<header><h1>Vampire: The Masquerade 5th Edition &mdash; CORE table review</h1>",
        f"<div class='sub'>{len(entries)} detected regions &middot; "
        f"{len(tables)} real tables &middot; {len(entries)-len(tables)} false positives &middot; "
        f"{n_ver} human-verified against the book &middot; "
        f"{n_low} still open</div></header>",
        "<div class='bar'>",
        "<button class='on' onclick=\"filter('all',this)\">All</button>",
        "<button onclick=\"filter('check',this)\">Needs checking</button>",
        "<button onclick=\"filter('tables',this)\">Real tables</button>",
        "<button onclick=\"filter('verified',this)\">Human-verified</button>",
        "<button onclick=\"filter('high',this)\">Crop-checked</button>",
        "<button onclick=\"filter('medium',this)\">Text-only</button>",
        "<button onclick=\"filter('discard',this)\">False positives</button>",
        "</div><main>",
    ]

    for e in entries:
        b64 = b64_crop(crops_dir, e["id"])
        haschk = "1" if "CHECK:" in e["markdown"] else "0"
        tag = e["confidence"] if e["status"] == "table" else "nt"
        label = e["confidence"] if e["status"] == "table" else "not a table"
        parts.append(
            f"<section class='t' data-conf='{e['confidence']}' "
            f"data-status='{e['status']}' data-haschk='{haschk}'>"
        )
        parts.append(
            f"<div class='th'><h2>{html.escape(e['title'])}</h2>"
            f"<span class='id'>{e['id']} &middot; printed p.{e['printed_page']}</span>"
            f"<span class='tag {tag}'>{label}</span></div>"
        )
        if e["note"]:
            parts.append(f"<p class='note'>{html.escape(e['note'])}</p>")
        parts.append("<div class='cols'>")
        parts.append("<div class='pane'><div class='lbl'>Page as printed</div>")
        parts.append(
            f"<img alt='{e['id']}' src='data:image/png;base64,{b64}'>" if b64
            else "<div class='sub'>crop unavailable</div>"
        )
        parts.append("</div><div class='pane'><div class='lbl'>Transcription</div>")
        if e["rows"]:
            parts.append(html_table(e["rows"]))
        else:
            parts.append("<div class='sub'>&mdash;</div>")
        parts.append("</div></div></section>")

    parts += [
        "</main><footer>",
        "Source of truth: <code>out/tables_verified.md</code>. Edit it and re-run ",
        "<code>build_tables.py</code> to regenerate this page and ",
        "<code>out/tables_verified.json</code>. Cells beginning <code>CHECK:</code> ",
        "are highlighted and need a human decision.",
        f"</footer><script>{JS}</script></html>",
    ]
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write("\n".join(parts))


def html_table(rows: list[list[str]]) -> str:
    out = ["<table>"]
    for i, r in enumerate(rows):
        tag = "th" if i == 0 else "td"
        cells = []
        for c in r:
            cls = " class='chk'" if c.startswith("CHECK:") else ""
            cells.append(f"<{tag}{cls}>{html.escape(c)}</{tag}>")
        out.append("<tr>" + "".join(cells) + "</tr>")
    out.append("</table>")
    return "".join(out)


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "out")
    src = os.path.join(out, SRC)
    if not os.path.exists(src):
        print(f"missing {src}", file=sys.stderr)
        return 1

    entries = parse(src)
    for e in entries:
        e["book"] = "Vampire: The Masquerade 5th Edition (Core)"
        e["needs_human_check"] = e["confidence"] == "low" or "CHECK:" in e["markdown"]

    with open(os.path.join(out, "tables_verified.json"), "w", encoding="utf-8") as fh:
        json.dump(entries, fh, indent=2, ensure_ascii=False)

    render(entries, os.path.join(out, "crops"),
           os.path.join(out, "tables_review.html"))

    tables = [e for e in entries if e["status"] == "table"]
    conf = {c: sum(1 for e in tables if e["confidence"] == c) for c in CONF_ORDER}
    chk = [e["id"] for e in entries if e["needs_human_check"]]
    print(f"{len(entries)} regions -> {len(tables)} tables, "
          f"{len(entries)-len(tables)} false positives")
    print(f"  confidence: {conf}")
    print(f"  needs human check: {chk or 'none'}")
    print(f"  rows transcribed: {sum(len(e['rows']) for e in tables)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
