"""
Ask the V5 corpus a question.

    python3 ask.py "how does hunger frenzy work"
    python3 ask.py "quell the beast" --kind power
    python3 ask.py "tremere" --book "player's guide" -k 5
    python3 ask.py "blood potency" --full

Every answer carries a citation -- book and printed page -- because at the
table the point is to find the rule, not to take a tool's word for it.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import textwrap

import v5index

KIND_LABEL = {
    "power": "Discipline power", "ritual": "Ritual", "formula": "Alchemy formula",
    "discipline": "Discipline", "clan": "Clan", "npc": "NPC / character", "table": "Table",
    "outcome_table": "Outcome table", "prose": "Rules text", "sidebar": "Sidebar",
    "flavour": "Fiction", "predator_type": "Predator type",
    "reference": "Reference",
}


def render(hits: list[dict], full: bool) -> str:
    if not hits:
        return "No match. Try fewer or more specific words."
    out = []
    for n, h in enumerate(hits, 1):
        page = f"p.{h['page']}"
        if h.get("page_end") and h["page_end"] != h["page"]:
            page = f"pp.{h['page']}-{h['page_end']}"
        head = f"{n}. {h['name'] or '(untitled)'}  [{KIND_LABEL.get(h['kind'], h['kind'])}]"
        out.append(head)
        # Which pass found it is more use than the fused score, which is a
        # rank-fusion number with no meaning on its own. 'keyword only' is a
        # standing hint that a result may be a vocabulary coincidence.
        if "lex_rank" in h:
            lr, sr, dr = h["lex_rank"], h["sem_rank"], h.get("def_rank", 0)
            found = [n for n, r in (("keyword", lr), ("meaning", sr),
                                    ("definition", dr)) if r]
            where = ", ".join(x for x in (f"kw #{lr}" if lr else "",
                                          f"sem #{sr}" if sr else "",
                                          f"def #{dr}" if dr else "") if x)
            out.append(f"   {h['book']}, {page}   [{'+'.join(found)}: {where}]")
        else:
            out.append(f"   {h['book']}, {page}   score {h['score']}")
        if h.get("breadcrumb"):
            out.append(f"   {h['breadcrumb']}")
        # The book's own cross-references out of this passage. Printed links
        # rather than ranked guesses, which is why they are worth showing even
        # when the result itself is a weak match.
        for l in (h.get("see_also") or [])[:3]:
            sections = ", ".join(l["sections"][:3])
            # The core rulebook is in the corpus under two names -- the typed
            # records call it 'Vampire: The Masquerade 5th Edition (Core)' and
            # the prose chunks 'Vampire The Masquerade 5th Edition' -- so a
            # same-book reference would otherwise read as a different book.
            # Compared on letters only, and the name is dropped when it matches.
            def bare(s):
                return re.sub(r"[^a-z]", "", (s or "").lower()).replace("core", "")
            where = "" if bare(l["book"]) == bare(h["book"]) else f"{l['book']}, "
            out.append(f"   see also ({l['printed_as']}): {where}"
                       f"p.{l['page']}" + (f" — {sections}" if sections else ""))

        f = h.get("fields") or {}
        if h["kind"] in ("power", "ritual", "formula"):
            for key in ("amalgam", "cost", "dice_pools", "system", "duration"):
                if f.get(key):
                    label = key.replace("_", " ").title()
                    body = textwrap.fill(str(f[key]), 96,
                                         initial_indent="", subsequent_indent=" " * 6)
                    out.append(f"   {label}: {body}" if full or len(str(f[key])) < 200
                               else f"   {label}: {str(f[key])[:200]}...")
        elif h["kind"] == "table" and full:
            out.append(textwrap.indent(f.get("markdown", ""), "   "))
        elif h["kind"] == "npc":
            for key in list(f)[:6]:
                out.append(f"   {key.replace('_', ' ').title()}: {str(f[key])[:110]}")
        else:
            text = h["text"] if full else h["text"][:400] + ("..." if len(h["text"]) > 400 else "")
            out.append(textwrap.indent(textwrap.fill(text, 96), "   "))
        out.append("")
    return "\n".join(out)


def main() -> int:
    # Windows defaults this process's stdout to the ANSI code page, so an em
    # dash goes out as cp1252 0x97 and any UTF-8 consumer -- terminal, pipe,
    # editor -- renders it as a replacement character. The text here is full of
    # em dashes, bullets and curly quotes because the books are, so say UTF-8
    # explicitly rather than letting the locale decide.
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description="Query the V5 knowledge base.")
    ap.add_argument("query", nargs="+")
    ap.add_argument("-k", type=int, default=6, help="number of results")
    ap.add_argument("--kind", help="power, ritual, npc, table, prose, discipline...")
    ap.add_argument("--book", help="restrict to a book (substring match)")
    ap.add_argument("--full", action="store_true", help="show full text and tables")
    a = ap.parse_args()

    if not os.path.exists(v5index.INDEX_PATH):
        print("index not found - run: python3 v5index.py", file=sys.stderr)
        return 1
    ix = v5index.load()
    hits = ix.search(" ".join(a.query), k=a.k, kind=a.kind, book=a.book)
    print(render(hits, a.full))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
