"""Render a floor-plan spec (YAML, metres) to SVG, and check it.

    python render_map.py squat-sub-basement.yaml
    python render_map.py --all        every *.yaml next to this script, with a summary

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

A spec may instead have `levels:` (one plan per floor of one building). Rooms
and doors under `common:` are on every level, because the load-bearing walls
are; a level item with the same id overrides only the fields it gives. A
`reference:` file (another spec) can be named so claims can compare floors
with it, as `basement:boiler-house`. Level items are named `ground:kitchen`.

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
DARK = "#b9ad97"     # unlit floor
YARD = "#dcd3bd"     # open ground
POLICE = "#1f4a9a"
TAPE = "#c8a400"
SRC_COLOUR = {     # label colour by provenance
    "printed": "#7a1f1f",
    "decided": "#1f4a7a",
    "chronicle": "#6a2c6e",
    "played": "#a33a00",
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
    # a container (a site, a yard) holds other rooms, so it is not an overlap
    ids = [r["id"] for r in spec.get("rooms", []) if not r.get("container")]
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
        if m.get("outside"):
            continue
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
    obj, attr = ref.rsplit(".", 1)
    it = find(spec, obj)
    if attr == "mid":
        return mid(it["at"])
    return tuple(it[attr])


def locate(spec, ref):
    """A point ('door-1.mid', a marker id) or a rect (a room or stair id)."""
    if "." in ref.split(":")[-1]:
        return "pt", point(spec, ref)
    it = find(spec, ref)
    if "rect" in it:
        return "rect", rect_of(it)
    if "at" in it and not isinstance(it["at"][0], list):
        return "pt", tuple(it["at"])
    return "pt", mid(it["at"])


def nearest(p, r):
    return (min(max(p[0], r[0]), r[2]), min(max(p[1], r[1]), r[3]))


def find(spec, oid):
    for coll in ("rooms", "doors", "stairs", "markers", "zones", "paths", "areas"):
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
            (ka, a), (kb, b) = locate(spec, c["from"]), locate(spec, c["to"])
            if ka == "rect":
                (ka, a), (kb, b) = (kb, b), (ka, a)
            if kb == "rect":
                b = nearest(a, b)
            got = math.dist(a, b)
            if c.get("at_most"):
                ok = got <= c["expect"]
            elif c.get("at_least"):
                ok = got >= c["expect"]
            else:
                ok = abs(got - c["expect"]) <= c["expect"] * tol
            out.append((ok, f'"{c["text"]}": drawn {got:.1f} m'))
        elif m == "covers":
            # how much of `under` lies beneath `over`, in plan
            a, b = rect_of(find(spec, c["over"])), rect_of(find(spec, c["under"]))
            ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
            iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
            frac = ix * iy / ((b[2] - b[0]) * (b[3] - b[1]))
            ok = frac >= c.get("expect", 1.0) - EPS
            out.append((ok, f'"{c["text"]}": {frac:.0%} of {c["under"]} lies under {c["over"]}'))
        elif m == "same_rect":
            a, b = rect_of(find(spec, c["a"])), rect_of(find(spec, c["b"]))
            ok = all(abs(u - v) < EPS for u, v in zip(a, b))
            out.append((ok, f'"{c["text"]}": ' + ("same position on both plans" if ok
                                                  else f"{c['a']} {a} vs {c['b']} {b}")))
        elif m == "area":
            x0, y0, x1, y1 = rect_of(find(spec, c["of"]))
            got = (x1 - x0) * (y1 - y0)
            ok = abs(got - c["expect"]) <= c["expect"] * tol
            out.append((ok, f'"{c["text"]}": drawn {got:,.0f} m²'))
        elif m == "adjacent":
            a, b = rect_of(find(spec, c["a"])), rect_of(find(spec, c["b"]))
            share_x = min(a[2], b[2]) - max(a[0], b[0])
            share_y = min(a[3], b[3]) - max(a[1], b[1])
            ok = (abs(share_x) < EPS and share_y > EPS) or (abs(share_y) < EPS and share_x > EPS)
            out.append((ok, f'"{c["text"]}": {c["a"]} and {c["b"]} ' +
                        ("share a wall" if ok else "do not share a wall")))
        elif m == "door_between":
            want = {c["a"], c["b"]}
            hit = [d["id"] for d in spec.get("doors", []) if set(d["between"]) == want]
            ok = bool(hit)
            out.append((ok, f'"{c["text"]}": ' + (f"door {hit[0]}" if ok
                                                  else f"no door between {c['a']} and {c['b']}")))
        elif m == "count":
            r = rect_of(find(spec, c["within"]))
            n = sum(1 for mk in spec.get("markers", [])
                    if mk.get("symbol") == c["symbol"] and inside(mk["at"], r))
            ok = n == c["expect"]
            out.append((ok, f'"{c["text"]}": {n} drawn in {c["within"]}'))
        elif m == "inside":
            kind, pt = locate(spec, c["what"])
            r = rect_of(find(spec, c["within"]))
            ok = inside(pt, r)
            out.append((ok, f'"{c["text"]}": {c["what"]} is ' +
                        ("inside " if ok else "not inside ") + c["within"]))
        elif m == "on_wall":
            r = rect_of(find(spec, c["of"]))
            if "footprint_rect" in spec:
                fx0, fy0, fx1, fy1 = spec["footprint_rect"]
            else:
                fx, fy, fw, fh = spec["footprint"]
                fx0, fy0, fx1, fy1 = fx, fy, fx + fw, fy + fh
            side = {"front": abs(r[1] - fy0), "back": abs(r[3] - fy1),
                    "left": abs(r[0] - fx0), "right": abs(r[2] - fx1),
                    "north": abs(r[1] - fy0), "south": abs(r[3] - fy1),
                    "west": abs(r[0] - fx0), "east": abs(r[2] - fx1)}[c["wall"]]
            on = side < EPS
            ok = (not on) if c.get("negate") else on
            out.append((ok, f'"{c["text"]}": {c["of"]} ' +
                        (f"is on the {c['wall']} wall" if on
                         else f"is {side:.1f} m from the {c['wall']} wall")))
        elif m == "size":
            ids = c["of"] if isinstance(c["of"], list) else [c["of"]]
            rs = [rect_of(find(spec, i)) for i in ids]
            w = max(r[2] for r in rs) - min(r[0] for r in rs)
            h = max(r[3] for r in rs) - min(r[1] for r in rs)
            ew, eh = c["expect"]
            if c.get("any_order"):
                (w_, h_), (ew, eh) = sorted((w, h)), sorted((ew, eh))
            else:
                w_, h_ = w, h
            ok = abs(w_ - ew) <= ew * tol and abs(h_ - eh) <= eh * tol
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
        elif m == "path_length":
            pts = find(spec, c["of"])["points"]
            got = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
            if c.get("at_most"):
                ok = got <= c["expect"]
            elif c.get("at_least"):
                ok = got >= c["expect"]
            else:
                ok = abs(got - c["expect"]) <= c["expect"] * tol
            out.append((ok, f'"{c["text"]}": drawn {got:.0f} m along the line'))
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
            f'xml:space="preserve" '
            f'fill="{colour}" font-weight="{weight}" font-style="{style or "normal"}">'
            f'{escape(s)}</text>')


def attrs(a):
    return " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())


DEFS = f"""<defs>
  <pattern id="water" width="14" height="10" patternUnits="userSpaceOnUse">
    <rect width="14" height="10" fill="{WATER}"/>
    <path d="M0 5 q3.5 -3 7 0 t7 0" fill="none" stroke="#7d9cb0" stroke-width="1"/>
  </pattern>
  <pattern id="porch" width="10" height="10" patternUnits="userSpaceOnUse">
    <rect width="10" height="10" fill="#d8c29a"/>
    <line x1="0" y1="0" x2="10" y2="0" stroke="#a8916a" stroke-width="1"/>
  </pattern>
  <pattern id="sand" width="12" height="12" patternUnits="userSpaceOnUse">
    <rect width="12" height="12" fill="#e9dcb6"/>
    <circle cx="3" cy="4" r="0.8" fill="#b8a77d"/><circle cx="9" cy="9" r="0.8" fill="#b8a77d"/>
  </pattern>
  <pattern id="roofed" width="10" height="10" patternUnits="userSpaceOnUse">
    <rect width="10" height="10" fill="#cbbd9c"/>
    <line x1="0" y1="10" x2="10" y2="0" stroke="#b1a27f" stroke-width="1"/>
  </pattern>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7"
          orient="auto-start-reverse">
    <path d="M0 0 L10 5 L0 10 z" fill="context-stroke"/>
  </marker>
  <pattern id="slope" width="12" height="12" patternUnits="userSpaceOnUse">
    <rect width="12" height="12" fill="#cfc4a8"/>
    <line x1="0" y1="12" x2="12" y2="0" stroke="#a89a78" stroke-width="1.2"/>
  </pattern>
  <pattern id="cut" width="10" height="10" patternUnits="userSpaceOnUse">
    <rect width="10" height="10" fill="#9c927d"/>
    <line x1="0" y1="5" x2="10" y2="5" stroke="#7d735f" stroke-width="1"/>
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

    def vis(item):
        """Not GM-only in a handout, and in this view if it names its views."""
        return visible(item, handout) and (not item.get("views") or view.get("id") in item["views"])

    def LA(item):
        """`label_at` is a point, or a {view id: point} map."""
        v = item.get("label_at")
        return v.get(view.get("id")) if isinstance(v, dict) else v

    def labelled(item):
        return only is None or item["id"] in only
    x0, y0, x1, y1 = view["bounds"]
    c.rect((x0, y0, x1, y1), fill=PAPER)

    g = view.get("grid", 1)
    for gx in range(math.ceil(x0 / g), math.floor(x1 / g) + 1):
        c.line((gx * g, y0), (gx * g, y1), stroke="#000", stroke_opacity="0.06", stroke_width="1")
    for gy in range(math.ceil(y0 / g), math.floor(y1 / g) + 1):
        c.line((x0, gy * g), (x1, gy * g), stroke="#000", stroke_opacity="0.06", stroke_width="1")

    for z in spec.get("zones", []):
        if not vis(z):
            continue
        r = rect_of(z)
        zfill = {"slope": "url(#slope)", "cut": "url(#cut)", "open": "none"}.get(
            z.get("style"), STREET)
        c.rect(r, fill=zfill, opacity="0.7",
               **({"stroke": "#8a7f6c", "stroke_dasharray": "6 4"} if z.get("style") == "open"
                  else {}))
        lx = (max(r[0], x0) + min(r[2], x1)) / 2
        if LA(z):
            c.text(LA(z), z["label"], size=12, colour="#6b6254", weight="bold")
        else:
            c.text((lx, r[1]), z["label"], size=12, colour="#6b6254", weight="bold", dy=17)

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

    rooms = [r for r in spec.get("rooms", []) if vis(r)]
    fill = {"dry": DRY, "water": "url(#water)", "stair": "url(#stair)", "porch": "url(#porch)",
            "dark": DARK, "outside": "url(#porch)", "yard": YARD, "open": "url(#sand)",
            "roofed": "url(#roofed)"}
    for r in rooms:
        thin = r.get("floor") in ("porch", "outside")
        if r.get("sides"):
            # a perimeter: each side drawn in its own style (fence, wall)
            c.rect(rect_of(r), fill=fill.get(r.get("floor"), DRY))
            rx0, ry0, rx1, ry1 = rect_of(r)
            seg = {"north": ((rx0, ry0), (rx1, ry0)), "south": ((rx0, ry1), (rx1, ry1)),
                   "west": ((rx0, ry0), (rx0, ry1)), "east": ((rx1, ry0), (rx1, ry1))}
            for side, style in r["sides"].items():
                a, b = seg[side]
                if style == "wall":
                    c.line(a, b, stroke="#7a3b25", stroke_width="6")
                else:
                    c.line(a, b, stroke=INK, stroke_width="2", stroke_dasharray="6 4")
            continue
        c.rect(rect_of(r), fill=fill.get(r.get("floor"), DRY), stroke=INK,
               stroke_width="1.5" if thin else str(r.get("stroke", 4)),
               stroke_dasharray="5 3" if r.get("floor") == "outside" else "none")

    for a in spec.get("areas", []):
        if not vis(a):
            continue
        if a["style"] == "light":
            c.circle(a["at"], a["r"] * c.s, fill="#ffd84a", fill_opacity="0.28",
                     stroke="#d8a800", stroke_width="1", stroke_dasharray="3 3")
        elif a["style"] == "sound":
            c.circle(a["at"], a["r"] * c.s, fill="none", stroke=POLICE, stroke_width="1",
                     stroke_dasharray="2 4")

    for pth in spec.get("paths", []):
        if not vis(pth):
            continue
        pts = " ".join(f"{c.X(x):.1f},{c.Y(y):.1f}" for x, y in pth["points"])
        st = pth["style"]
        look = {"tape": dict(stroke=TAPE, stroke_width="3", stroke_dasharray="8 4"),
                "police": dict(stroke=POLICE, stroke_width="2", stroke_dasharray="6 4",
                               marker_end="url(#arrow)"),
                "patrol": dict(stroke=POLICE, stroke_width="2", stroke_dasharray="10 5",
                               marker_end="url(#arrow)"),
                "route": dict(stroke=STEEL, stroke_width="2", stroke_dasharray="4 3",
                              marker_end="url(#arrow)"),
                "tunnel": dict(stroke="#5a4a32", stroke_width="5", stroke_opacity="0.45"),
                "sound": dict(stroke=POLICE, stroke_width="1.5", stroke_dasharray="2 3",
                              marker_start="url(#arrow)", marker_end="url(#arrow)"),
                "coterie": dict(stroke="#3d6b35", stroke_width="2.5", stroke_dasharray="6 3",
                                marker_end="url(#arrow)"),
                "upper": dict(stroke=INK, stroke_width="2", stroke_dasharray="10 4 2 4"),
                "queue": dict(stroke="#6b6254", stroke_width="5", stroke_dasharray="1 7",
                              stroke_linecap="round")}[st]
        c.add(f'<polyline points="{pts}" fill="none" {attrs(look)}/>')
        if pth.get("label"):
            la = LA(pth) or pth["points"][len(pth["points"]) // 2]
            col = POLICE if st in ("police", "patrol", "sound") else SRC_COLOUR[pth["src"]]
            if st == "tape":
                col = "#8a6d00"
            c.text(la, pth["label"], size=10, colour=col, anchor=pth.get("anchor", "start"),
                   style="italic", dy=-4)

    for s in spec.get("stairs", []):
        if vis(s):
            r = rect_of(s)
            c.rect(r, fill="url(#stair)", stroke=INK, stroke_width="1.5")
            if detail and s.get("label"):
                col = SRC_COLOUR[s["src"]]
                c.text(((r[0] + r[2]) / 2, r[1] - 0.25), s["label"], size=10, colour=col,
                       weight="bold")
                if s.get("note"):
                    c.text(((r[0] + r[2]) / 2, r[3] + 0.5), s["note"], size=9, colour=col,
                           style="italic")

    pil = spec.get("pillars")
    if pil:
        for p in pil["points"]:
            c.rect((p[0] - 0.25, p[1] - 0.25, p[0] + 0.25, p[1] + 0.25), fill=INK)

    for d in spec.get("doors", []):
        if not vis(d):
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
        elif kind == "window":
            c.line(p, q, stroke="#7fa6c0", stroke_width="4")
            c.line(p, q, stroke=PAPER, stroke_width="1.5")
        if d.get("bar") and not handout:
            side = rect_of(find(spec, d["bar"]))
            off = -0.22 if side[3] <= p[1] + EPS else 0.22
            c.line((p[0] - 0.25, p[1] + off), (q[0] + 0.25, q[1] + off), stroke=INK,
                   stroke_width="3")
        if not labelled(d):
            continue
        m = mid(d["at"])
        vertical = abs(p[0] - q[0]) < EPS
        if LA(d):
            lp, anchor = d["label_at"], "start"
        elif d["id"] == "trapdoor":
            lp, anchor = (m[0], m[1] + 0.8), "middle"
        elif vertical:
            lp, anchor = (m[0] - 0.3, m[1] - 1.1), "end"
        else:
            lp, anchor = (m[0] + 1.0, m[1] + 0.55), "start"
        col = SRC_COLOUR[d.get("src", "invented")]
        if not d.get("label"):
            continue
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
        cy = (ry0 + ry1) / 2 if r["floor"] == "water" else ry0 + 17 / c.s
        if LA(r):
            cx, cy = r["label_at"]
        if r.get("no_label"):
            continue
        wpx = (rx1 - rx0) * c.s - 6
        size = 13 if detail else 10
        size = max(7, min(size, wpx / (0.75 * len(r["label"]))))
        c.text((cx, cy), r["label"], size=round(size, 1), colour=col, weight="bold")
        line = 0
        for n in (r.get("notes", []) if detail else []):
            if isinstance(n, dict):
                if not vis(n):
                    continue
                ncol = SRC_COLOUR.get(n.get("src"), col)
                n = n["text"]
            else:
                ncol = col
            for part in wrap(n, max(8, int(wpx / 4.6))):
                c.text((cx, cy), part.strip(), size=9, colour=ncol, style="italic",
                       dy=13 + 11 * line)
                line += 1

    if not detail:
        return c

    for mk in spec.get("markers", []):
        if not vis(mk):
            continue
        p = mk["at"]
        col = SRC_COLOUR[mk["src"]]
        sym = mk["symbol"]
        if sym == "person":
            c.circle(p, 7, fill=STEEL)
            c.text((p[0] + 0.35, p[1]), mk["label"], size=13, colour=STEEL, weight="bold",
                   anchor="start", dy=5)
            continue
        px = 1 / c.s          # one pixel, in metres
        if sym in ("officer", "body"):
            colr = POLICE if sym == "officer" else STEEL
            c.circle(p, 5, fill=colr, stroke=PAPER, stroke_width="1.5")
        elif sym in ("car", "van"):
            w, h = (14, 7) if sym == "car" else (16, 8)
            c.rect((p[0] - w / 2 * px, p[1] - h / 2 * px, p[0] + w / 2 * px, p[1] + h / 2 * px),
                   fill=POLICE if mk.get("police") else "#6b6254", stroke=INK, stroke_width="1")
        elif sym == "tent":
            c.add(f'<path d="M{c.X(p[0]) - 9:.1f} {c.Y(p[1]) + 6:.1f} L{c.X(p[0]):.1f} '
                  f'{c.Y(p[1]) - 7:.1f} L{c.X(p[0]) + 9:.1f} {c.Y(p[1]) + 6:.1f} z" '
                  f'fill="#f4f4f0" stroke="{INK}" stroke-width="1.2"/>')
        elif sym == "camera":
            c.add(f'<path d="M{c.X(p[0]) - 6:.1f} {c.Y(p[1]) - 4:.1f} h9 v8 h-9 z '
                  f'M{c.X(p[0]) + 3:.1f} {c.Y(p[1]):.1f} l5 -4 v8 z" fill="{INK}"/>')
        elif sym == "star":
            c.text(p, "✶", size=16, colour=STEEL, dy=6)
        elif sym == "label":
            pass
        elif sym == "circle":
            c.circle(p, 11, fill="none", stroke=INK, stroke_width="2")
        elif sym == "chair":
            c.rect((p[0] - 0.3, p[1] - 0.55, p[0] + 0.3, p[1] + 0.45), fill="#b9a27a", stroke=INK,
                   stroke_width="1.5")
        elif sym == "bed":
            c.rect((p[0] - 0.95, p[1] - 0.45, p[0] + 0.95, p[1] + 0.45), fill="#cfc3a8",
                   stroke=INK, stroke_width="1")
        elif sym == "hatch":
            h = max(0.4, 5 * px)
            c.rect((p[0] - h, p[1] - h, p[0] + h, p[1] + h), fill="none", stroke=INK,
                   stroke_width="1.5", stroke_dasharray="4 2")
        elif sym == "cages":
            for i in range(3):
                c.rect((p[0] - 0.9, p[1] - 3 + 2 * i, p[0] + 0.9, p[1] - 1.1 + 2 * i),
                       fill="none", stroke=INK, stroke_width="1", stroke_dasharray="3 2")
        else:
            h = max(0.15, 3 * px)
            c.rect((p[0] - h, p[1] - h, p[0] + h, p[1] + h), fill=INK)
        if mk.get("police"):
            col = POLICE
        la = LA(mk)
        if la:
            c.line(p, (la[0] - 0.1, la[1] - 0.12), stroke=col, stroke_width="0.8",
                   stroke_dasharray="2 2")
            c.text(la, mk["label"], size=10, colour=col, anchor="start", style="italic")
        else:
            c.text((p[0] + 8 / c.s, p[1]), mk["label"], size=10, colour=col, anchor="start",
                   dy=4, style="italic")
    return c


def scale_bar(x, y, metres, scale, grid=1):
    out = [f'<line x1="{x}" y1="{y}" x2="{x + metres * scale}" y2="{y}" '
           f'stroke="{INK}" stroke-width="3"/>']
    step = 1 if metres <= 10 else metres / 5
    for i in range(int(metres / step) + 1):
        t = i * step
        out.append(f'<line x1="{x + t * scale}" y1="{y - 4}" x2="{x + t * scale}" y2="{y + 4}" '
                   f'stroke="{INK}" stroke-width="1.5"/>')
    out.append(text_px(x, y + 16, f"{metres} m  ·  grid {grid} m", 10))
    return out


def wrap(msg, width=50, indent="    "):
    lines, line = [], ""
    for w in msg.split():
        if line.strip() and len(line) + len(w) > width:
            lines.append(line)
            line = indent
        line += w + " "
    return lines + [line]


def render(spec, results, handout):
    GAP, M, SIDE = 28, 20, 380
    views = [(v, draw_view(spec, v, handout)) for v in spec["views"]
             if not (handout and v.get("handout") is False)]
    last = views[-1][1]       # the side panel sits to the right of the last view
    W = max([c.w for _, c in views[:-1]] + [last.w + GAP + SIDE]) + 2 * M
    parts = [text_px(M, M + 20, spec["title"], 22, weight="bold"),
             text_px(M, M + 40, spec["subtitle"] if not handout
                     else spec.get("handout_subtitle", "what the players have seen"),
                     12, style="italic")]

    def place(v, c, y):
        parts.append(text_px(M, y + 12, v["title"], 13, weight="bold"))
        parts.append(f'<svg x="{M}" y="{y + 20}" width="{c.w:.0f}" height="{c.h:.0f}" '
                     f'viewBox="0 0 {c.w:.0f} {c.h:.0f}" overflow="hidden">\n'
                     + "\n".join(c.parts) + "\n</svg>")
        parts.append(f'<rect x="{M}" y="{y + 20}" width="{c.w:.0f}" height="{c.h:.0f}" '
                     f'fill="none" stroke="{INK}" stroke-opacity="0.4"/>')
        parts.extend(scale_bar(M + 8, y + 20 + c.h + 16, spec.get("scale_m", 5), c.s,
                               v.get("grid", 1)))
        return y + 20 + c.h + 46

    y = M + 60
    for v, c in views:
        y_last, y = y, place(v, c, y)
    y_end = y

    sx, sy = M + last.w + GAP, y_last + 40
    for ln in spec.get("panel", []):           # free text: what the night is
        if handout and isinstance(ln, dict) and ln.get("layer") == "gm":
            continue
        t = ln["text"] if isinstance(ln, dict) else ln
        colr = POLICE if isinstance(ln, dict) and ln.get("police") else INK
        bold = isinstance(ln, dict) and ln.get("bold")
        for part in wrap(t, 52, ""):
            parts.append(text_px(sx, sy, part, 12 if bold else 11, colour=colr,
                                 weight="bold" if bold else "normal"))
            sy += 16
        sy += 4
    if spec.get("panel"):
        sy += 20
    if handout:
        parts.append(text_px(sx, sy, "Handout: GM-only layers removed.", 11, style="italic"))
    else:
        parts.append(text_px(sx, sy, "Label colour = where it comes from", 12, weight="bold"))
        used = set()
        for coll in ("rooms", "doors", "stairs", "markers", "paths"):
            used |= {it.get("src") for it in spec.get(coll, [])}
        names = {"printed": "printed in a V5 book",
                 "chronicle": "in the chronicle's text before this drawing",
                 "decided": "decided by Matheus",
                 "derived": "follows from the plan by geometry",
                 "invented": "invented in floor-plans.md or a quest",
                 "played": "happened at the table",
                 "placed": "position chosen for this drawing; the prose does not say"}
        legend = [(k, names[k]) for k in names if k in used] if spec.get("auto_legend") else [
            ("decided", "decided by Matheus"),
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


def merge(base, over):
    out = dict(base)
    out.update(over)
    return out


def level_specs(spec):
    """One flat spec per level, with `common:` items merged in."""
    common = spec.get("common", {})
    out = []
    for lv in spec["levels"]:
        ls = {"zones": spec.get("zones", []) + lv.get("zones", []), "lot": None}
        for coll in ("rooms", "doors", "stairs", "markers", "paths"):
            own = {it["id"]: it for it in lv.get(coll, [])}
            items = []
            for it in common.get(coll, []):
                items.append(merge(it, own.pop(it["id"], {})))
            items += list(own.values())
            ls[coll] = [it for it in items if not it.get("absent")]
        out.append((lv, ls))
    return out


def merged_for_claims(spec, levels, base_dir):
    m = {"claims": spec.get("claims", []), "footprint_rect": tuple(
        [spec["footprint"][0], spec["footprint"][1],
         spec["footprint"][0] + spec["footprint"][2], spec["footprint"][1] + spec["footprint"][3]])}
    for coll in ("rooms", "doors", "stairs", "markers"):
        m[coll] = []
    for lv, ls in levels:
        for coll in ("rooms", "doors", "stairs", "markers"):
            m[coll] += [dict(it, id=f'{lv["id"]}:{it["id"]}') for it in ls[coll]]
    for coll, items in reference_items(spec, base_dir).items():
        m[coll] = m.get(coll, []) + items
    return m


def shifted(it, dx, dy):
    """A copy of an item moved by (dx, dy) metres."""
    it = dict(it)
    if "rect" in it:
        x, y, w, h = it["rect"]
        it["rect"] = [x + dx, y + dy, w, h]
    if "at" in it:
        a = it["at"]
        it["at"] = ([[p[0] + dx, p[1] + dy] for p in a] if isinstance(a[0], list)
                    else [a[0] + dx, a[1] + dy])
    if "points" in it:
        it["points"] = [[p[0] + dx, p[1] + dy] for p in it["points"]]
    return it


def reference_items(spec, base_dir):
    """Items from the specs named in `reference:`, renamed `as:id`.

    `reference:` is one {file, as} or a list of them. An `offset: [dx, dy]`
    moves the other plan into this plan's coordinates, so a district can
    check a building drawn in the building's own coordinates. The other
    plan's footprint is added as a room called `as:footprint`. For a spec
    with `levels:`, the `common:` items are used (the walls of every floor).
    """
    refs = spec.get("reference") or []
    if isinstance(refs, dict):
        refs = [refs]
    out = {coll: [] for coll in ("rooms", "doors", "stairs", "markers", "paths", "zones", "areas")}
    for ref in refs:
        other = yaml.safe_load((base_dir / ref["file"]).read_text(encoding="utf-8"))
        dx, dy = ref.get("offset", [0, 0])
        common = other.get("common", {})
        for coll in out:
            for it in other.get(coll, []) + common.get(coll, []):
                out[coll].append(dict(shifted(it, dx, dy), id=f'{ref["as"]}:{it["id"]}'))
        if "footprint" in other:
            out["rooms"].append(shifted({"id": f'{ref["as"]}:footprint',
                                         "rect": other["footprint"]}, dx, dy))
    return out


LEVEL_SRC_NAMES = {"printed": "printed in a V5 book",
                   "chronicle": "in the chronicle's text before this drawing",
                   "decided": "decided by Matheus",
                   "played": "happened at the table",
                   "derived": "follows from the ground-floor plan by geometry",
                   "invented": "invented in floor-plans.md or a quest",
                   "placed": "position chosen for this drawing; the prose does not say"}


def render_levels(spec, levels, results, handout):
    GAP, M = 30, 20
    views = []
    for lv, ls in levels:
        v = {"bounds": spec["view"]["bounds"], "scale": spec["view"]["scale"], "labels": "all"}
        views.append((lv, draw_view(ls, v, handout)))
    W = sum(c.w for _, c in views) + GAP * (len(views) - 1) + 2 * M
    W = max(W, 2 * M + (300 if handout else 760))   # room for the title and the checks
    parts = [text_px(M, M + 20, spec["title"], 22, weight="bold"),
             text_px(M, M + 40, spec["subtitle"] if not handout
                     else spec.get("handout_subtitle", "the building, for the players"),
                     12, style="italic")]
    x, y = M, M + 60
    for lv, c in views:
        parts.append(text_px(x, y + 12, lv["title"], 13, weight="bold"))
        parts.append(f'<svg x="{x}" y="{y + 20}" width="{c.w:.0f}" height="{c.h:.0f}" '
                     f'viewBox="0 0 {c.w:.0f} {c.h:.0f}" overflow="hidden">\n'
                     + "\n".join(c.parts) + "\n</svg>")
        parts.append(f'<rect x="{x}" y="{y + 20}" width="{c.w:.0f}" height="{c.h:.0f}" '
                     f'fill="none" stroke="{INK}" stroke-opacity="0.4"/>')
        x += c.w + GAP
    h = views[0][1].h
    parts.extend(scale_bar(M + 8, y + 20 + h + 16, spec.get("scale_m", 5), views[0][1].s))
    sy = y + 20 + h + 60
    if not handout:
        parts.append(text_px(M, sy, "Label colour = where it comes from", 12, weight="bold"))
        legend = [(k, LEVEL_SRC_NAMES[k]) for k in LEVEL_SRC_NAMES
                  if any(it.get("src") == k for _, ls in levels
                         for coll in ("rooms", "doors", "stairs", "markers", "paths")
                         for it in ls.get(coll, []))] if spec.get("auto_legend") else [("chronicle", "in the chronicle before these plans (floor-plans.md marks it [printed])"),
                  ("decided", "decided by Matheus"),
                  ("derived", "derived from the sub-basement plan by geometry"),
                  ("invented", "invented in floor-plans.md"),
                  ("placed", "position chosen for this drawing; the prose does not say")]
        for k, t in legend:
            sy += 18
            parts.append(text_px(M, sy, "■ " + t, 11, colour=SRC_COLOUR[k]))
        sy += 34
        parts.append(text_px(M, sy, spec.get("checks_title",
                                             "Checks, measured on these drawings and the sub-basement"),
                             12, weight="bold"))
        for ok, msg in results:
            for j, ln in enumerate(wrap(msg, 120)):
                sy += 17
                mark = ("✓ " if ok else "✗ ") if j == 0 else ""
                parts.append(text_px(M, sy, mark + ln, 11, colour="#3d6b35" if ok else STEEL))
    H = sy + M + 10
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" '
            f'width="{W:.0f}" height="{H:.0f}" '
            f'font-family="Georgia, \'Times New Roman\', serif">\n'
            + DEFS + f'<rect width="{W:.0f}" height="{H:.0f}" fill="{PAPER}"/>\n'
            + "\n".join(parts) + "\n</svg>\n")


def build(path):
    """Check one spec and write its two SVGs. Returns the check results."""
    p = Path(path)
    spec = yaml.safe_load(p.read_text(encoding="utf-8"))
    stem = p.with_suffix("")
    if "levels" in spec:
        levels = level_specs(spec)
        results = []
        for lv, ls in levels:
            results += [(ok, f'{lv["id"]}: {msg}') for ok, msg in check_geometry(ls)]
        results += check_claims(merged_for_claims(spec, levels, p.parent))
        draw = lambda handout: render_levels(spec, levels, results, handout)
    else:
        cs = dict(spec)   # claims may name items in other specs, as `name:id`
        for coll, items in reference_items(spec, p.parent).items():
            cs[coll] = spec.get(coll, []) + items
        results = check_geometry(spec) + check_claims(cs)
        draw = lambda handout: render(spec, results, handout)
    (stem.parent / f"{stem.name}.gm.svg").write_text(draw(False), encoding="utf-8")
    (stem.parent / f"{stem.name}.handout.svg").write_text(draw(True), encoding="utf-8")
    return results


def main(path):
    results = build(path)
    for ok, msg in results:
        print(("ok   " if ok else "FAIL ") + msg)
    failed = sum(not ok for ok, _ in results)
    print(f"checks={len(results)} failed={failed}")
    return 1 if failed else 0


def main_all():
    """Render every spec in this folder and print one line each.

    A spec that fails a check, or cannot be rendered at all, is listed in full
    under the table, so nothing fails quietly.
    """
    specs = sorted(Path(__file__).parent.glob("*.yaml"))
    width = max(len(sp.stem) for sp in specs)
    problems = []
    print(f"{'map'.ljust(width)}  checks  failed")
    for sp in specs:
        try:
            results = build(sp)
        except Exception as e:          # a broken spec is a failure, not a crash
            first = str(e).splitlines()[0] if str(e) else ""
            print(f"{sp.stem.ljust(width)}   ERROR  {type(e).__name__}: {first}")
            problems.append((sp.stem, [f"cannot render: {type(e).__name__}: {e}"]))
            continue
        failed = [msg for ok, msg in results if not ok]
        print(f"{sp.stem.ljust(width)}  {len(results):>6}  {len(failed):>6}")
        if failed:
            problems.append((sp.stem, failed))
    total = len(specs)
    print(f"\nmaps={total} with_problems={len(problems)}")
    for name, msgs in problems:
        print(f"\n{name}:")
        for m in msgs:
            print(f"  FAIL {m}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit("usage: render_map.py <spec.yaml> | --all")
    sys.exit(main_all() if sys.argv[1] == "--all" else main(sys.argv[1]))
