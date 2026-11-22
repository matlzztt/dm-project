"""Render a floor-plan spec (YAML, metres) to SVG, and check it.

    python render_map.py squat-sub-basement.yaml

Writes two files next to the spec:
    <name>.gm.svg       everything
    <name>.handout.svg  without anything tagged `layer: gm`

The YAML is the source. The SVGs are derived and may be deleted and rebuilt.

Two kinds of check run on every render, and their results are printed in
the GM drawing as well as on the console, so a failed check cannot hide:

- geometry: rooms do not overlap, every door sits on the wall between the two
  rooms it joins, every marker stands inside a room.
- claims: each number the prose states ("~15 m from the stair to door 1") is
  measured on the drawing and compared with what the prose says.

Exit code is 1 if any check fails. The SVGs are still written, because a
drawing that shows the disagreement is more useful than no drawing.
"""
import math
import sys
from html import escape
from pathlib import Path

import yaml

INK = "#2b2520"
PAPER = "#f4ecd8"
DRY = "#e6d8b8"
WATER = "#9fb9c9"
STREET = "#d9d2c3"
STEEL = "#7a1f1f"
SRC_COLOUR = {     # label colour by provenance
    "printed": "#7a1f1f",
    "decided": "#1f4a7a",
    "invented": INK,
    "derived": "#3d6b35",
    "placed": "#8a6d1f",
}
EPS = 0.01


# ---------------------------------------------------------------- geometry

def rect_of(item):
    x, y, w, h = item["rect"]
    return x, y, x + w, y + h


def overlap(a, b):
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b
    return min(ax1, bx1) - max(ax0, bx0) > EPS and min(ay1, by1) - max(ay0, by0) > EPS


def on_edge(seg, r):
    """True if segment seg lies along one edge of rect r."""
    (x0, y0), (x1, y1) = seg
    rx0, ry0, rx1, ry1 = r
    if abs(x0 - x1) < EPS:  # vertical segment
        return (abs(x0 - rx0) < EPS or abs(x0 - rx1) < EPS) and \
            min(y0, y1) >= ry0 - EPS and max(y0, y1) <= ry1 + EPS
    if abs(y0 - y1) < EPS:  # horizontal
        return (abs(y0 - ry0) < EPS or abs(y0 - ry1) < EPS) and \
            min(x0, x1) >= rx0 - EPS and max(x0, x1) <= rx1 + EPS
    return False


def inside(p, r):
    return r[0] - EPS <= p[0] <= r[2] + EPS and r[1] - EPS <= p[1] <= r[3] + EPS


def mid(seg):
    (x0, y0), (x1, y1) = seg
    return ((x0 + x1) / 2, (y0 + y1) / 2)


# ------------------------------------------------------------------ checks

def check_geometry(spec):
    out = []
    rooms = {r["id"]: rect_of(r) for r in spec.get("rooms", [])}
    ids = list(rooms)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if overlap(rooms[a], rooms[b]):
                out.append((False, f"rooms {a} and {b} overlap"))
    for d in spec.get("doors", []):
        for rid in d["between"]:
            if rid == "outside":
                continue
            if rid not in rooms:
                out.append((False, f"door {d['id']}: no room called {rid}"))
            elif not on_edge(d["at"], rooms[rid]):
                out.append((False, f"door {d['id']} is not on a wall of {rid}"))
    for m in spec.get("markers", []):
        if not any(inside(m["at"], r) for r in rooms.values()):
            out.append((False, f"marker {m['id']} is outside every room"))
    for p in spec.get("pillars", {}).get("points", []):
        if not any(inside(p, r) for r in rooms.values()):
            out.append((False, f"pillar at {p} is outside every room"))
    if not out:
        out.append((True, f"geometry: {len(rooms)} rooms, "
                          f"{len(spec.get('doors', []))} doors, no overlaps, every door on its wall"))
    return out


def point(spec, ref):
    """Resolve 'door-1.mid' or 'interior-stair.foot' to a point."""
    obj, attr = ref.split(".")
    for coll in ("doors", "stairs", "markers"):
        for it in spec.get(coll, []):
            if it["id"] == obj:
                if attr == "mid":
                    return mid(it["at"])
                return tuple(it[attr])
    raise KeyError(ref)


def find(spec, oid):
    for coll in ("rooms", "doors", "stairs", "markers"):
        for it in spec.get(coll, []):
            if it["id"] == oid:
                return it
    raise KeyError(oid)


def check_claims(spec):
    out = []
    lot = spec.get("lot", {})
    for c in spec.get("claims", []):
        m = c["measure"]
        tol = c.get("tolerance", 0)
        if m == "distance":
            a, b = point(spec, c["from"]), point(spec, c["to"])
            got = math.dist(a, b)
            ok = abs(got - c["expect"]) <= c["expect"] * tol
            out.append((ok, f'"{c["text"]}": drawn {got:.1f} m'))
        elif m == "size":
            ids = c["of"] if isinstance(c["of"], list) else [c["of"]]
            rs = [rect_of(find(spec, i)) for i in ids]
            w = max(r[2] for r in rs) - min(r[0] for r in rs)
            h = max(r[3] for r in rs) - min(r[1] for r in rs)
            ew, eh = c["expect"]
            ok = abs(w - ew) <= ew * tol and abs(h - eh) <= eh * tol
            out.append((ok, f'"{c["text"]}": drawn {w:.1f} x {h:.1f} m'))
        elif m == "length":
            x0, y0, x1, y1 = rect_of(find(spec, c["of"]))
            got = max(x1 - x0, y1 - y0)
            ok = abs(got - c["expect"]) <= c["expect"] * tol
            out.append((ok, f'"{c["text"]}": drawn {got:.1f} m'))
        elif m == "spacing":
            pts = spec["pillars"]["points"]
            gaps = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
            ok = all(abs(g - c["expect"]) <= c["expect"] * tol for g in gaps)
            out.append((ok, f'"{c["text"]}": drawn {min(gaps):.1f}-{max(gaps):.1f} m'))
        elif m == "lots_along":
            x = mid(find(spec, c["of"])["at"])[0]
            lots = math.floor((lot["origin"] - x) / lot["width"]) + 1 if x < lot["origin"] else 0
            ok = lots == c["expect"]
            needed = c["expect"] * lot["width"]
            out.append((ok, f'"{c["text"]}": drawn {lots} lots along '
                            f'({c["expect"]} lots of {lot["width"]} m reach ~{needed:.0f} m)'))
        else:
            out.append((False, f"unknown measure {m}"))
    return out


# ------------------------------------------------------------------- render

class Canvas:
    """One view: metres in, pixels out. Placed later as a clipped nested <svg>."""

    def __init__(self, bounds, scale):
        self.x0, self.y0, x1, y1 = bounds
        self.s = scale
        self.w, self.h = (x1 - self.x0) * scale, (y1 - self.y0) * scale
        self.parts = []

    def X(self, x):
        return (x - self.x0) * self.s

    def Y(self, y):
        return (y - self.y0) * self.s

    def add(self, s):
        self.parts.append(s)

    def rect(self, r, **a):
        x0, y0, x1, y1 = r
        self.add(f'<rect x="{self.X(x0):.1f}" y="{self.Y(y0):.1f}" '
                 f'width="{(x1 - x0) * self.s:.1f}" height="{(y1 - y0) * self.s:.1f}" {attrs(a)}/>')

    def line(self, p, q, **a):
        self.add(f'<line x1="{self.X(p[0]):.1f}" y1="{self.Y(p[1]):.1f}" '
                 f'x2="{self.X(q[0]):.1f}" y2="{self.Y(q[1]):.1f}" {attrs(a)}/>')

    def circle(self, p, r, **a):
        self.add(f'<circle cx="{self.X(p[0]):.1f}" cy="{self.Y(p[1]):.1f}" r="{r}" {attrs(a)}/>')

    def text(self, p, s, size=11, anchor="middle", colour=INK, weight="normal", dy=0, style=""):
        self.add(text_px(self.X(p[0]), self.Y(p[1]) + dy, s, size, anchor, colour, weight, style))


def text_px(x, y, s, size=11, anchor="start", colour=INK, weight="normal", style=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{colour}" font-weight="{weight}" font-style="{style or "normal"}">'
            f'{escape(s)}</text>')


def attrs(a):
    return " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())


DEFS = f"""<defs>
  <pattern id="water" width="14" height="10" patternUnits="userSpaceOnUse">
    <rect width="14" height="10" fill="{WATER}"/>
    <path d="M0 5 q3.5 -3 7 0 t7 0" fill="none" stroke="#7d9cb0" stroke-width="1"/>
  </pattern>
  <pattern id="stair" width="8" height="8" patternUnits="userSpaceOnUse">
    <rect width="8" height="8" fill="{DRY}"/>
    <line x1="0" y1="0" x2="0" y2="8" stroke="{INK}" stroke-width="1"/>
  </pattern>
</defs>
"""


def visible(item, handout):
    return not (handout and item.get("layer") == "gm")


def draw_view(spec, view, handout):
    c = Canvas(view["bounds"], view["scale"])
    detail = view.get("labels", "all") == "all"
    only = None if detail else set(view["labels"])

    def labelled(item):
        return only is None or item["id"] in only
    x0, y0, x1, y1 = view["bounds"]
    c.rect((x0, y0, x1, y1), fill=PAPER)

    for gx in range(math.ceil(x0), math.floor(x1) + 1):
        c.line((gx, y0), (gx, y1), stroke="#000", stroke_opacity="0.06", stroke_width="1")
    for gy in range(math.ceil(y0), math.floor(y1) + 1):
        c.line((x0, gy), (x1, gy), stroke="#000", stroke_opacity="0.06", stroke_width="1")

    for z in spec.get("zones", []):
        r = rect_of(z)
        c.rect(r, fill=STREET, opacity="0.7")
        lx = (max(r[0], x0) + min(r[2], x1)) / 2
        c.text((lx, r[1] + 0.8), z["label"], size=12, colour="#6b6254", weight="bold")

    # lot lines along the street, so "three doors along" can be read off the page
    lot = spec.get("lot")
    if lot:
        k = 0
        while lot["origin"] - k * lot["width"] >= x0 - lot["width"]:
            lx = lot["origin"] - k * lot["width"]
            c.line((lx, -4.5), (lx, -2.0), stroke="#6b6254", stroke_width="1",
                   stroke_dasharray="3 3")
            if x0 + 1.5 < lx + lot["width"] / 2 < x1 - 1.5:
                c.text((lx + lot["width"] / 2, -2.45), f"{k} along" if k else "this lot",
                       size=10, colour="#6b6254")
            k += 1

    rooms = [r for r in spec.get("rooms", []) if visible(r, handout)]
    fill = {"dry": DRY, "water": "url(#water)", "stair": "url(#stair)"}
    for r in rooms:
        c.rect(rect_of(r), fill=fill.get(r.get("floor"), DRY), stroke=INK, stroke_width="4")

    for s in spec.get("stairs", []):
        if visible(s, handout):
            r = rect_of(s)
            c.rect(r, fill="url(#stair)", stroke=INK, stroke_width="1.5")
            if detail:
                col = SRC_COLOUR[s["src"]]
                c.text(((r[0] + r[2]) / 2, r[1] - 0.25), s["label"], size=10, colour=col,
                       weight="bold")
                c.text(((r[0] + r[2]) / 2, r[3] + 0.5), s["note"], size=9, colour=col,
                       style="italic")

    pil = spec.get("pillars")
    if pil:
        for p in pil["points"]:
            c.rect((p[0] - 0.25, p[1] - 0.25, p[0] + 0.25, p[1] + 0.25), fill=INK)

    for d in spec.get("doors", []):
        if not visible(d, handout):
            continue
        p, q = d["at"]
        kind = d["kind"]
        c.line(p, q, stroke=DRY if kind == "opening" else PAPER, stroke_width="6")
        if kind == "steel":
            c.line(p, q, stroke=STEEL, stroke_width="5")
        elif kind == "gate":
            c.line(p, q, stroke=INK, stroke_width="3", stroke_dasharray="2 3")
        elif kind == "hatch":
            c.line(p, q, stroke=INK, stroke_width="2", stroke_dasharray="6 2")
        if d.get("bar") and not handout:
            side = rect_of(find(spec, d["bar"]))
            off = -0.22 if side[3] <= p[1] + EPS else 0.22
            c.line((p[0] - 0.25, p[1] + off), (q[0] + 0.25, q[1] + off), stroke=INK,
                   stroke_width="3")
        if not labelled(d):
            continue
        m = mid(d["at"])
        vertical = abs(p[0] - q[0]) < EPS
        if d.get("label_at"):
            lp, anchor = d["label_at"], "start"
        elif d["id"] == "trapdoor":
            lp, anchor = (m[0], m[1] + 0.8), "middle"
        elif vertical:
            lp, anchor = (m[0] - 0.3, m[1] - 1.1), "end"
        else:
            lp, anchor = (m[0] + 1.0, m[1] + 0.55), "start"
        col = SRC_COLOUR[d["src"]]
        c.text(lp, d["label"], size=10, colour=col, weight="bold", anchor=anchor)
        if detail:
            extra = []
            if d.get("note"):
                extra.append((d["note"], col))
            if d.get("bar") and not handout:
                extra.append(("iron bar on the dry side · Anton's", SRC_COLOUR["decided"]))
            for i, (t, tc) in enumerate(extra):
                c.text(lp, t, size=9, colour=tc, anchor=anchor, dy=12 * (i + 1), style="italic")

    for r in rooms:
        rx0, ry0, rx1, ry1 = rect_of(r)
        col = SRC_COLOUR[r["src"]]
        # a room is labelled in the view that holds its centre, and only there
        if not labelled(r) or not (x0 < (rx0 + rx1) / 2 < x1 and y0 < (ry0 + ry1) / 2 < y1):
            continue
        if r["id"] == "tunnel":
            cx = (max(rx0, x0) + min(rx1, x1)) / 2
            c.text((cx, ry1 + 0.7), r["label"], size=12, colour=col, weight="bold")
            for i, n in enumerate(r.get("notes", [])):
                c.text((cx, ry1 + 1.3 + 0.5 * i), n, size=9, colour=col, style="italic")
            continue
        if r["id"] == "area-stair":
            c.text((rx0, ry1 + 0.7), r["label"], size=10, colour=col, weight="bold",
                   anchor="start")
            for i, n in enumerate(r.get("notes", [])):
                c.text((rx0, ry1 + 1.25 + 0.5 * i), n, size=9, colour=col, anchor="start",
                       style="italic")
            continue
        cx = (rx0 + rx1) / 2
        cy = (ry0 + ry1) / 2 if r["floor"] == "water" else ry0 + 0.6
        c.text((cx, cy), r["label"], size=13 if detail else 10, colour=col, weight="bold")
        for i, n in enumerate(r.get("notes", []) if detail else []):
            c.text((cx, cy + 0.45 + 0.4 * i), n, size=9, colour=col, style="italic")

    if not detail:
        return c

    for mk in spec.get("markers", []):
        if not visible(mk, handout):
            continue
        p = mk["at"]
        col = SRC_COLOUR[mk["src"]]
        sym = mk["symbol"]
        if sym == "person":
            c.circle(p, 7, fill=STEEL)
            c.text((p[0] + 0.35, p[1]), mk["label"], size=13, colour=STEEL, weight="bold",
                   anchor="start", dy=5)
            continue
        if sym == "circle":
            c.circle(p, 11, fill="none", stroke=INK, stroke_width="2")
        elif sym == "chair":
            c.rect((p[0] - 0.3, p[1] - 0.55, p[0] + 0.3, p[1] + 0.45), fill="#b9a27a", stroke=INK,
                   stroke_width="1.5")
        elif sym == "cages":
            for i in range(3):
                c.rect((p[0] - 0.9, p[1] - 3 + 2 * i, p[0] + 0.9, p[1] - 1.1 + 2 * i),
                       fill="none", stroke=INK, stroke_width="1", stroke_dasharray="3 2")
        else:
            c.rect((p[0] - 0.15, p[1] - 0.15, p[0] + 0.15, p[1] + 0.15), fill=INK)
        la = mk.get("label_at")
        if la:
            c.line(p, (la[0] - 0.1, la[1] - 0.12), stroke=col, stroke_width="0.8",
                   stroke_dasharray="2 2")
            c.text(la, mk["label"], size=10, colour=col, anchor="start", style="italic")
        else:
            c.text((p[0] + 0.3, p[1]), mk["label"], size=10, colour=col, anchor="start", dy=4,
                   style="italic")
    return c


def scale_bar(x, y, metres, scale):
    out = [f'<line x1="{x}" y1="{y}" x2="{x + metres * scale}" y2="{y}" '
           f'stroke="{INK}" stroke-width="3"/>']
    for t in range(metres + 1):
        out.append(f'<line x1="{x + t * scale}" y1="{y - 4}" x2="{x + t * scale}" y2="{y + 4}" '
                   f'stroke="{INK}" stroke-width="1.5"/>')
    out.append(text_px(x, y + 16, f"{metres} m  ·  grid 1 m", 10))
    return out


def wrap(msg, width=50):
    lines, line = [], ""
    for w in msg.split():
        if line and len(line) + len(w) > width:
            lines.append(line)
            line = "    "
        line += w + " "
    return lines + [line]


def render(spec, results, handout):
    GAP, M, SIDE = 28, 20, 380
    views = [(v, draw_view(spec, v, handout)) for v in spec["views"]
             if not (handout and v.get("handout") is False)]
    last = views[-1][1]       # the side panel sits to the right of the last view
    W = max([c.w for _, c in views[:-1]] + [last.w + GAP + SIDE]) + 2 * M
    parts = [text_px(M, M + 20, spec["title"], 22, weight="bold"),
             text_px(M, M + 40, spec["subtitle"] if not handout else "what the players have seen",
                     12, style="italic")]

    def place(v, c, y):
        parts.append(text_px(M, y + 12, v["title"], 13, weight="bold"))
        parts.append(f'<svg x="{M}" y="{y + 20}" width="{c.w:.0f}" height="{c.h:.0f}" '
                     f'viewBox="0 0 {c.w:.0f} {c.h:.0f}" overflow="hidden">\n'
                     + "\n".join(c.parts) + "\n</svg>")
        parts.append(f'<rect x="{M}" y="{y + 20}" width="{c.w:.0f}" height="{c.h:.0f}" '
                     f'fill="none" stroke="{INK}" stroke-opacity="0.4"/>')
        parts.extend(scale_bar(M + 8, y + 20 + c.h + 16, spec.get("scale_m", 5), c.s))
        return y + 20 + c.h + 46

    y = M + 60
    for v, c in views:
        y_last, y = y, place(v, c, y)
    y_end = y

    sx, sy = M + last.w + GAP, y_last + 40
    if handout:
        parts.append(text_px(sx, sy, "Handout: GM-only layers removed.", 11, style="italic"))
    else:
        parts.append(text_px(sx, sy, "Label colour = where it comes from", 12, weight="bold"))
        legend = [("decided", "decided by Matheus"),
                  ("invented", "invented in floor-plans.md"),
                  ("placed", "position chosen for this drawing;"),
                  ("placed", "   the prose does not say")]
        for k, t in legend:
            sy += 20
            parts.append(text_px(sx, sy, "■ " + t, 11, colour=SRC_COLOUR[k]))
        sy += 40
        parts.append(text_px(sx, sy, "Checks, measured on this drawing", 12, weight="bold"))
        for ok, msg in results:
            for j, ln in enumerate(wrap(msg)):
                sy += 17
                mark = ("✓ " if ok else "✗ ") if j == 0 else ""
                parts.append(text_px(sx, sy, mark + ln, 11, colour="#3d6b35" if ok else STEEL))
            sy += 5

    H = max(y_end, sy) + M
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" '
            f'width="{W:.0f}" height="{H:.0f}" '
            f'font-family="Georgia, \'Times New Roman\', serif">\n'
            + DEFS + f'<rect width="{W:.0f}" height="{H:.0f}" fill="{PAPER}"/>\n'
            + "\n".join(parts) + "\n</svg>\n")


def main(path):
    sys.stdout.reconfigure(encoding="utf-8")
    p = Path(path)
    spec = yaml.safe_load(p.read_text(encoding="utf-8"))
    results = check_geometry(spec) + check_claims(spec)
    stem = p.with_suffix("")
    (stem.parent / f"{stem.name}.gm.svg").write_text(render(spec, results, False),
                                                     encoding="utf-8")
    (stem.parent / f"{stem.name}.handout.svg").write_text(render(spec, results, True),
                                                          encoding="utf-8")
    for ok, msg in results:
        print(("ok   " if ok else "FAIL ") + msg)
    failed = sum(not ok for ok, _ in results)
    print(f"checks={len(results)} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
