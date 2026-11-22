# Maps

Floor plans as data. Each map is one YAML file in metres. A script draws it
as SVG and checks it.

```
python chronicle/maps/render_map.py chronicle/maps/<name>.yaml
```

This writes two files next to the YAML:

- `<name>.gm.svg` has everything, plus a panel with the check results.
- `<name>.handout.svg` leaves out anything tagged `layer: gm`, so it can be
  shown to the players.

**The YAML is the source.** The SVGs are derived. Edit the YAML and re-run;
never edit an SVG by hand. Obsidian shows the SVGs inline.

## What the checks do

- **Geometry:** rooms do not overlap, each door sits on the wall between
  the two rooms it joins, and each marker stands inside a room.
- **Claims:** each number the prose states is measured on the drawing, for
  example *"~15 m from the stair to door 1"*. The `claims:` list in the YAML
  quotes the prose and gives the expected value.

The script exits with 1 if any check fails, but it still writes the SVGs. A
failed check is printed on the GM drawing, so it cannot hide.

To test that the checks work, break the YAML on purpose: move a door off its
wall, or make two rooms overlap. Both are caught.

## Provenance

Every element has a `src`, and its label colour shows it:

| `src` | meaning |
|---|---|
| `printed` | printed in a V5 book |
| `decided` | Matheus's call, recorded in the chronicle |
| `invented` | invented in `places/floor-plans.md` |
| `derived` | follows from the plan by geometry |
| `placed` | a position chosen for the drawing; the prose does not say |

`placed` matters. It marks where the drawing made a choice the text never
made, so nobody later reads it as a fact.

## Maps

| Map | Source text |
|---|---|
| [`squat-sub-basement`](squat-sub-basement.yaml) | `places/floor-plans.md`, "The Squat's sub-basement" |
