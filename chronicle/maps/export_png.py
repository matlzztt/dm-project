"""Render one PNG per storey of every building, plus the Foundry and the district.

    python chronicle/maps/export_png.py            GM versions
    python chronicle/maps/export_png.py --handout  player versions (GM layers removed)

Writes into chronicle/render/ (or chronicle/render/handout/). The PNGs are
derived, like the SVGs: the YAML specs are the source. Every spec is checked
first, and a map with a failed check is still rendered but listed at the end,
because the check results are printed on the GM drawing anyway.

A spec with `levels:` gives one PNG per level. The PNG is a screenshot of the
SVG taken by headless Microsoft Edge at twice the drawing's size. Set
EDGE_PATH if Edge is somewhere else.
"""
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import render_map as rm

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "render"

# (output name, spec, level id or None for the whole spec)
MAPS = [
    ("squat-0-sub-basement", "squat-sub-basement.yaml", None),
    ("squat-1-ground", "squat-floors.yaml", "ground"),
    ("squat-2-second", "squat-floors.yaml", "second"),
    ("squat-3-third", "squat-floors.yaml", "third"),
    ("parlour-1-ground", "parlour.yaml", None),
    ("parlour-2-second", "parlour-flats.yaml", "second"),
    ("parlour-3-third", "parlour-flats.yaml", "third"),
    ("cellphone-shop-1-ground", "cellphone-shop.yaml", None),
    ("cellphone-shop-2-second", "cellphone-shop-flats.yaml", "second"),
    ("cellphone-shop-3-third", "cellphone-shop-flats.yaml", "third"),
    ("church-1-ground", "church.yaml", None),
    ("church-2-second", "church-flats.yaml", "second"),
    ("church-3-third", "church-flats.yaml", "third"),
    ("nightclub-1-ground", "nightclub.yaml", None),
    ("nightclub-2-mezzanine", "nightclub-upper.yaml", "mezzanine"),
    ("nightclub-3-roof", "nightclub-upper.yaml", "roof"),
    ("gas-station", "gas-station.yaml", None),
    ("dive-bar", "dive-bar.yaml", None),
    ("old-folks-home-1-ground", "old-folks-home.yaml", "ground"),
    ("old-folks-home-2-second", "old-folks-home.yaml", "second"),
    ("old-folks-home-3-third", "old-folks-home.yaml", "third"),
    ("park", "park.yaml", None),
    ("chemical-plant", "chemical-plant.yaml", None),
    ("foundry", "foundry-site.yaml", None),
    ("district", "district.yaml", None),
]

EDGE = os.environ.get("EDGE_PATH", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def svg_for(spec_file, level, handout):
    """The SVG text for one map, and its check results."""
    path = HERE / spec_file
    spec = rm.yaml.safe_load(path.read_text(encoding="utf-8"))
    results = rm.build(path)          # checks it, and refreshes its SVGs next to the YAML
    if level is None:
        name = "handout" if handout else "gm"
        return (HERE / f"{path.stem}.{name}.svg").read_text(encoding="utf-8"), results
    levels = [(lv, ls) for lv, ls in rm.level_specs(spec) if lv["id"] == level]
    if not levels:
        raise KeyError(f"{spec_file} has no level {level}")
    return rm.render_levels(spec, levels, results, handout), results


def screenshot(svg_text, png, tmp):
    w, h = (int(float(v)) for v in
            re.search(r'width="([\d.]+)" height="([\d.]+)"', svg_text).groups())
    src = Path(tmp) / (png.stem + ".svg")
    src.write_text(svg_text, encoding="utf-8")
    png.unlink(missing_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={w},{h}",
                    f"--screenshot={png}", src.as_uri()],
                   check=False, capture_output=True, timeout=120)
    # Edge hands the work to a browser process and returns before the file is
    # written, so wait until the PNG exists and has stopped growing.
    last = -1
    for _ in range(120):
        time.sleep(0.5)
        if png.exists() and png.stat().st_size == last > 0:
            return
        last = png.stat().st_size if png.exists() else -1
    raise RuntimeError(f"Edge wrote no {png.name} within 60 s")


def main(handout):
    out = OUT / "handout" if handout else OUT
    out.mkdir(parents=True, exist_ok=True)
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, spec_file, level in MAPS:
            svg, results = svg_for(spec_file, level, handout)
            png = out / f"{name}.png"
            screenshot(svg, png, tmp)
            failed = [m for ok, m in results if not ok]
            print(f"{name:26} {len(results):>3} checks  {len(failed)} failed  -> {png.relative_to(HERE.parent)}")
            if failed:
                problems.append((name, failed))
    for name, msgs in problems:
        print(f"\n{name}:")
        for m in msgs:
            print(f"  FAIL {m}")
    print(f"\nmaps={len(MAPS)} with_problems={len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main("--handout" in sys.argv[1:]))
